
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks, Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

import secrets
import contextlib
import os
import asyncio
from telegram import Update

from dotenv import load_dotenv

from app.schemas import ProcessRequest, DownloadRequest, ProcessOut
from bot.bot_main import ptb_app as bot_app
from process_logic.logic import run_sync_download, get_file_path


load_dotenv()
SECRET_TOKEN = os.getenv('SECRET_TOKEN')
ENV = os.getenv("ENV", "production")
IS_DEV = ENV == "development"


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):

    await bot_app.initialize()
    await bot_app.start()
    
    print("\n==> FastAPI & Telegram Engine are fully synchronized!")
    yield

    await bot_app.stop()
    await bot_app.shutdown()

    print('\n==> Everything is shut down')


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
    print('\n==> Load Frontend')
    return FileResponse(os.path.join("static", "index.html"))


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
        raise HTTPException(status_code=400, detail="Invalid JSON")
    
    update = Update.de_json(data, bot_app.bot)
    await bot_app.process_update(update) 

    print('\n==> Telegram Request')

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
async def process(payload: ProcessRequest, background_tasks: BackgroundTasks):
    print('\n==>  Frontend Process Request')

    url_str = str(payload.url)
    media_type = payload.media_type
    format_type = payload.format_type

    try:
        info = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            media_type,
            format_type,
            background_tasks
        )

        abs_path = os.path.abspath(info['file_path'])
        print('\n---> file processed')
        print("---> absolute path: ", abs_path)
        print("---> filename: ", info['title'])
        print('---> size: ',info['size'])
        return {
            "user_id": f"{info['user_id']}",
            # 'title': f"{info['title']}.{format_type}",
            'title': f"{info['title']}", # just raw title
            'size': f"{info['size']}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")


@app.post('/api/download')
def download_processed_file(payload: DownloadRequest):
    print('\n==> Frontend Download Request')

    user_id = payload.user_id
    media_type = payload.media_type
    format_type = payload.format_type

    try:
        folder_path = os.path.expanduser(f"~/temp/{user_id}")
        filename= [i for i in os.listdir(folder_path) if i!='cookies.txt'][0]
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

        return FileResponse(
            path=file_path, 
            media_type= return_media_map[media_type][format_type],
            filename=f"{filename}"
        )

    except:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} not found")

