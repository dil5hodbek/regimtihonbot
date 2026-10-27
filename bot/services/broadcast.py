"""Ommaviy yuborish (reklama, yangi imtihon haqida xabar): barcha faol foydalanuvchilarga.

Algoritm: navbat + bir nechta parallel ishchi + umumiy tezlik cheklagich. Tarmoq kechikishi tezlikni
pasaytirmaydi (ishchilar parallel), Telegram chegarasi (~30 xabar/soniya) esa oshmaydi (cheklagich).
Jarayon haqida hisobot alohida vazifada har PROGRESS_EVERY soniyada yuboriladi.
"""
import asyncio
import contextlib
import logging
import time
from collections.abc import Awaitable, Callable

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.types import InlineKeyboardMarkup

from ..database import users

log = logging.getLogger(__name__)

RATE = 29.0           # xabar/soniya — Telegram chegarasi (30/s) ostida eng yuqori xavfsiz tezlik
WORKERS = 16          # bir vaqtda yuborilayotgan soʻrovlar (tarmoq kechikishini qoplaydi)
PROGRESS_EVERY = 3.0  # soniya

_lock = asyncio.Lock()  # bir vaqtda faqat bitta ommaviy yuborish

SendOne = Callable[[int], Awaitable[object]]


def is_running() -> bool:
    return _lock.locked()


class RateLimiter:
    """Bir tekis tezlik: barcha ishchilar uchun umumiy, ketma-ket ruxsatlar orasida kamida 1/rate soniya."""

    def __init__(self, rate: float) -> None:
        self.interval = 1.0 / rate
        self._next = 0.0
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:
            now = time.monotonic()
            delay = self._next - now
            self._next = max(now, self._next) + self.interval
        if delay > 0:
            await asyncio.sleep(delay)


def _is_unreachable(e: Exception) -> bool:
    """403 — botni bloklagan yoki akkaunt oʻchirilgan; 400 «chat not found» — chat mavjud emas."""
    return isinstance(e, TelegramForbiddenError) or (
        isinstance(e, TelegramBadRequest) and "chat not found" in str(e).lower())


def copy_post(bot: Bot, chat_id: int, message_id: int, markup: InlineKeyboardMarkup | None) -> SendOne:
    """Reklama: admin yuborgan postni (tugmalari bilan) nusxalash."""
    return lambda user_id: bot.copy_message(user_id, chat_id, message_id, reply_markup=markup)


async def broadcast(send_one: SendOne, on_progress: Callable[[dict], Awaitable[None]]) -> dict:
    """send_one(user_id) — bitta foydalanuvchiga yuborish (post nusxasi yoki tayyor xabar)."""
    async with _lock:
        ids = users.active_ids()
        stats = {"total": len(ids), "sent": 0, "blocked": 0, "failed": 0, "started": time.monotonic()}
        queue: asyncio.Queue[int] = asyncio.Queue()
        for user_id in ids:
            queue.put_nowait(user_id)
        limiter = RateLimiter(RATE)

        async def worker() -> None:
            while True:
                try:
                    user_id = queue.get_nowait()
                except asyncio.QueueEmpty:
                    return
                await limiter.wait()
                try:
                    await send_one(user_id)
                    stats["sent"] += 1
                except Exception as e:  # bitta foydalanuvchidagi xato butun jarayonni toʻxtatmaydi
                    if _is_unreachable(e):
                        users.set_blocked(user_id)
                        stats["blocked"] += 1
                    else:
                        log.warning("Reklama %s ga yetkazilmadi: %s", user_id, e)
                        stats["failed"] += 1

        async def reporter() -> None:
            while True:
                await asyncio.sleep(PROGRESS_EVERY)
                with contextlib.suppress(Exception):
                    await on_progress(stats)

        progress = asyncio.create_task(reporter())
        try:
            await asyncio.gather(*(worker() for _ in range(min(WORKERS, len(ids)) or 1)))
        finally:
            progress.cancel()
        return stats
