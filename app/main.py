
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks, Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

import secrets
import contextlib
import os
import asyncio
from telegram import Update
from functools import partial
import time

from dotenv import load_dotenv

from app.schemas import ProcessRequest, DownloadRequest, ProcessOut
from bot.bot_main import ptb_app as bot_app
from process_logic.url_pattern import extract_video_id
from process_logic.logic import run_sync_download, construct_file_path, cleanup_folder, get_file_path
from process_logic.rate_limit import clear_req_log, is_rate_limited
from process_logic.duplicate_req import is_duplicate_req
from config import MAX_CONCURRENT_DOWNLOADS, DOWNLOAD_TIMEOUT

load_dotenv()
SECRET_TOKEN = os.getenv('SECRET_TOKEN')
ENV = os.getenv("ENV", "production")
IS_DEV = ENV == "development"


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):

    print("\n[system STARTING] ===> Starting the server")

    await bot_app.initialize()
    await bot_app.start()

    app.state.background_tasks = set()
    app.state.last_download_platform = None

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)
    yt_semaphore = asyncio.Semaphore(1)
    app.state.download_semaphore = semaphore
    app.state.yt_semaphore = yt_semaphore

    bot_app.bot_data["download_semaphore"] = semaphore
    bot_app.bot_data["yt_semaphore"] = yt_semaphore

    print("\n[system UP] ===> FastAPI & Telegram Engine are fully synchronized!")
    yield
    
    for task in app.state.background_tasks:
        task.cancel()
    await asyncio.gather(*app.state.background_tasks, return_exceptions=True)

    await bot_app.stop()
    await bot_app.shutdown()

    print('\n[system DOWN] ===> Everything is SHUT DOWN')


app = FastAPI(
    lifespan=lifespan,
    docs_url="/docs" if IS_DEV else None,
    redoc_url="/redoc" if IS_DEV else None,
    openapi_url="/openapi.json" if IS_DEV else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # expose_headers=["Content-Disposition"]
)


app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get('/')
def home_page():
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ===> Load Frontend\n')
    return FileResponse(os.path.join("static", "index.html"))

@app.get('/ping')
def ping():
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ===> Ping\n')
    return {'status': 'awake'}

@app.post('/clear/rate-limit')
def clear_rate_limit():
    # testing using curl
    # curl -X POST http://127.0.0.1:8000/clear/rate-limit
    clear_req_log()
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ===> Rate limit logs cleared\n')
    return {'status':'started'}

@app.post("/api/neotunebot")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None)
):
    if not x_telegram_bot_api_secret_token or not secrets.compare_digest(
        x_telegram_bot_api_secret_token, SECRET_TOKEN
    ):
        raise HTTPException(status_code=403, detail="Unauthorized")

    try:
        data = await request.json()
    except Exception:
        print('\n==> Invalid JSON')
        raise HTTPException(status_code=400, detail="Invalid JSON")
    
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ==> Telegram Request <==\n') 

    update = Update.de_json(data, bot_app.bot)

    task = asyncio.create_task(bot_app.process_update(update))
    request.app.state.background_tasks.add(task)
    task.add_done_callback(request.app.state.background_tasks.discard)


    # await bot_app.process_update(update) 
    # asyncio.create_task(bot_app.process_update, update)
    print('\n[Telegram req] ==> return status ok\n')
    return {"status": "ok"}

# @app.post('/api/v1/download')
# async def download(payload: ProcessRequest, 
#                    background_tasks: BackgroundTasks):
#     url_str = str(payload.url)
#     media_type = payload.media_type
#     format_type = payload.format_type
#     
#     user_id = uuid.uuid4()
#     
#     download_dir = os.path.expanduser(f"~/temp/{user_id}")
#     out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')
# 
#     original_cookie_path = '/etc/secrets/cookies.txt' #for render server
#     writable_cookie_path = os.path.join(download_dir, 'cookies.txt')
# 
#     os.makedirs(download_dir, exist_ok=True)
#     
#     if os.path.exists(original_cookie_path):
#         shutil.copy2(original_cookie_path, writable_cookie_path)
#         print("Cookies successfully copied to writable directory.")
#     else:
#         print("⚠️ Warning: /etc/secrets/cookies.txt not found!")
# 
#     try:
#         file_path, raw_title = await asyncio.to_thread(
#             run_sync_download, 
#             url_str, 
#             out_path, 
#             format_type,
#             download_dir,
#             background_tasks
#         )
#         
#         print('file downloaded')
#         print("absolute path:", os.path.abspath(file_path))
#         print("filename", raw_title)
# 
#         return FileResponse(
#             path=file_path, 
#             media_type=f"{media_type}/{'mpeg' if format_type == 'mp3' else format_type}", 
#             filename=f"{raw_title}.{format_type}"
#         )
#         
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")

