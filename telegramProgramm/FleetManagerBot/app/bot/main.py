import asyncio

from aiogram import Bot, Dispatcher

from setting.config import settings
from .routers import main_router

bot = Bot(settings.tlg_token)
dp = Dispatcher()

async def main() -> None:
    dp.include_router(main_router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())