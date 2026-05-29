import os
import asyncio
from datetime import datetime as dt
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl
import yt_dlp
from typing import Literal
import uuid
import time
import hashlib
import shutil

# download file to hard drive, send back, auto delete

app = FastAPI()

# temp_storage = {
#     'video': {
#         'mp4': {}
#     },
#     'audio': {
#         'mp3': {
#             
#         }
#     }
# }

temp_storage = "~/temp"

class ProcessRequest(BaseModel):
    url: HttpUrl
    media_type: Literal['audio','video' ]
    format_type: Literal[ 'mp3', 'mp4']

class ProcessOut(BaseModel):
    user_id: str

class DownloadRequest(BaseModel):
    user_id: str
    media_type: Literal['audio','video' ]
    format_type: Literal[ 'mp3', 'mp4']



def cleanup(folder_path: str, delay: int):
    time.sleep(delay)
    try:
        shutil.rmtree(folder_path)
        print('file deleted')
    except:
        print('path not found', folder_path)

def is_a_playlist(url: str):
    if "&list=" in url and 'https://www.youtube.com/watch?v' in url:
        return True
    return False

def limit_duration_s(d):
    def duration_filter(info_dict, *, incomplete):
        duration = info_dict.get('duration')
        if duration and duration > d: 
            return "Video is too long! Skipping."
        return None
    return duration_filter

def get_out_opt(format_type: str, out_path: str):
    limit_mp3 = 3600 # one hour 
    limit_mp4 = 1800 # half an hour
    no_playlist = True

    opts = {
        'mp3': {
            'format': 'bestaudio',
            'outtmpl': out_path,
            'match_filter': limit_duration_s(limit_mp3),
            'noplaylist': no_playlist,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        },
        'mp4': {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': out_path,
            'noplaylist': no_playlist,
            'match_filter': limit_duration_s(limit_mp4),
            'merge_output_format': 'mp4',
        }
    }
    
    return opts[format_type]

def run_sync_download(url_str: str, out_path: str, format_type: str, folder_path: str, background_tasks: BackgroundTasks):
# 
#     if is_a_playlist():
#         print('Playlist not support')
#         return

    opts = get_out_opt(format_type, out_path)

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url_str, download=True)
        file_path = ydl.prepare_filename(info)
        duration_sec = info.get('duration')
        new_path = os.path.splitext(file_path)[0] + f".{format_type}"
        title = info['title']

        background_tasks.add_task(
            cleanup, 
            folder_path,
            30)

        return new_path, title

@app.post('/download')
async def download(payload: ProcessRequest, background_tasks: BackgroundTasks):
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
            filename=f"{title}.{format_type}"
        )

    except:
        raise HTTPException(status_code=400, detail=f"{media_type.title()} not found")


@app.post('/download/audio')
async def d_mp3(payload: ProcessRequest, background_tasks: BackgroundTasks):
    url_str = str(payload.url)

    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"{temp_storage}/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')        

    try:
        mp3_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            user_id,
            format_type,
            background_tasks
        )
        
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
        mp4_path, raw_title = await asyncio.to_thread(run_sync_download, url_str, out_path, 'mp4', background_tasks)
        
        print("New absolute location on server disk is:", os.path.abspath(mp4_path))
        print("Human readable client file name is:", raw_title)

        return FileResponse(
            path=mp4_path, 
            media_type="video/mp4", 
            filename=f"{raw_title}.mp4"
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Video processing failed: {str(e)}")


