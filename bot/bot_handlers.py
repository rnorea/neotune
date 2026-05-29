import os
from telegram import Update
from telegram.ext import ContextTypes
import uuid
from download_logic import run_sync_download
import asyncio
import shutil

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "\n👋 Hello! I am Neotune Bot. "
        "\n\nYou can download audio (mp3) and video (mp4) "
        "\nUse a commnad following by the url. " \
        "\nOr drop the url and I will send you the mp3 file 😀"
        '\n\nIf you need help just /help or go to our website.'
    )

async def mp3_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Please provide a URL. Usage: /mp3 https://...")
        return

    url_str = context.args[0]
    status_message = await update.message.reply_text("⏳ Processing your request...")

    format_type = 'mp3'
    
    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    original_cookie_path = '/etc/secrets/cookies.txt' #for render server
    writable_cookie_path = os.path.join(download_dir, 'cookies.txt')

    os.makedirs(download_dir, exist_ok=True)

    if os.path.exists(original_cookie_path):
        shutil.copy2(original_cookie_path, writable_cookie_path)
        print("Cookies successfully copied to writable directory.")
    else:
        print("⚠️ Warning: /etc/secrets/cookies.txt not found!")

    try:
        print('Start downloading process')
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            format_type,
            download_dir,
            cookies_file = writable_cookie_path
        )
        
        print('file downloaded')
        print("absolute path:", os.path.abspath(file_path))
        print("filename", raw_title)
        
        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")

            with open(file_path, "rb") as audio_file:
                print('file found')
                await update.message.reply_audio(
                    audio=audio_file, 
                    title=f"{raw_title}.mp3",
                    caption="Here is your processed audio!"
                )
                print('file sent')
            shutil.rmtree(download_dir)
            print('file deleted')
        else:
            await status_message.edit_text("❌ Error: Processed file could not be found on disk.")

    except Exception as e:
        await status_message.edit_text(f"❌ An error occurred")

async def mp4_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Please provide a URL. Usage: /mp3 https://...")
        return
    
    url_str = context.args[0]
    status_message = await update.message.reply_text("⏳ Processing your request...")

    format_type = 'mp4'
    
    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    original_cookie_path = '/etc/secrets/cookies.txt' #for render server
    writable_cookie_path = os.path.join(download_dir, 'cookies.txt')

    os.makedirs(download_dir, exist_ok=True)
    
    if os.path.exists(original_cookie_path):
        shutil.copy2(original_cookie_path, writable_cookie_path)
        print("Cookies successfully copied to writable directory.")
    else:
        print("⚠️ Warning: /etc/secrets/cookies.txt not found!")

    os.makedirs(download_dir, exist_ok=True)

    if os.path.exists(original_cookie_path):
        shutil.copy2(original_cookie_path, writable_cookie_path)
        print("Cookies successfully copied to writable directory.")
    else:
        print("⚠️ Warning: /etc/secrets/cookies.txt not found!")


    try:
        print('Start downloading process')
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            format_type,
            download_dir,
            None,
            600,
            cookies_file = writable_cookie_path
        )
    
        print('file downloaded')
        print("absolute path:", os.path.abspath(file_path))
        print("filename", raw_title)
        
        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")

            with open(file_path, "rb") as video_file:
                print('file found')
                await update.message.reply_video(
                    video=video_file, 
                    caption="Here is your processed video!",
                    supports_streaming=True  
                )
                print('file sent')
            shutil.rmtree(download_dir)
            print('file deleted')
        else:
            await status_message.edit_text("❌ Error: Download fail!")

    except Exception as e:
        await status_message.edit_text(f"❌ An error occurred")

# async def mp4_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     if not context.args:
#         await update.message.reply_text("❌ Please provide a URL. Usage: /mp3 https://...")
#         return
#     
#     url_str = context.args[0]
#     status_message = await update.message.reply_text("⏳ Processing your request...")
# 
#     format_type = 'mp4'
#     
#     user_id = uuid.uuid4()
#     
#     current_working_dir = os.getcwd() # This will be '/app' on Render
#     download_dir = os.path.join(current_working_dir, "temp", str(user_id))
#     out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')
# 
#     try:
#         print('Start downloading process')
#         file_path, raw_title = await asyncio.to_thread(
#             run_sync_download, 
#             url_str, 
#             out_path, 
#             format_type,
#             download_dir,
#             None,
#             600
#         )
#     
#         print('file downloaded')
#         print("absolute path:", os.path.abspath(file_path))
#         print("filename", raw_title)
#         
#         if os.path.exists(file_path):
#             await status_message.edit_text("🚀 Uploading to Telegram...")
# 
#             with open(file_path, "rb") as video_file:
#                 print('file found')
#                 await update.message.reply_video(
#                     video=video_file, 
#                     caption="Here is your processed video!",
#                     supports_streaming=True  
#                 )
#                 print('file sent')
#             shutil.rmtree(download_dir)
#             print('file deleted')
#         else:
#             await status_message.edit_text("❌ Error: Download fail!")
# 
#     except Exception as e:
#         await status_message.edit_text(f"❌ An error occurred")

async def raw_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url_str = update.message.text

    status_message = await update.message.reply_text("⏳ Processing your request...")

    format_type = 'mp3'
    
    user_id = uuid.uuid4()
    
    download_dir = os.path.expanduser(f"~/temp/{user_id}")
    out_path = os.path.join(download_dir, f'%(title)s.%(ext)s')

    original_cookie_path = '/etc/secrets/cookies.txt' #for render server
    writable_cookie_path = os.path.join(download_dir, 'cookies.txt')

    os.makedirs(download_dir, exist_ok=True)
    
    if os.path.exists(original_cookie_path):
        shutil.copy2(original_cookie_path, writable_cookie_path)
        print("Cookies successfully copied to writable directory.")
    else:
        print("⚠️ Warning: /etc/secrets/cookies.txt not found!")


    try:
        print('Start downloading process')
        file_path, raw_title = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            out_path, 
            format_type,
            download_dir,
            cookies_file = writable_cookie_path
        )
        
        print('file downloaded')
        print("absolute path:", os.path.abspath(file_path))
        print("filename", raw_title)
        
        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")

            with open(file_path, "rb") as audio_file:
                print('file found')
                await update.message.reply_audio(
                    audio=audio_file, 
                    title=f"{raw_title}.mp3",
                    caption="Here is your processed audio!"
                )
                print('file sent')
            shutil.rmtree(download_dir)
            print('file deleted')
        else:
            await status_message.edit_text("❌ Error: Processed file could not be found.")

    except Exception as e:
        await status_message.edit_text(f"❌ An error occurred")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚙️ Send a link directly to download it as mp3 file.\n"
        "\n🖥️ Video (mp4) download: " 
        "\n\t• /mp4 <URL>"
        "\n\t• /video <URL>"
        "\n\n🔉 Audio (mp3) download:" 
        "\n\t• /mp3 <URL>" 
        "\n\t• /audio <URL>" 
        "\n\t• /song <URL>"
        "\n\nNote:"
        "\n\t• Download a playlist is not yet available for both audio and video"
        "\n\t• Neotune bot only supports downloading a video less than 10min"
        "\n\t• Download via our website for up to 30min video"
    )

async def global_fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Uhhh🤔, I don't understant what you're trying to do 😅\n"
        "Use /help to see the commands 😉"
        
    )


    





