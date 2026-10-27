"""Boshqaruv paneliga kirish (/admin yoki «⚙️ Boshqaruv paneli») va chiqish."""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from ...database import exams, registrations
from ...keyboards import admin as admin_kb
from ...keyboards import user as user_kb
from ...locales import admin as A
from ...locales.messages import MENU

router = Router(name="admin-panel")


async def show_panel(message: Message, text: str | None = None) -> None:
    """Panel klaviaturasi va joriy imtihon holati (text berilsa — holatdan oldin shu matn)."""
    exam = exams.current()
    status = A.panel(exams.label(exam), bool(exam["is_open"]), registrations.count(exam["id"]))
    await message.answer(f"{text}\n\n{status}" if text else status, reply_markup=admin_kb.panel(bool(exam["is_open"])))


@router.message(Command("admin"))
@router.message(F.text.in_({MENU["admin_enter"]["uz"], MENU["admin_enter"]["ru"]}))
async def enter(message: Message, state: FSMContext) -> None:
    await state.set_state(None)
    await show_panel(message)


@router.message(F.text == A.BUTTONS["exit"])
async def leave(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(None)
    await state.update_data(broadcast=None)
    await message.answer(A.EXITED[lang], reply_markup=user_kb.menu(lang, is_admin=True))
