from telegram import Update
from telegram.ext import ContextTypes
from bot.handle_logic import download_mp3, download_mp4, download_media

# download funcs
async def mp3_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Please provide a URL. Usage: /mp3 https://...")
        return
    url_str = context.args[0]

    await download_media(url_str, update, context)

async def mp4_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Please provide a URL. Usage: /mp3 https://...")
        return
    
    url_str = context.args[0]

    # await download_mp4(url_str, update, context)
    await download_media(url_str, update, context,
                         media_type='video', format_type='mp4')

async def raw_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url_str = update.message.text

    await download_media(url_str, update, context)

# text funcs, non download funcs
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "\n👋 Hello! I am Neotune Bot. "
        "\n\nYou can download audio (mp3) and video (mp4) "
        "\nUse a commnad following by the url. " \
        "\nOr drop the url and I will send you the mp3 file 😀"
        '\n\nIf you need help just /help or go to our website: https://neotune.onrender.com'
    )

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
        "\n\t• Neotune bot only supports downloading a video less than 10min with dynamic quality"
        "\n\t• Download via our website for up to 30min video and best quality"
        "\n\t• Our website: https://neotune.onrender.com"
    )

async def global_fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Uhhh🤔, I don't understant what you're trying to do 😅\n"
        "Use /help to see the commands 😉"
        
    )


    





