from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from urllib.parse import urlparse
import asyncio
import re
import uuid
import os
import sys

# 1. Fix the Windows asyncio subprocess bug up front
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

app = FastAPI()

# 2. Correctly expand the user home directory (~/)
DOWNLOAD_DIR = os.path.expanduser("~/Downloads/videos")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def is_safe_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return False
        host = parsed.hostname.lower() if parsed.hostname else ""
        if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
            return False
        if re.match(r"^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.|169\.254\.)", host):
            return False
        return True
    except Exception:
        return False


@app.get("/download")
async def download(url: str, background_tasks: BackgroundTasks): # Added background_tasks here
    if not is_safe_url(url):
        raise HTTPException(status_code=400, detail="Invalid or unsafe URL")

    # Unique filename per request to avoid collisions
    file_id = uuid.uuid4().hex
    output_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.%(ext)s")

    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "-o", output_path,
        "--no-playlist",
        "--print", "after_move:filepath",  # prints the final path after download
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        error = stderr.decode().strip()
        raise HTTPException(status_code=500, detail=f"yt-dlp failed: {error}")

    final_path = stdout.decode().strip()

    if not os.path.exists(final_path):
        raise HTTPException(status_code=500, detail="File not found after download")

    filename = os.path.basename(final_path)

    # 3. Queue the cleanup to fire ONLY after transmission finishes
    background_tasks.add_task(cleanup, final_path)

    return FileResponse(
        path=final_path,
        filename=filename,
        media_type="application/octet-stream"
    )


# No more arbitrary sleep(5) needed since FastAPI triggers this *after* completion
async def cleanup(path: str):
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        print(f"Error cleaning up file {path}: {e}")