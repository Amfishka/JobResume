from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from enum import StrEnum
from sqlalchemy.ext.asyncio import AsyncSession

class VCommand(StrEnum):
    VEHICLES = "vehicles"

vehicle_router = Router(name="vehicle_router")

@vehicle_router.message(Command(VCommand.VEHICLES))
async def vehicles_msg(msg: Message, session: AsyncSession) -> None:
    await msg.answer("Раздел автомобилей")