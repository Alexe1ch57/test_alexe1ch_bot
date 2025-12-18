import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from openai import OpenAI
import os
from dotenv import load_dotenv

# ====== НАСТРОЙКИ ======
load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()
client = OpenAI(api_key=OPENAI_API_KEY)

# user_id -> messages
dialog_history = {}

new_request_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🆕 Новый запрос", callback_data="new_request")]
    ]
)

@dp.message(Command("start"))
async def start(message: types.Message):
    dialog_history[message.from_user.id] = []
    await message.answer(
        "Привет! 👋 Напиши любой текст.",
        reply_markup=new_request_kb
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "Отправь сообщение — я отвечу с учётом контекста.\n"
        "Контекст очищается по /start и кнопке «Новый запрос»."
    )

@dp.callback_query(lambda c: c.data == "new_request")
async def new_request(callback: types.CallbackQuery):
    dialog_history[callback.from_user.id] = []
    await callback.message.answer("Контекст очищен ✨")
    await callback.answer()

@dp.message()
async def chat(message: types.Message):
    user_id = message.from_user.id

    dialog_history.setdefault(user_id, [])
    dialog_history[user_id].append(
        {"role": "user", "content": message.text}
    )

    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=dialog_history[user_id]
        )

        answer = response.output_text

        dialog_history[user_id].append(
            {"role": "assistant", "content": answer}
        )

        await message.answer(answer, reply_markup=new_request_kb)

    except Exception as e:
        await message.answer("❌ Ошибка OpenAI API")
        print(e)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())