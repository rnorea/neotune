import os
import yt_dlp

def get_exist_file_path(user_id):
    folder_path = os.path.expanduser(f"~/temp/{user_id}")
    file_name = [i for i in os.listdir(folder_path) if i!='cookies.txt'][0]
    file_path = os.path.join(folder_path, file_name)
    print('\n\n====> file path',file_path)
    return file_path
  
def get_url_meta(url: str) -> str:
    ydl_opts = {
        'extract_flat': False,
        'noplaylist': True,
        'quiet': True
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
        duration = info['duration']
        raw_title = info['title']
        resolution = info.get('resolution', '--none--')
        fps = info.get('fps', '--none--')
        categories = info.get('categories')
        original_ext = info['ext']
        platform = info.get('extractor_key').lower()
        url_id = info['id']
        # filename = os.path.splitext(ydl.prepare_filename(info))[0]
        
        return_info = {
            'duration': duration,
            'title': raw_title,
            'url': url,
            'categories': categories,
            'resolution': resolution,
            'fps': fps,
            'original_ext': original_ext,
            'platform': platform,
            'url_id': url_id
        }

        return return_info

def construct_unique_id(info, format_type):
    return f"{info.get('platform')}-{format_type}-{info.get('url_id')}"

def construct_file_path(titile, format_type):
    folder_path = os.path.expanduser(f"~/temp/{user_id}")
    file_name = titile + f".{format_type}"
    file_path = os.path.join(folder_path, file_name)
    return  file_path

if __name__ == '__main__':
    url = 'https://www.youtube.com/watch?v=3YxaaGgTQYM&list=RD3YxaaGgTQYM&start_radio=1'
    url_info = get_url_meta(url)
    user_id = '2bf04a53-743b-4df3-a751-734b11380773'
    file_path =get_exist_file_path(user_id)

    print('\n\n===> uniq: ', construct_unique_id(url_info, 'mp3'))
    
    # print('filename get url: ', url_info['filename'])
    # print('file_path get url: ', get_file_path(user_id))

    # folder_path = os.path.expanduser(f"~/temp/{user_id}")
    # title = [i for i in os.listdir(folder_path) if i!='cookies.txt'][0]
    # file_path = os.path.join(folder_path, title)
    # print(file_path)
    # print(os.path.exists(file_path))

    # new_path = os.path.splitext(file_path)[0] + f".{'mp3'}"
    # print('newpath: ', new_path)
    # print(os.path.exists(new_path))

    # print('\n\nconstruct filepath: ',construct_file_path(url_info.get('title'), 'mp3'))