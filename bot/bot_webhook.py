import asyncio
from telegram import Bot
from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
BACKEND_URL = os.getenv('BACKEND_URL')
SECRET_TOKEN = os.getenv('SECRET_TOKEN')

async def set_webhook():
    bot = Bot(token=BOT_TOKEN)
    webhook_url = f"{BACKEND_URL}/neotunebot"
    secret = SECRET_TOKEN
    
    success = await bot.set_webhook(
        url=webhook_url,
        secret_token=secret 
    )
    print(f"Webhook set status: {success}")

if __name__ == "__main__":
    asyncio.run(set_webhook())