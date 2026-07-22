import yt_dlp
import shutil
from fastapi import BackgroundTasks
import os
import uuid
import time
import asyncio
# import asyncio
# from existing_media import existing_media
from config import DELAY_BEFORE_DELETE, MAX_CONCURRENT_DOWNLOADS, LIMIT_AUDIO_DURATION, LIMIT_VIDEO_DURATION
from database.sheet_log import save_log
from process_logic.url_pattern import get_unique_id
from process_logic.existing_media import add_media, remove_media, has_media, get_media
# from existing_media import add_media, remove_media, has_media, get_media
from process_logic.rate_limit import is_rate_limited




async def cleanup_folder(folder_path: str, delay: int = 300):
    try:
        # 1. Wait first before checking anything
        await asyncio.sleep(delay)
        
        # 2. Check if it exists right before trying to delete it
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
            print("\n--> folder deleted: ", folder_path)
        else:
            print("\n--> folder no longer exists, skipping", folder_path)
            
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

def bytes_to_mb(total_bytes)->str:
    size_mb = total_bytes/ (1024 * 1024) 
    size = f'{size_mb:.2f}'
    return size

def get_url_meta(url: str) -> str:
    ydl_opts = {
        'extract_flat': False,
        'noplaylist': True,
        'quiet': True
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
        duration = info['duration']
        resolution = info.get('resolution', '--none--')
        fps = info.get('fps', '--none--')
        original_ext = info['ext']
        platform = info.get('extractor_key').lower()
        url_id = info['id']
        filename = ydl.prepare_filename(info)
        title = info['title']

        raw_categories = info.get('categories', [])
        categories = ' ,'.join(raw_categories)

        size_b = info.get('filesize') or info.get('filesize_approx')
        size = bytes_to_mb(size_b)
        
        return_info = {
            'duration': duration,
            'title': title,
            'url': url,
            'categories': categories,
            'resolution': resolution,
            'fps': fps,
            'ext': original_ext,
            'platform': platform,
            'id': url_id,
            'filename': filename,
            'size': size
        }
        # print('\n\n===> get filename: ', filename)
        return return_info

def get_file_path(user_id):
    folder_path = os.path.expanduser(f"~/temp/{user_id}")
    file_name = [i for i in os.listdir(folder_path) if i!='cookies.txt'][0]
    file_path = os.path.join(folder_path, file_name)
    print('\n\n====> file path',file_path)
    return file_path

def construct_file_path(user_id, format_type):
    folder_path = os.path.expanduser(f"~/temp/{user_id}")
    file_name = f"m-{user_id}.{format_type}"
    file_path = os.path.join(folder_path, file_name)
    return  file_path

def construct_unique_id(info, format_type):
    return f"{info.get('platform')}-{format_type}-{info.get('id')}"


def get_out_opt(media_type: str, format_type: str, 
                out_folder: str, out_path: str,
                *, 
                no_playlist = True, 
                limit_length = None,
                video_quality: list = None):
    
    # length limit
    if not limit_length:
        match f'{media_type}-{format_type}':
            case 'audio-mp3':
                limit_length = LIMIT_AUDIO_DURATION
            case 'video-mp4':
                limit_length = LIMIT_VIDEO_DURATION


    # video quality
    video_qualities_list = {
        'resolution': {
            'best': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            '720': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best',
            '480': 'bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best' 
        },
        'size': {
            # telegram limit size is ~50m
            # this quality set the limit to <45
            'telegram': 'bestvideo[filesize<45M][ext=mp4]+bestaudio[ext=m4a]/best[filesize<45M][ext=mp4]/best'
        }
    }
    if not video_quality:
        final_video_quality = video_qualities_list['resolution']['best']
    else:
        final_video_quality = video_qualities_list[video_quality[0]][video_quality[1]]

    # cookies
    original_cookie_path = '/etc/secrets/cookies.txt' 
    cookie_path = os.path.join(out_folder, 'fake_cookies.txt')

    if not os.path.exists(original_cookie_path):
        original_cookie_path = '../cookies.txt'
    shutil.copy2(original_cookie_path, cookie_path)

    # for playlist download, lower rick of being flagged
    limit_interval_opt = {
        "socket_timeout": 30, #
        # "ratelimit": 5000000,
        # "sleep_interval": 3,
        # "max_sleep_interval": 8,
        # "sleep_interval_requests": 1,
    }

    # options default
    d_opts = {
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        },
        **limit_interval_opt,

        # 'extractor_args': {
        #     'youtube': {
        #         'player_client': ['web_safari']
        #     }
        # },
        # 'js_runtimes': ['node'],
        # 'restrictfilenames': True,
        # 'windowsfilenames': True,
        # 'replace_in_metadata': {
        #     'title': {'"': "'"},
        # },

        'cookiefile': cookie_path,
        'nocheckcertificate': False,
        'outtmpl': out_path,
        'match_filter': limit_duration_s(limit_length),
        'noplaylist': no_playlist,
        "ignoreerrors": False,
        "quiet": True,
        'cachedir': os.path.join(out_folder, '.cache')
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
                'format': final_video_quality,
            },
            'webm': {
                **d_opts,
                'format': 'bestvideo[ext=webm]+bestaudio/best[ext=webm]/best',
            }
        }
    }
    
    return opts[media_type][format_type]
