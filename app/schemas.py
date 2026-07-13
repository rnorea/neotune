from pydantic import BaseModel, HttpUrl
from typing import Literal

class ProcessRequest(BaseModel):
    url: HttpUrl
    media_type: Literal['audio','video' ]
    format_type: Literal[ 'mp3', 'mp4']

class ProcessOut(BaseModel):
    user_id: str
    title: str
    size: str
    limit: dict

class DownloadRequest(BaseModel):
    user_id: str
    media_type: Literal['audio','video' ]
    format_type: Literal[ 'mp3', 'mp4']
    title: str

class TelegramUpdate(BaseModel):
    update_id: int
    message: dict = None
    callback_query: dict = None