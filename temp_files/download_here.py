import yt_dlp
import os


output_path = "~/Downloads/videos"
os.makedirs(output_path, exist_ok=True)


# Progress hook (useful for UI feedback)
def my_hook(d):
    if d['status'] == 'downloading':
        print(f"Downloading: {d['_percent_str']}")
    if d['status'] == 'finished':
        print("Done!")

# Basic download
def download_video(url, output_path):
    out = ''
    opts = {
        'format': 'bestvideo+bestaudio',
        'outtmpl': f'{output_path}/%(title)s.%(ext)s',
        'progress_hooks': [my_hook],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    return out
# Extract info without downloading
def get_info(url):
    with yt_dlp.YoutubeDL() as ydl:
        info = ydl.extract_info(url, download=False)
        print(info['title'])
        print(info['duration'])
        # print(info['formats'])  # all available formats

# Download audio only
def download_audio(url, output_path):
    opts = {
        'format': 'bestaudio',
        'outtmpl': f'{output_path}/%(title)s.%(ext)s',
        'progress_hooks': [my_hook],
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

def download_mp3(url):
    p = "~/Downloads/videos/"
    opts = {
        'format': 'bestaudio',
        'outtmpl': p,
        'progress_hooks': [my_hook],
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

opts = {
    'format': 'bestvideo+bestaudio',
    'progress_hooks': [my_hook],
}

if __name__ == '__main__':
  url = input('Video url: ')
  get_info(url)
  download_format = input("Download format (mp3/mp4): ")
  
  confirm = input(f"Start the download {download_format} (y/n): ")
  if confirm == 'y':
    if download_format == 'mp3':
      print(download_audio(url, output_path))
    else:
      download_video(url, output_path)