# 
# def run_sync_download(*args, **kwargs):
#     print(f"START {kwargs.get('identifier')} {time.time()}")
#     time.sleep(5)
#     print(f"END {kwargs.get('identifier')} {time.time()}")
#     return {}
def get_title(info):
    display_title = (
        info.get("description", "")[:80]
        or f"{info.get('extractor_key')} {info.get('id')}"
    )

def run_sync_download(url_str: str,          
                      media_type: str,  
                      format_type: str,                
                      background_tasks: BackgroundTasks = None,
                      *,
                      limit_length = None,
                      video_quality: list = None,
                      identifier = ''):

    now = time.strftime('%H:%M:%S')
   
    '''
    limit = is_rate_limited(identifier)
    is_limit = limit.get('limit', False)
    if is_limit and is_limit.get('status'):
        print('\n\n(limit) ===> Limit Reached\n')
        for i,j in is_limit.items():
            print(f'(limit): {i}-{j}', )
        return limit
    '''
    # return limit

    # test limit
    # return {'limit': {'status':True, '1':False, '15':True}}
    
    # return

    '''
    # check if the media already downloaded
    unique_id = get_unique_id(url_str, format_type)
    # if there is this exact id in the list(dictionary)
    if has_media(unique_id):
        user_id = get_media(unique_id)['user_id']
        file_path = get_file_path(user_id)

        if os.path.exists(file_path):
            # check if that file exists
            print('\n\n==> file exists, skip download <==\n')
            return_obj = get_media(unique_id)
            return return_obj
        else:
            # if not exists, remove from dict 
            # cuz remove_media() will not override the existing one
            remove_media(unique_id)
    '''
   
    
    print(f'\n\n[{now}](run synce) ===> Start run download\n')

    user_id = str(uuid.uuid4())

    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    os.makedirs(download_dir, exist_ok=True)

    # out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')
    out_path = os.path.join(download_dir, f'm-{user_id}.%(ext)s')

    
    
    opts = get_out_opt(
        media_type, 
        format_type, 
        download_dir, 
        out_path, 
        limit_length=limit_length,
        video_quality=video_quality
    )
    
    try:
        return_info = dict()
        # return {'limit': True}
        
        with yt_dlp.YoutubeDL(opts) as ydl:
            print('\n(yt dlp) ===> Start yt dlp\n')

            info = ydl.extract_info(url_str, download=True)

            # for i,j in info.items():
            #     if i in ["description", 'title', 'fulltitle', 'untitled']:
            #         print(i,': ',  j)
            duration = info.get('duration', '--duration-not-found--')
            resolution = info.get('resolution', '--none--')
            fps = info.get('fps', '--none--')
            original_ext = info.get('ext', '--ext-not-found--')
            platform = info.get('extractor_key', '--platform-not-found--').lower()
            url_id = info.get('id', '--id-not-found--')

            raw_categories = info.get('categories', [])
            categories = ' ,'.join(raw_categories)

            size_b = info.get('filesize') or info.get('filesize_approx') or 0
            size = bytes_to_mb(size_b)

            filename = ydl.prepare_filename(info)
            title = info.get('title', 'media_title')
            file_path = construct_file_path(user_id, format_type) 

            bytes_on_disk = os.path.getsize(file_path) or 0
            mb_on_disk = bytes_to_mb(bytes_on_disk)

            return_info = {
                'duration': duration,
                'title': title,
                'url': url_str,
                'categories': categories,
                'resolution': resolution,
                'fps': fps,
                'ext': original_ext,
                'platform': platform,
                'id': url_id,
                'filename': filename,
                'size': size
            }

            


            request_from = 'telegram'
            if background_tasks:
                request_from = 'web'
                # background_tasks.add_task(
                #     cleanup_folder, 
                #     download_dir,
                #     DELAY_BEFORE_DELETE)
                
            request_info = {
                'user_id': user_id,
                'file_path': file_path,
                'size_on_disk': mb_on_disk,
                'request_from': request_from,
                'media_type': media_type,
                'format_type': format_type
            }
            return_obj = {
                **return_info,
                **request_info                
            }
            # print('\n\nReturn file path: ',return_obj['file_path'])
            save_log(return_obj)
            # add_media(unique_id, return_obj)

            print('\n(yt-dlp) ===> yt dlp succeed')
            return return_obj
        
    except Exception as e:
        print('\n\n(run sync) =====>> yt dlp block caught an internal error:')
        print(f"(run sync) Error Type: {type(e).__name__}")
        print(f"(run sync) Error Message: {e}")
        return {}
        

