from telegram.ext import Application, CommandHandler, filters, MessageHandler
import os
from dotenv import load_dotenv
import bot.bot_handlers as b
from telegram.request import HTTPXRequest

load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')

ptb_app = Application.builder().concurrent_updates(True).token(BOT_TOKEN).build()

ptb_app.add_handler(CommandHandler("start", b.start_command))
ptb_app.add_handler(CommandHandler("help", b.help_command))
ptb_app.add_handler(CommandHandler("limit", b.limit_command))
ptb_app.add_handler(CommandHandler("all", b.all_command))

ptb_app.add_handler(CommandHandler("web", b.website_command))
ptb_app.add_handler(CommandHandler("website", b.website_command))


ptb_app.add_handler(CommandHandler("commands", b.cmd_command))
ptb_app.add_handler(CommandHandler("cmd", b.cmd_command))

ptb_app.add_handler(CommandHandler("note", b.notice_command))
ptb_app.add_handler(CommandHandler("details", b.notice_command))

ptb_app.add_handler(CommandHandler("example", b.example_command))
ptb_app.add_handler(CommandHandler("ex", b.example_command))

ptb_app.add_handler(CommandHandler("mp3", b.mp3_command))
ptb_app.add_handler(CommandHandler("audio", b.mp3_command))
ptb_app.add_handler(CommandHandler("song", b.mp3_command))

ptb_app.add_handler(CommandHandler("mp4", b.mp4_command))
ptb_app.add_handler(CommandHandler("video", b.mp4_command))

ptb_app.add_handler(MessageHandler(filters.TEXT & filters.Entity("url"), b.raw_url))

ptb_app.add_handler(MessageHandler(filters.ALL, b.global_fallback))

# ptb_app.add_handler(MessageHandler(filters.TEXT, raw_command))
