import asyncio
from config import MAX_CONCURRENT_DOWNLOADS, MAX_YT_CONCURRENT_DOWNLOADS

yt_semaphore = None
download_semaphore = None

async def init_semaphore():
  yt_semaphore = asyncio.Semaphore(1)
  download_semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)

# app.state.download_semaphore = semaphore
# app.state.yt_semaphore = yt_semaphore