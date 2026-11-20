from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart

start_router = Router(name="start")

@start_router.message(CommandStart())
async def start_msg(msg: Message) -> None:
    await msg.answer("Добро пожаловать в Fleet Manager Bot!")