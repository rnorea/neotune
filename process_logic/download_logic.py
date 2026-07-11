# old


import yt_dlp
import time
import shutil
from fastapi import BackgroundTasks
import os
# import uuid
# import asyncio
from config import DELAY_BEFORE_DELETE, LIMIT_AUDIO_DURATION, LIMIT_VIDEO_DURATION

def cleanup(folder_path: str, delay: int = DELAY_BEFORE_DELETE):
    
    try:
        if os.path.exists(folder_path):
            time.sleep(delay)
            shutil.rmtree(folder_path)
            print('file deleted')
    except:
        print('path not found', folder_path)

def limit_duration_s(d):
    def duration_filter(info_dict, *, incomplete):
        duration = info_dict.get('duration')
        if duration and duration > d: 
            return "Video is too long! Skipping."
        return None
    return duration_filter

def get_out_opt(format_type: str, out_path: str, 
                *, 
                no_playlist = None, 
                limit_mp3 = None, limit_length,
                cookies_file = None):
    if not limit_length:
        limit_mp3 = LIMIT_AUDIO_DURATION # one hour 
        limit_mp4 = LIMIT_VIDEO_DURATION # half an hour
        limit_webm = LIMIT_VIDEO_DURATION
    else:
        limit_mp3 = limit_length# one hour 
        limit_mp4 = limit_length
        limit_webm = limit_length
    
    if not no_playlist:
        no_playlist = True

    if not cookies_file:
        if os.path.exists('/etc/secrets/cookies.txt'):
            cookies_file = '/etc/secrets/cookies.txt'
        else: 
            cookies_file = '../cookies.txt'


    opts = {
        'mp3': {
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
            },
            # 'js_runtimes': ['node'],
            'cookiefile': cookies_file,
            'nocheckcertificate': True,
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
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
            },
            # 'js_runtimes': ['node'],
            'cookiefile': cookies_file,
            'nocheckcertificate': True,
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': out_path,
            'noplaylist': no_playlist,
            'match_filter': limit_duration_s(limit_mp4),        
            'remote_components': 'ejs:npm',
        },
        'webm': {
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
            },
            # 'js_runtimes': ['node'],
            'cookiefile': cookies_file,
            'nocheckcertificate': True,
            'format': 'bestvideo[ext=webm]+bestaudio/best[ext=webm]/best',
            'merge_output_format': 'webm',
            'outtmpl': out_path,
            'noplaylist': no_playlist,
            'match_filter': limit_duration_s(limit_webm),
        }
    }
    
    return opts[format_type]

def run_sync_download(url_str: str,         
                      out_path: str,         
                      format_type: str,         
                      folder_path: str,         
                      background_tasks: BackgroundTasks = None,
                      *,
                      limit_length = None,
                      cookies_file = None):

    opts = get_out_opt(format_type, out_path, limit_length=limit_length, cookies_file=cookies_file)


    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url_str, download=True)
            file_path = ydl.prepare_filename(info)
            duration = info['duration']

            new_path = os.path.splitext(file_path)[0] + f".{format_type}"
            title = info['title']

            if background_tasks:
                background_tasks.add_task(
                    cleanup, 
                    folder_path,
                    300)

            print('yt dlp succeed')
            return new_path, title
    except Exception as e:
        print('❌ yt dlp block caught an internal error:')
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")# This prints the exact line number of the crash
        return None, None
# async def run_sync_download2(url_str: str,             
#                       format_type: str,               
#                       limit_length = None):
# 
#     user_id = uuid.uuid4()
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
