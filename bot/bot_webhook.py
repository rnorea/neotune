import asyncio
from telegram import Bot
from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
BACKEND_URL = 'https://neotune.onrender.com'
SECRET_TOKEN = os.getenv('SECRET_TOKEN')
async def set_webhook():
    bot = Bot(token=BOT_TOKEN)
    webhook_url = f"{BACKEND_URL}/neotunebot"
    
    success = await bot.set_webhook(
        url=webhook_url,
        secret_token=SECRET_TOKEN
    )
    print(f"Webhook set status: {success}")


async def delete_webhook():
    bot = Bot(token=BOT_TOKEN)
    
    success = await bot.delete_webhook()
    print(f"Webhook deleted status: {success}")


if __name__ == "__main__":
    asyncio.run(set_webhook())