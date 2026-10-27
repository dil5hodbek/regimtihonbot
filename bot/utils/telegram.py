"""Telegram bilan ishlash uchun yordamchi funksiyalar."""
import asyncio
import contextlib
from collections.abc import Awaitable

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message, ReplyKeyboardMarkup


async def safe_edit(call: CallbackQuery, text: str, markup: InlineKeyboardMarkup | None = None) -> None:
    """Tugma bosilgan xabarni tahrirlash. Bir xil matn bilan tahrirlash xatosi e'tiborsiz qoldiriladi."""
    try:
        await call.message.edit_text(text, reply_markup=markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise


async def run(request: Awaitable):
    """aiogram metod obyektini (SendMessage va h.k.) coroutine'ga oʻrash — asyncio.gather uchun."""
    return await request


async def _silent_delete(message: Message) -> None:
    with contextlib.suppress(TelegramBadRequest):
        await message.delete()


async def set_reply_keyboard(message: Message, markup: ReplyKeyboardMarkup, then: Awaitable | None = None) -> None:
    """Pastki klaviaturani ortiqcha xabarsiz almashtirish: yordamchi xabar yuboriladi va darhol oʻchiriladi.

    Telegram klaviaturani xabar kelganda qoʻllaydi, xabar oʻchirilgach ham u saqlanib qoladi.
    then — keyingi soʻrov (masalan, roʻyxat xabari): oʻchirish bilan parallel yuboriladi, kutish vaqti qisqaradi.
    """
    helper = await message.answer("⌨️", reply_markup=markup)
    await asyncio.gather(_silent_delete(helper), *([run(then)] if then else []))


async def delete_many(bot: Bot, chat_id: int, message_ids: list[int]) -> None:
    """Bir nechta xabarni parallel oʻchirish (xatolar eʼtiborsiz)."""
    async def one(message_id: int) -> None:
        with contextlib.suppress(Exception):
            await bot.delete_message(chat_id, message_id)
    await asyncio.gather(*(one(m) for m in message_ids))


async def answer_long(message: Message, text: str) -> None:
    """Telegram xabar chegarasi 4096 belgi — uzun matnni qatorlar bo'yicha bo'laklab yuborish."""
    chunks, cur = [], ""
    for line in text.split("\n"):
        if len(cur) + len(line) + 1 > 3900:
            chunks.append(cur)
            cur = ""
        cur += line + "\n"
    chunks.append(cur)
    for c in chunks:
        await message.answer(c)
