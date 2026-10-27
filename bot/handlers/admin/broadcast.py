"""Reklama yuborish: post qabul qilish → ko'rinishi → tasdiqlash → fonda yuborish va hisobot."""
import asyncio

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from ...database import exams, users
from ...keyboards import admin as admin_kb
from ...locales import admin as A
from ...services import broadcast as service

B = A.Broadcast
router = Router(name="admin-broadcast")

_tasks: set[asyncio.Task] = set()  # fon vazifalari yig'ib olinmasligi uchun havola saqlanadi


class BroadcastState(StatesGroup):
    post = State()


@router.message(Command("reklama"))
@router.message(F.text == A.BUTTONS["broadcast"])
async def ask_post(message: Message, state: FSMContext) -> None:
    if service.is_running():
        await message.answer(B.BUSY)
        return
    await state.update_data(broadcast=None)
    await state.set_state(BroadcastState.post)
    await message.answer(B.ASK, reply_markup=admin_kb.CANCEL)


@router.message(BroadcastState.post)
async def receive_post(message: Message, state: FSMContext) -> None:
    """Admin yuborgan har qanday post (matn, rasm, video, fayl, forward) reklama sifatida qabul qilinadi."""
    await state.set_state(None)
    if message.text == A.BUTTONS["cancel"]:
        await message.answer(B.CANCELLED, reply_markup=admin_kb.panel(exams.is_open()))
        return

    markup = message.reply_markup
    await state.update_data(broadcast={
        "chat_id": message.chat.id,
        "message_id": message.message_id,
        "markup": markup.model_dump(exclude_none=True) if markup else None,
    })
    await message.answer(B.PREVIEW, reply_markup=admin_kb.panel(exams.is_open()))
    await message.copy_to(message.chat.id, reply_markup=markup)
    await message.answer(B.confirm(len(users.active_ids())), reply_markup=admin_kb.BROADCAST_CONFIRM)


@router.callback_query(F.data == "bc:cancel")
async def cancel(call: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(broadcast=None)
    await call.message.edit_text(B.CANCELLED)


@router.callback_query(F.data == "bc:send")
async def send(call: CallbackQuery, state: FSMContext) -> None:
    post = (await state.get_data()).get("broadcast")
    if not post:
        await call.message.edit_text(B.EXPIRED)
        return
    if service.is_running():
        await call.answer(B.ALREADY_RUNNING, show_alert=True)
        return
    await state.update_data(broadcast=None)

    status = await call.message.edit_text(B.STARTED)
    markup = InlineKeyboardMarkup.model_validate(post["markup"]) if post["markup"] else None
    start_mass_send(status, service.copy_post(call.bot, post["chat_id"], post["message_id"], markup))


def start_mass_send(status: Message, send_one: service.SendOne, what: str = "Reklama") -> None:
    """Ommaviy yuborishni fonda boshlash; status xabarida jarayon va yakuniy hisobot koʻrsatiladi.

    Fonda ishlaydi — yuborish davomida bot boshqa foydalanuvchilarga javob berishda davom etadi.
    """
    async def update(s: dict, done: bool) -> None:
        await status.edit_text(B.report(s, done, what))

    async def run() -> None:
        try:
            s = await service.broadcast(send_one, lambda s: update(s, False))
            await update(s, True)
        except Exception as e:
            await status.answer(B.failed(str(e)))

    task = asyncio.create_task(run())
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
