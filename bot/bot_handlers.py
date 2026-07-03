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
    text = (
        "👋 **Welcome to Neotune Bot!**\n\n"
        "I can download your favorite audio (MP3) and video (MP4) files.\n\n"
        "💡 **Quick Tip:** Just paste a link here and I'll send you the MP3, "
        "or type `/help` to see all download options!"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "⚙️ **Useful Commands**\n\n"
        "• `/start` - Restart the bot\n"
        "• `/cmd` - View download commands\n"
        "• `/ex` - See an input example\n"
        "• `/limit` - View download restrictions\n"
        "• `/note` - Important service details\n"
        "• `/web` - Visit our official website\n"
        "• `/all` - See all details"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def website_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🖥️ **Our Website:** https://neotune.onrender.com\n\n"
        "📝 *Note: The server spins down when idle, so it might take a few moments to load. Thank you for your patience! 😉*"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def example_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🍕 **Example Usage**\n\n"
        "To download a song/video, use one of the formats below:\n\n"
        "🎵 **For Audio (MP3):**\n"
        "• Just paste the link: `https://youtube.com/...`\n"
        "• Or type: `/mp3 https://youtube.com/...`\n\n"
        "🎬 **For Video (MP4):**\n"
        "• Type: `/mp4 https://youtube.com/...`\n\n"
        "🍿 *Once received, please wait a moment while I process your file!*"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def cmd_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "⚙️ **Download Formats**\n\n"
        "🔊 **Audio (MP3):**\n"
        "• Send just the `<URL>`\n"
        "• `/mp3 <URL>`\n"
        "• `/audio <URL>`\n"
        "• `/song <URL>`\n\n"
        "📹 **Video (MP4):**\n"
        "• `/mp4 <URL>`\n"
        "• `/video <URL>`"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def limit_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "\n⬇️ **Download Limits**\n\n"
        "• Max **2** requests per minute.\n"
        "• Max **5** requests per 15 minutes.\n"
        "\n🤖 **Bot Limits**\n\n"
        "• **Bot Limits:** Max video length is **7 minutes** with dynamic quality.\n"
        "• **Web Advantage:** Use our website for up to **15-minute** videos and the highest quality available!\n\n"
        "🌐 https://neotune.onrender.com"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def notice_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📝 **Important Notices**\n\n"
        "• **First Load:** Our hosting spins down, so expect a small initial delay.\n"
        "• **Playlists:** Single videos only; playlists are not supported yet.\n"
        "\n⬇️ **Download Limits**\n\n"
        "• Max **2** requests per minute.\n"
        "• Max **5** requests per 15 minutes.\n"
        "\n🤖 **Bot Limits**\n\n"
        "• **Bot Limits:** Max video length is **7 minutes** with dynamic quality.\n"
        "• **Web Advantage:** Use our website for up to **15-minute** videos and the highest quality available!\n\n"
        "🌐 https://neotune.onrender.com"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "👋 **Welcome to Neotune Bot!**\n"
        "Your quick tool for downloading audio (MP3) and video (MP4).\n\n"
        
        "📌 **How to Download**\n"
        "• Send just the URL to download it as an **MP3** automatically.\n"
        "• Or use commands followed by the link:\n"
        "  ↳ `/mp3 <URL>` or `/audio <URL>`\n"
        "  ↳ `/mp4 <URL>` or `/video <URL>`\n\n"
        
        "⚙️ **Available Commands**\n"
        "• `/start` or `/help` — Show this menu\n"
        "• `/limit` — View download restrictions\n"
        "• `/note` or `/details` — View service notices\n"
        "• `/web` or `/website` — Get our website link\n"
        "• `/ex` or `/example` — See input examples\n\n"
        
        "⬇️ **Download Limits & Restrictions**\n"
        "• 2 requests per 1 minute | 5 requests per 15 minutes.\n"
        "• Supports audios up to **15 minutes** long.\n"
        "• Supports videos up to **7 minutes** long with dynamic quality.\n"
        "• Playlist downloads are not supported yet.\n\n"
        
        "📝 **Important Notice**\n"
        "Our server spins down when idle, so your first request might take a moment to load. Please be patient! 😉\n\n"
        
        "🖥️ **Need more? Visit our Website:**\n"
        "Get the best quality and download videos up to 15 mins here:\n"
        "👉 https://neotune.onrender.com"
    )

    await update.message.reply_text(help_text, parse_mode="Markdown")

async def global_fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Uhhh🤔, I don't understant what you're trying to do 😅\n"
        "Use /help to see the commands 😉"
        
    )


    





