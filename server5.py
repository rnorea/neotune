import os
import asyncio
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks, Header
from fastapi.responses import FileResponse
import uuid
import time
import secrets
import contextlib
from download_logic import run_sync_download
from schemas import ProcessRequest, DownloadRequest, ProcessOut
from telegram import Update
from dotenv import load_dotenv

from bot.bot_main import ptb_app as bot_app


load_dotenv()
SECRET_TOKEN = os.getenv('SECRET_TOKEN')

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):

    await bot_app.initialize()
    await bot_app.start()
    
    print("FastAPI & Telegram Engine are fully synchronized!")
    if bot_app.updater:
        await bot_app.updater.start_polling(drop_pending_updates=False)
    
    yield
    
    if bot_app.updater:
        await bot_app.updater.stop()

    await bot_app.stop()
    await bot_app.shutdown()

    print('Everything is shut down')

app = FastAPI(lifespan=lifespan)


@app.get('/')
def greet():
    return 'Awake'


@app.post("/neotunebot")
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

    return {"status": "ok"}

@app.post('/download')
async def download(payload: ProcessRequest, 
                   background_tasks: BackgroundTasks):
    url_str = str(payload.url)
    media_type = payload.media_type
    format_type = payload.format_type
    
    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    try:
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            format_type,
            download_dir,
            background_tasks
        )
        
        print('file downloaded')
        print("absolute path:", os.path.abspath(file_path))
        print("filename", raw_title)

        return FileResponse(
            path=file_path, 
            media_type=f"{media_type}/{'mpeg' if format_type == 'mp3' else format_type}", 
            filename=f"{raw_title}.{format_type}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")

@app.post('/process', response_model=ProcessOut, status_code=201)
async def process(payload: ProcessRequest, background_tasks: BackgroundTasks):
    url_str = str(payload.url)
    media_type = payload.media_type
    format_type = payload.format_type

    user_id = uuid.uuid4()

    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    start = time.time()

    try:
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            format_type,
            download_dir,
            background_tasks
        )

        abs_path = os.path.abspath(file_path)
        print('file processed')
        print("absolute path:", abs_path)
        print("filename", raw_title)

        print('time took: ', time.time()-start)
        return {
            "user_id": f"{user_id}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")


@app.post('/process/download')
def download_processed_file(payload: DownloadRequest):
    user_id = payload.user_id
    media_type = payload.media_type
    format_type = payload.format_type

    try:
        folder_path = os.path.expanduser(f"~/temp/{user_id}")
        title = os.listdir(folder_path)[0]
        file_path = os.path.join(folder_path, title)

        print('title: ', title)
        print('download file path: ', file_path)

        print('file found. sending ... ')
        return FileResponse(
            path=file_path, 
            media_type=f"{media_type}/{'mpeg' if format_type == 'mp3' else format_type}", 
            filename=f"{title}"
        )

    except:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} not found")

