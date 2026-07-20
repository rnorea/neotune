import os
import asyncio
import shutil
from functools import partial
from telegram import Update
from telegram.ext import ContextTypes
from dotenv import load_dotenv

from process_logic.logic import run_sync_download
from process_logic.duplicate_req import is_duplicate_req

load_dotenv()
RESPONSE_ON_DUPLICATE_REQ = os.getenv('RESPONSE_ON_DUPLICATE_REQ', False)



# separate funcs, really similar codes
async def download_mp3(url_str, update: Update, context: ContextTypes.DEFAULT_TYPE,
                       *, delete_after=False):

    status_message = await update.message.reply_text("⏳ Processing your request...")

    media_type = 'audio'
    format_type = 'mp3'
    
    try:
        print(f'Start downloading audio {format_type}')
        info = await asyncio.to_thread(
            run_sync_download, 
            url_str, 
            media_type,
            format_type
        )

        file_path = info['file_path']
        title = info['title']
        folder_path = os.path.expanduser(f"~/temp/{info['user_id']}")

        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")

            print('--> finding the file')
            with open(file_path, "rb") as audio_file:
                print('--> file found')
                await update.message.reply_audio(
                    audio=audio_file, 
                    title=f"{title}.mp3",
                    caption="Here is your processed audio!"
                )
                print('--> file sent')

            if delete_after:
                shutil.rmtree(folder_path)
                print('--> file deleted')
        else:
            print('--> file not found')
            await status_message.edit_text("❌ Error: Processed file could not be found.")

    except Exception as e:
        print(f"\n===> An error occurred: {e}")
        await status_message.edit_text(f"❌ An error occurred")

async def download_mp4(url_str, update: Update, context: ContextTypes.DEFAULT_TYPE,
                       *, delete_after=False):

    status_message = await update.message.reply_text("⏳ Processing your request...")

    media_type = 'video'
    format_type = 'mp4'
    
    try:
        print(f'Start downloading video {format_type}')

        video_quality = ['size', 'telegram']
        download_func = partial(
            run_sync_download, 
            url_str,                   
            media_type, 
            format_type,
            video_quality=video_quality
        )
        info = await asyncio.to_thread(download_func)
        # info = await run_sync_download(  #     url_str,                   
        # #     media_type, 
        # #     format_type,
        # #     video_quality=video_quality)

        file_path = info['file_path']
        folder_path = os.path.expanduser(f"~/temp/{info['user_id']}")

        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")

            print('--> finding the file')
            with open(file_path, "rb") as video_file:
                print('--> file found')
                await update.message.reply_video(
                    video=video_file, 
                    caption="Here is your processed video!",
                    supports_streaming=True  
                )
                print('--> file sent')

            if delete_after:
                shutil.rmtree(folder_path)
                print('--> file deleted')
        else:
            print('--> file not found')
            await status_message.edit_text("❌ Error: Processed file could not be found.")

    except Exception as e:
        print(f"\n===> An error occurred: {e}")
        await status_message.edit_text(f"❌ An error occurred")

# integrad functions above into dynmic one
async def download_media(
    url_str: str, 
    update: Update, 
    context: ContextTypes.DEFAULT_TYPE, 
    *, 
    media_type: str = 'audio',
    format_type: str = 'mp3',
    delete_after: bool = True
):
        
    try:
        identifier = f"tg:{update.effective_user.id}"
        if RESPONSE_ON_DUPLICATE_REQ and is_duplicate_req(identifier, format_type, url_str):
            print('\n[Duplicate Request] Ignored\n')
            status_message = await update.message.reply_text(
                "✅ URL is sent once already!\n"
                "\nPlease wait 5mn to process that URL again 😊."
                )
            return
        
        status_message = await update.message.reply_text("⏳ Processing your request...")

        print(f'\n(bot handle logic) ===> Start downloading {media_type} ({format_type})')
        
        video_quality = None
        limit_length = None
        if media_type=='video':
            video_quality = ['size', 'telegram']
            limit_length = 450 # below 8 minutes
       

        # run the synchronous download in a separate thread
        download_func = partial(
            run_sync_download, 
            url_str, 
            media_type, 
            format_type,
            video_quality= video_quality,
            identifier= identifier
            # limit_length= limit_length
        )
        '''
        async with context.bot_data["download_semaphore"]:
            info = await asyncio.to_thread(download_func)
        '''
        info = await asyncio.to_thread(download_func)

        limit = info.get('limit', False)
        if limit:
            limit_text = '15 minutes' if limit.get('15') else '1 minute'
            await status_message.edit_text(
                f"❌ You have reached the limit with {limit_text} cooldown." 
                "\n\nUse /limit to see the details😊"
            )
            return
        
        # should modify get_file_path to return folderpath, filename, file_path
        # file_path = info['file_path']
        title = info.get('title', 'Processed Media')
        folder_path = os.path.expanduser(f"~/temp/{info['user_id']}")
        # filename= [i for i in os.listdir(folder_path) if i!='cookies.txt' and 'cache' not in i][0]
        filename = f"m-{info.get('user_id')}.{format_type}"
        file_path = os.path.join(folder_path, filename)

        # print('\nsize: ', info['size_on_disk'])
        print('\n===> finding file')
        if os.path.exists(file_path):
            await status_message.edit_text("🚀 Uploading to Telegram...")
            print('--> file found')

            with open(file_path, "rb") as media_file:
                print(f'--> sending {media_type} {format_type}')
                match f'{media_type}-{format_type}':
                    case 'audio-mp3' | 'audio-wav' | 'audio-m4a':
                        await update.message.reply_audio(
                            write_timeout=120,
                            read_timeout=120,
                            audio=media_file, 
                            title=f"{title}.{format_type}",
                            caption=f"Here is your processed audio!"
                        )
                    case 'video-mp4' | 'video-mkv':
                        await update.message.reply_video(
                            write_timeout=120,
                            read_timeout=120,
                            video=media_file, 
                            caption="Here is your processed video!",
                            supports_streaming=True  
                        )    
                        
                    case _: # default, most likely not running
                        await update.message.reply_document(
                            document=media_file,
                            caption=f"Uploaded {title}.{format_type} as a generic file."
                        )
                print('--> file sent')
            await status_message.edit_text("😊This same URL will be accepted again in 5minutes.")
            if delete_after:
                shutil.rmtree(folder_path)
                print('--> file deleted\n')
        else:
            print('--> file not found')
            await status_message.edit_text("❌ Error: Processed file could not be found.")

    except Exception as e:
        print(f"\n===> An error occurred: {e}")
        await status_message.edit_text("❌ An error occurred")