from aiogram import Router
from .start import start_router
from .vehicles import vehicle_router
from app.bot.middlewares.db import DatabaseMiddleware


all_func_router: list[Router] = [start_router, vehicle_router]
for router in all_func_router:
    router.message.middleware(DatabaseMiddleware())
    router.callback_query.middleware(DatabaseMiddleware())

main_router = Router()
main_router.include_routers(
    start_router,
    vehicle_router
)

def get_main_router() -> Router:
    return main_router