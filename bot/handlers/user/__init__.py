"""Foydalanuvchi qismi. Tartib muhim: menyu tugmalari matnli bosqichlardan (ism, telefon) oldin tekshiriladi."""
from aiogram import F, Router
from aiogram.types import Message

from ...locales import messages as M
from . import branches_directory, menu, registration
from .context import both, show_menu

fallback = Router(name="user-fallback")


@fallback.message(F.text.in_(both("back")))
async def back_to_menu(message: Message, lang: str) -> None:
    """Faol bosqich boʻlmaganda «⬅️ Orqaga» asosiy menyuga qaytaradi."""
    await show_menu(message, message.from_user, lang, M.MAIN_MENU[lang])


@fallback.message()
async def anything_else(message: Message, lang: str) -> None:
    await show_menu(message, message.from_user, lang, M.USE_BUTTONS[lang])


router = Router(name="user")
router.include_routers(menu.router, branches_directory.router, registration.router, fallback)
