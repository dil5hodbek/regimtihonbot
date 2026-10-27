"""Botni yig'ish: Bot, Dispatcher, FSM ombori, middleware'lar, handlerlar, xatolar va bot profili."""
import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeChat, ErrorEvent

from .config import ADMIN_IDS
from .database import users
from .database.storage import SQLiteStorage
from .handlers import router
from .locales import admin as A
from .locales.messages import ERROR
from .locales.profile import PROFILE
from .middlewares import AnswerCallback, Language, RetryRequests
from .utils.telegram import run

log = logging.getLogger("bot")


def create_bot(token: str, session: BaseSession | None = None) -> Bot:
    bot = Bot(token, session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    bot.session.middleware(RetryRequests())
    return bot


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=SQLiteStorage())

    # Bot faqat shaxsiy chatlarda ishlaydi
    dp.message.filter(F.chat.type == "private")
    dp.callback_query.filter(F.message.chat.type == "private")
    for observer in (dp.message, dp.callback_query):
        observer.outer_middleware(Language())
    dp.callback_query.middleware(AnswerCallback())

    dp.include_router(router)

    @dp.errors()
    async def on_error(event: ErrorEvent) -> None:
        log.exception("Xato: %s", event.exception, exc_info=event.exception)
        upd = event.update
        target = upd.message or (upd.callback_query and upd.callback_query.message)
        user = upd.message.from_user if upd.message else (upd.callback_query.from_user if upd.callback_query else None)
        if target and user:
            try:
                await target.answer(ERROR[users.get_lang(user.id)])
            except Exception:
                pass

    return dp


async def setup_profile(bot: Bot) -> None:
    """Buyruqlar menyusi va bot tavsifi (oʻzbek — standart, rus — rus tilidagi Telegram uchun). Soʻrovlar parallel."""
    requests = []
    for lang, code in (("uz", None), ("ru", "ru")):
        p = PROFILE[lang]
        commands = [BotCommand(command=c, description=d) for c, d in p["commands"].items()]
        requests += [
            bot.set_my_commands(commands, language_code=code),
            bot.set_my_description(p["description"], language_code=code),
            bot.set_my_short_description(p["short"], language_code=code),
        ]
    # Admin buyruqlari faqat adminlar menyusida koʻrinadi (admin botni bir marta /start qilgan boʻlishi kerak)
    admin_commands = [BotCommand(command=c, description=d) for c, d in A.COMMANDS]
    requests += [bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=i)) for i in ADMIN_IDS]

    for result in await asyncio.gather(*map(run, requests), return_exceptions=True):
        if isinstance(result, Exception):
            log.warning("Profil sozlamasi oʻrnatilmadi: %s", result)
