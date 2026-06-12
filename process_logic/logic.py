import yt_dlp
import time
import shutil
from fastapi import BackgroundTasks
import os
import uuid
import asyncio
# import asyncio
from config import DELAY_BEFORE_DELETE, LIMIT_AUDIO_DURATION, LIMIT_VIDEO_DURATION
from database.sheet_log import save_log

async def cleanup_folder(folder_path: str, delay: int = 300):
    try:
        if os.path.exists(folder_path):
            await asyncio.sleep(delay)
            shutil.rmtree(folder_path)
            print("folder deleted")
    except FileNotFoundError:
        print("already deleted, skipping", folder_path)
    except Exception as e:
        print("cleanup error", e)

def limit_duration_s(d):
    def duration_filter(info_dict):
        duration = info_dict.get('duration')
        if duration and duration > d: 
            return "Video is too long! Skipping."
        return None
    return duration_filter

def get_out_opt(media_type: str, format_type: str, 
                out_folder: str, out_path: str,
                *, 
                no_playlist = True, 
                limit_length = None):
    
    # length limit
    if not limit_length:
        match f'{media_type}-{format_type}':
            case 'audio-mp3':
                limit_length = LIMIT_AUDIO_DURATION
            case 'video-mp4':
                limit_length = LIMIT_VIDEO_DURATION

    # cookies
    original_cookie_path = '/etc/secrets/cookies.txt' 
    cookie_path = os.path.join(out_folder, 'cookies.txt')

    if not os.path.exists(original_cookie_path):
        original_cookie_path = '../cookies.txt'
    shutil.copy2(original_cookie_path, cookie_path)

    # options default
    d_opts = {
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
        },
        # 'js_runtimes': ['node'],
        'cookiefile': cookie_path,
        'nocheckcertificate': True,
        'outtmpl': out_path,
        'match_filter': limit_duration_s(limit_length),
        'noplaylist': no_playlist,
    }
    
    # options
    opts = {
        'audio':{
            'mp3': {
                **d_opts,
      
                'format': 'bestaudio',
                'writethumbnail': True,  
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                },{
                    'key': 'EmbedThumbnail',
                }],
            }
        },
        'video': {
            'mp4': {
                **d_opts,
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            },
            'webm': {
                **d_opts,
                'format': 'bestvideo[ext=webm]+bestaudio/best[ext=webm]/best',
            }
        }
    }
    
    return opts[media_type][format_type]

def run_sync_download(url_str: str,          
                      media_type: str,  
                      format_type: str,                
                      background_tasks: BackgroundTasks = None,
                      *,
                      limit_length = None):

    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    os.makedirs(download_dir, exist_ok=True)
    
    opts = get_out_opt(
        media_type, 
        format_type, 
        download_dir, 
        out_path, 
        limit_length=limit_length
    )


    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url_str, download=True)
            
            duration = info['duration']
            raw_title = info['title']

            file_path = ydl.prepare_filename(info)
            new_path = os.path.splitext(file_path)[0] + f".{format_type}"
            
            bytes_on_disk = os.path.getsize(new_path)
            mb_on_disk = bytes_on_disk / (1024 * 1024) 
            mb_on_disk = f'{mb_on_disk:.2f} MB'

            platform = 'telegram'
            if background_tasks:
                platform = 'web'
                background_tasks.add_task(
                    cleanup_folder, 
                    download_dir,
                    DELAY_BEFORE_DELETE)

            
            save_log({
              'platform': platform,
              'media_type': media_type,
              'format_type': format_type,
              'duration': duration,
              'title': raw_title,
              'url': url_str,
              'size': mb_on_disk
              })

            return_obj = {
                'user_id': user_id,
                'file_path': new_path,
                'title': raw_title,
                'duration': duration,
                'size': mb_on_disk
            }

            print('\n===> yt dlp succeed')
            return return_obj
        
    except Exception as e:
        print('\n=====>> yt dlp block caught an internal error:')
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")
        return {}
        
# async def run_sync_download2(url_str: str,             
#                       format_type: str,               
#                       limit_length = None):
# 
#     user_id = uuid.uuid4()
#     
#     download_dir = os.path.expanduser(f"~/temp/{user_id}")
#     out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')
# 
#     
# 
#     os.makedirs(download_dir, exist_ok=True)
#     
#     
# 
# 
#     download_dir = os.path.expanduser(f"~/temp/{user_id}")
#     out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')
# 
#     opts = get_out_opt(format_type, out_path, limit_length=limit_length)
# 
#     with yt_dlp.YoutubeDL(opts) as ydl:
#         info = ydl.extract_info(url_str, download=True)
#         file_path = ydl.prepare_filename(info)
#         
#         new_path = os.path.splitext(file_path)[0] + f".{format_type}"
#         title = info['title']
# 
#         return new_path, title
