from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import temp_files.download_here as dh
import yt_dlp
import os
from datetime import datetime as dt

app = FastAPI()
class Student(BaseModel):
  stu_id: int
  name: str
  age: int
  

students = []
@app.get('/')
def home():
  return 'hilo what'

@app.post("/add")
def add(name: str, age:int, stu_id:int):
    students.append([name, age, stu_id])
    return {"students": 'added'}

@app.post("/add")
def add(stu: Student):
    students.append(stu)
    return {"students": 'added'}

@app.get('/students')
def students_add():
  return students

@app.get('/students')
def get_student(id: int):
  if len(students) > id:

    return students[id]
  else:
    raise HTTPException(status_code=404, detail=f'student {id} not found')

@app.get('/students/{id}')
def get_student(id: int):
  if len(students) > id:
    return students[id]
  else:
    raise HTTPException(status_code=404, detail=f'student {id} not found')


@app.post('/download/video')
def d_mp4(url: str):
    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser("~/temp_audios")
    
    out_path = os.path.join(download_dir, f'{date_str}%(title)s.%(ext)s')

    opts = {
      'format': 'bestvideo+bestaudio',
      'outtmpl': out_path,
    }
    
    filename = 'output'
    with yt_dlp.YoutubeDL(opts) as ydl:

        info = ydl.extract_info(url, download=True)

        file_path = ydl.prepare_filename(info)
        print('file path', file_path)

        filename = info['title']
        print('file name', filename)
        
        mp4_path = os.path.splitext(file_path)[0] + ".mp4"
        print("new absolute location is:", os.path.abspath(mp4_path))

    return FileResponse(
        path=mp4_path, 
        media_type="video/mp4", 
        filename=f"{filename}.mp4"
    )

@app.post('/download/audio')
def d_mp3(url: str):
    now = dt.now()
    date_str = now.strftime("%Y-%m-%d_%H-%M-%S")

    download_dir = os.path.expanduser("~/temp_videos")
    
    out_path = os.path.join(download_dir, f'{date_str}%(title)s.%(ext)s')

    opts = {
        'format': 'bestaudio',
        'outtmpl': out_path,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    
    filename = 'output'
    with yt_dlp.YoutubeDL(opts) as ydl:

        info = ydl.extract_info(url, download=True)

        file_path = ydl.prepare_filename(info)
        print('file path', file_path)

        filename = info['title']
        print('file name', filename)
        
        mp3_path = os.path.splitext(file_path)[0] + ".mp3"
        print("new absolute location is:", os.path.abspath(mp3_path))

    return FileResponse(
        path=mp3_path, 
        media_type="audio/mpeg", 
        filename=f"{filename}.mp3"
    )
