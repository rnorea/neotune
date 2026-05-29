import os
import asyncio
from datetime import datetime as dt
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl
import yt_dlp
from typing import Literal
# import uuid
import time
import hashlib



app = FastAPI()

temp_storage = {
    'video': {
        'mp4': {}
    },
    'audio': {
        'mp3': {
            
        }
    }
}

class ProcessBase(BaseModel):
    url: HttpUrl
    media_type: Literal['audio','video' ]
    format_type: Literal[ 'mp3', 'mp4']

class ProcessRequest(ProcessBase):
   pass

class ProcessOut(BaseModel):
    user_id: str

class DownloadRequest(ProcessBase):
    user_id: str


def cleanup(file_path: str, delay: int):
    time.sleep(delay)
    if os.path.exists(file_path):
        os.remove(file_path)
        print('file: ', file_path, " deleted")
        return True
    print('file: ', file_path, " not found")
    return False


def get_out_format(media_type: str, format_type: str, out_path: str):

    opts = {
        'audio': {
            'mp3': {
                'format': 'bestaudio',
                'outtmpl': out_path,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }
        },
        'video': {
            'mp4': {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'outtmpl': out_path,
                'merge_output_format': 'mp4',
            }
        }
        
    }
    
    return opts[media_type][format_type]

def run_sync_download(url_str: str, out_path: str, media_type: str, format_type: str, background_tasks: BackgroundTasks):

    opts = get_out_format(media_type, format_type, out_path)

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url_str, download=True)
        file_path = ydl.prepare_filename(info)
        
        new_path = os.path.splitext(file_path)[0] + f".{format_type}"
        title = info['title']

        background_tasks.add_task(
            cleanup, 
            new_path,

            10)

        return new_path, title

@app.post('/download')
async def download(payload: ProcessRequest, background_tasks: BackgroundTasks):
    url_str = str(payload.url)
    media_type = payload.media_type
    format_type = payload.format_type
    
    user_id = uuid.uuid4()

    # now = dt.now()
    # date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser(f"~/temp_{media_type}/{format_type}/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    try:
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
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

    timestamp = str(time.time_ns()).encode('utf-8')
    user_id = hashlib.shake_128(timestamp).hexdigest(4)
        
    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser(f"~/temp/{media_type}/{format_type}/{user_id}")
    out_path = os.path.join(download_dir, f'{date_str}_%(title)s.%(ext)s')

    file_path = ''
    try:
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            media_type, 
            format_type, 
            background_tasks
        )
        abs_path = os.path.abspath(file_path)
        print('file processed')
        print("absolute path:", abs_path)
        print("filename", raw_title)

        temp_storage[media_type][format_type][user_id] = {
            "title": raw_title, 
            'file_path': file_path
        }

        return {
            "user_id": f"{user_id}"
        }
        
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
            print('file removed')
        raise HTTPException(status_code=400, detail=f"{media_type.title()} processing failed: {str(e)}")


@app.post('/process/download')
def download_processed_file(payload: DownloadRequest, background_tasks: BackgroundTasks):
    user_id = payload.user_id
    url = payload.url
    media_type = payload.media_type
    format_type = payload.format_type

    try:
        target_file = temp_storage[media_type][format_type][user_id]
        file_path = target_file['file_path']
        title = target_file['title']
        
        print('title: ', title)
        print('download file path: ', file_path)

        del temp_storage[media_type][format_type][user_id]
        print('file found. sending ... ')
        return FileResponse(
            path=file_path, 
            media_type=f"{media_type}/{'mpeg' if format_type == 'mp3' else format_type}", 
            filename=f"{title}.{format_type}"
        )

    except:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} not found")


@app.post('/download/audio')
async def d_mp3(payload: ProcessRequest, background_tasks: BackgroundTasks):
    url_str = str(payload.url)

    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser("~/temp_audio/mp3")
    out_path = os.path.join(download_dir, f'{date_str}_%(title)s.%(ext)s')

    try:
        mp3_path, raw_title = await asyncio.to_thread(run_sync_download, url_str, out_path, 'audio', 'mp3', background_tasks)
        
        print("New absolute location on server disk is:", os.path.abspath(mp3_path))
        print("Human readable client file name is:", raw_title)

        return FileResponse(
            path=mp3_path, 
            media_type="audio/mpeg", 
            filename=f"{raw_title}.mp3"
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Audio processing failed: {str(e)}")


@app.post('/download/video')
async def d_mp4(payload: ProcessRequest, background_tasks: BackgroundTasks):
    url_str = str(payload.url)
    
    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser("~/temp_video/mp4")
    out_path = os.path.join(download_dir, f'{date_str}_%(title)s.%(ext)s')

    try:
        mp4_path, raw_title = await asyncio.to_thread(run_sync_download, url_str, out_path, 'video', 'mp4', background_tasks)
        
        print("New absolute location on server disk is:", os.path.abspath(mp4_path))
        print("Human readable client file name is:", raw_title)

        return FileResponse(
            path=mp4_path, 
            media_type="video/mp4", 
            filename=f"{raw_title}.mp4"
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Video processing failed: {str(e)}")


