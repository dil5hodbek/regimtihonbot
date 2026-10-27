"""Umumiy middleware'lar: foydalanuvchi tili, tugma bosilishiga javob va Telegram soʻrovlarini qayta yuborish."""
import asyncio
import contextlib
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware, Bot
from aiogram.client.session.middlewares.base import BaseRequestMiddleware, NextRequestMiddlewareType
from aiogram.exceptions import TelegramNetworkError, TelegramRetryAfter
from aiogram.methods import TelegramMethod
from aiogram.methods.base import TelegramType
from aiogram.types import CallbackQuery, TelegramObject

from .database import users

log = logging.getLogger(__name__)


class Language(BaseMiddleware):
    """Foydalanuvchi tilini bazadan bir marta oʻqib, handlerlarga `lang` parametri sifatida uzatadi."""

    async def __call__(self, handler: Callable[[TelegramObject, dict], Awaitable[Any]],
                       event: TelegramObject, data: dict[str, Any]) -> Any:
        user = data.get("event_from_user")
        data["lang"] = users.get_lang(user.id) if user else "uz"
        return await handler(event, data)


class AnswerCallback(BaseMiddleware):
    """Tugma bosilishiga darhol javob: «yuklanmoqda» belgisi handler bilan parallel yoʻqoladi.

    Ogohlantirish oynasi chiqarishi mumkin boʻlgan tugmalarga (ALERT_CALLBACKS) javobni handler oʻzi beradi,
    bermasa — handlerdan keyin oddiy javob yuboriladi.
    """

    ALERT_CALLBACKS = frozenset({"chk:sub", "bc:send"})

    async def __call__(self, handler: Callable[[CallbackQuery, dict], Awaitable[Any]],
                       event: CallbackQuery, data: dict[str, Any]) -> Any:
        if event.data in self.ALERT_CALLBACKS:
            try:
                return await handler(event, data)
            finally:
                with contextlib.suppress(Exception):
                    await event.answer()  # handler oʻzi javob bergan boʻlsa — eʼtiborsiz

        early = asyncio.ensure_future(event.answer())  # aiogram metodi — awaitable, coroutine emas
        try:
            return await handler(event, data)
        finally:
            with contextlib.suppress(Exception):
                await early


class RetryRequests(BaseRequestMiddleware):
    """Telegram cheklovi (429) va vaqtinchalik tarmoq xatolarida so'rovni 3 martagacha qayta yuborish."""

    def __init__(self, attempts: int = 3, max_wait: float = 30) -> None:
        self.attempts = attempts
        self.max_wait = max_wait

    async def __call__(self, make_request: NextRequestMiddlewareType[TelegramType], bot: Bot,
                       method: TelegramMethod[TelegramType]) -> TelegramType:
        for attempt in range(1, self.attempts + 1):
            try:
                return await make_request(bot, method)
            except TelegramRetryAfter as e:
                if attempt == self.attempts or e.retry_after > self.max_wait:
                    raise
                log.warning("Telegram cheklovi: %s soniya kutilmoqda", e.retry_after)
                await asyncio.sleep(e.retry_after)
            except TelegramNetworkError:
                if attempt == self.attempts:
                    raise
                await asyncio.sleep(2 ** attempt)
        raise RuntimeError("unreachable")
