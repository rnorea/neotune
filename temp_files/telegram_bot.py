import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

BOT_TOKEN = "8292151859:AAG0XvbMjSCzmaJ4-30jpQPN3uczV0rxsCw"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Option 1", callback_data="opt1"),
            InlineKeyboardButton(text="Option 1", callback_data="opt1"),
            InlineKeyboardButton(text="Option 2", callback_data="opt2"),
        ],
        [
            InlineKeyboardButton(text="🌐 Visit Google", url="https://google.com"),
        ],
    ])

    await message.answer("Choose an option:", reply_markup=keyboard)


@dp.callback_query(F.data == "opt1")
async def handle_opt1(callback: CallbackQuery):
    await callback.answer(
        text="🛒 Loading your shopping cart...", 
        show_alert=False
    )  # clears the loading spinner
    await callback.message.edit_text("You chose Option 1!")


@dp.callback_query(F.data == "opt2")
async def handle_opt2(callback: CallbackQuery):
    await callback.answer("Option 2 selected!", show_alert=True)  # popup alert
    await callback.message.edit_text("You chose Option 2!")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    print('start')
    asyncio.run(main())