@app.post('/api/process', response_model=ProcessOut, status_code=201)
async def process(request: Request, payload: ProcessRequest, background_tasks: BackgroundTasks, x_device_id: str | None = Header(None)):
    if not x_device_id:
        raise HTTPException(status_code=400, detail="X-Device-ID header missing")
    
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ==>  Frontend Process Request')

    url_str = str(payload.url)
    media_type = payload.media_type
    format_type = payload.format_type

    identifier = f"web:{request.client.host}-{x_device_id}"
    
    limit = is_rate_limited(identifier)
    is_limit = limit.get('limit', False)
    if is_limit and is_limit.get('status'):
        print('\n\n(limit) ===> Limit Reached\n')
        for i,j in is_limit.items():
            print(f'(limit): {i}-{j}', )
        # return limit
        return {
                "user_id": '',
                # 'title': f"{info['title']}.{format_type}",
                'title': '', # just raw title
                'size': '',
                'limit': {
                    'duplicate':False,
                    **limit
                }
            }

    if is_duplicate_req(identifier, format_type, url_str):
        print('\n[Duplicate Request] Ignored\n')
        return {
                "user_id": '',
                # 'title': f"{info['title']}.{format_type}",
                'title': '', # just raw title
                'size': '',
                'limit': {
                    'status': True, 
                    '1': False, 
                    '15':False,
                    'duplicate':True
                }
            }
    
    try:
        download_func = partial(
            run_sync_download, 
            url_str, 
            media_type,
            format_type,
            background_tasks,
            identifier= identifier
        )

        '''
        # only download semaphore
        async with request.app.state.download_semaphore:
            try:
                info = await asyncio.wait_for(
                    asyncio.to_thread(download_func),
                    timeout=DOWNLOAD_TIMEOUT
                )
            except asyncio.TimeoutError:
                print('\n[FastAPI /process] Download timed out')
                raise HTTPException(408, "Download timed out")
            except Exception as e:
                print('\n[FastAPI /process] Download failed: ', e)
                raise HTTPException(500, f"Download failed: {e}")
        '''

        # '''
        last_download_platform = request.app.state.last_download_platform
        current_download_platform = extract_video_id(url_str)['platform']
        is_same_platform = current_download_platform == last_download_platform
        is_youtube = current_download_platform == 'youtube'

        request.app.state.last_download_platform = current_download_platform        
        async with request.app.state.download_semaphore:
            try:
                if is_same_platform:
                    print('\n[/process] --> Same platform')
                    await asyncio.sleep(1)
                if is_youtube:
                    print('\n[/process] --> Youtube')
                    async with request.app.state.yt_semaphore:
                        await asyncio.sleep(1)
                        info = await asyncio.wait_for(
                            asyncio.to_thread(download_func),
                            timeout=DOWNLOAD_TIMEOUT
                        )
                else:
                    info = await asyncio.wait_for(
                        asyncio.to_thread(download_func),
                        timeout=DOWNLOAD_TIMEOUT
                    )
            except asyncio.TimeoutError:
                print('\n[FastAPI /process] Download timed out')
                raise HTTPException(408, "Download timed out")
            except Exception as e:
                print('\n[FastAPI /process] Download failed: ', e)
                raise HTTPException(500, f"Download failed: {e}")
        # '''
        
        
        '''
        limit = info.get('limit', False)
        if limit:
            # limit_text = '15 minutes' if limit.get('15') else '1 minute'
            return {
                "user_id": '',
                # 'title': f"{info['title']}.{format_type}",
                'title': '', # just raw title
                'size': '',
                'limit': limit
            }
        ''' 

        abs_path = os.path.abspath(info['file_path'])
        print('\n---> file processed')
        print("---> absolute path: ", abs_path)
        print("---> filename: ", info['title'])
        print('---> size: ',info['size'])
        return {
            "user_id": f"{info['user_id']}",
            # 'title': f"{info['title']}.{format_type}",
            'title': f"{info['title']}", # just raw title
            'size': f"{info['size']}",
            'limit': {}
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")


@app.post('/api/download')
def download_processed_file(payload: DownloadRequest,  background_tasks: BackgroundTasks):
    now = time.strftime('%H:%M:%S')
    print(f'\n[{now}] ==> Frontend Download Request <==\n')

    user_id = payload.user_id
    media_type = payload.media_type
    format_type = payload.format_type
    title = payload.title

    try:
        # should modify get_file_path to return folderpath, filename, file_path
        folder_path = os.path.expanduser(f"~/temp/{user_id}")
        # filename= [i for i in os.listdir(folder_path) if i!='cookies.txt'][0]
        # file_path = os.path.join(folder_path, filename)
        # file_path = construct_file_path(user_id, )
        filename = f'm-{user_id}.{format_type}'
        file_path = os.path.join(folder_path, filename)

        return_media_map = {
            "audio": {
                "mp3": "audio/mpeg",
                "wav": "audio/wav",
                "ogg": "audio/ogg",
                "flac": "audio/flac",
                "webm": "audio/webm",
            },
            "video": {
                "mp4": "video/mp4",
                "webm": "video/webm",
                "ogg": "video/ogg",
            }
        }

        print('---> file: ', filename)
        print('---> download file path: ', file_path)
        print('---> file found. sending ... ')

        background_tasks.add_task(
            cleanup_folder,
            folder_path,
            0
        )

        print('\n[/download] ==> File Response')
        return FileResponse(
            path=file_path, 
            media_type= return_media_map[media_type][format_type],
            filename=f"{filename}"
        )

    except:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} not found")

