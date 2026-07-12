import asyncio
from telegram import Bot
from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN', "")
BACKEND_URL = os.getenv('BACKEND_URL', "")
NGROK_URL = os.getenv("NGROK_URL","")
SECRET_TOKEN = os.getenv('SECRET_TOKEN', "")

async def set_webhook(entry_point_url = BACKEND_URL):
    bot = Bot(token=BOT_TOKEN)
    webhook_url = f"{entry_point_url}/api/neotunebot"
    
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
    while True:
        op = int(input('\n0.Delete\n1.ngrok\n2.real server\noption: '))
        match op:
            case 0: asyncio.run(delete_webhook())
            case 1: asyncio.run(set_webhook(NGROK_URL))
            case 2: asyncio.run(set_webhook(BACKEND_URL))
            case _: print('Out of option\n')
    # asyncio.run(set_webhook(NGROK_URL))
    # asyncio.run(delete_webhook())
    # asyncio.run(set_webhook(BACKEND_URL))