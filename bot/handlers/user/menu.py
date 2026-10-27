"""Buyruqlar (/start, /restart, /help, /cancel, /delete), til tanlash va asosiy menyu tugmalari."""
import contextlib

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from ...catalog import subject
from ...config import REQUIRED_CHANNEL
from ...database import exams, registrations, users
from ...keyboards import user as kb
from ...locales import messages as M
from ...utils.telegram import safe_edit
from .context import application_markup, application_text, both, show_application, show_menu

router = Router(name="user-menu")


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    users.touch(message.from_user.id, message.from_user.username)
    await state.clear()
    await message.answer(M.CHOOSE_LANG, reply_markup=kb.lang())


@router.message(Command("id"))
async def chat_id(message: Message) -> None:
    """Admin ID sini aniqlash uchun."""
    await message.answer(f"Chat ID: <code>{message.chat.id}</code>")


@router.message(Command("help"))
@router.message(F.text.in_(both("help")))
async def help_(message: Message, lang: str) -> None:
    await message.answer(M.HELP[lang])


@router.callback_query(F.data.in_({"lang:uz", "lang:ru"}))
async def choose_lang(call: CallbackQuery, state: FSMContext) -> None:
    lang = call.data.split(":")[1]
    users.touch(call.from_user.id, call.from_user.username)
    users.set_lang(call.from_user.id, lang)
    await state.clear()
    with contextlib.suppress(Exception):
        await call.message.delete()
    await show_menu(call.message, call.from_user, lang, M.WELCOME[lang])


@router.message(F.text.in_(both("my_app")))
async def my_application(message: Message, lang: str) -> None:
    if reg := registrations.get(message.from_user.id):
        await show_application(message, lang, reg)
    elif exams.is_open():
        await message.answer(M.NO_APP[lang], reply_markup=kb.register_now(lang))
    else:
        await message.answer(M.reg_closed(lang, REQUIRED_CHANNEL))


@router.callback_query(F.data == "exam:cancel")
async def exam_cancel_request(call: CallbackQuery, lang: str) -> None:
    if not exams.is_open():
        await safe_edit(call, M.reg_closed(lang, REQUIRED_CHANNEL))
        return
    if not (reg := registrations.get(call.from_user.id)):
        await safe_edit(call, M.NO_APP[lang], kb.register_now(lang))
        return
    s = subject(reg["subject"])
    await safe_edit(call, M.exam_cancel_confirm(lang, s.name(lang) if s else reg["subject"], reg["branch"]),
                    kb.exam_cancel_confirm(lang))


@router.callback_query(F.data == "exam:cancel:yes")
async def exam_cancel_confirmed(call: CallbackQuery, lang: str) -> None:
    if not exams.is_open():  # tasdiqlash oraligʻida roʻyxat yopilgan boʻlishi mumkin
        await safe_edit(call, M.reg_closed(lang, REQUIRED_CHANNEL))
        return
    registrations.delete(call.from_user.id)
    await safe_edit(call, M.EXAM_CANCELLED[lang], kb.register_now(lang))


@router.callback_query(F.data == "exam:show")
async def exam_show(call: CallbackQuery, lang: str) -> None:
    """Bekor qilishdan voz kechilganda kartani qayta koʻrsatish."""
    if reg := registrations.get(call.from_user.id):
        await safe_edit(call, application_text(lang, reg), application_markup(lang))
    else:
        await safe_edit(call, M.NO_APP[lang], kb.register_now(lang))


@router.message(F.text.in_(both("lang")))
async def change_lang(message: Message) -> None:
    await message.answer(M.CHOOSE_LANG, reply_markup=kb.lang())


@router.message(Command("cancel"))
@router.message(F.text.in_(both("cancel")))
async def cancel(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show_menu(message, message.from_user, lang, M.CANCELLED[lang])


@router.callback_query(F.data == "nav:cancel")
async def cancel_inline(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Roʻyxatdan oʻtishni inline tugma orqali bekor qilish: roʻyxat yopiladi, asosiy menyu qaytadi."""
    await state.clear()
    with contextlib.suppress(Exception):
        await call.message.delete()
    await show_menu(call.message, call.from_user, lang, M.CANCELLED[lang])


@router.callback_query(F.data == "nav:close")
async def close_inline(call: CallbackQuery) -> None:
    """Maʼlumot xabarini (filiallar roʻyxati, ariza) yopish."""
    with contextlib.suppress(Exception):
        await call.message.delete()


@router.message(Command("restart"))
async def restart(message: Message, state: FSMContext, lang: str) -> None:
    """Joriy jarayonni tozalab, asosiy menyuni qaytadan koʻrsatish (til saqlanadi)."""
    users.touch(message.from_user.id, message.from_user.username)
    await state.clear()
    await show_menu(message, message.from_user, lang, M.WELCOME[lang])


@router.message(Command("delete"))
async def delete_request(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(None)
    await message.answer(M.DELETE_CONFIRM[lang], reply_markup=kb.delete_confirm(lang))


@router.callback_query(F.data == "del:yes")
async def delete_confirmed(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Ariza, profil va sessiya oʻchiriladi: keyingi safar /start, til va parol qaytadan soʻraladi."""
    users.delete(call.from_user.id)
    await state.clear()
    with contextlib.suppress(Exception):
        await call.message.delete()
    await call.message.answer(M.DELETED[lang], reply_markup=ReplyKeyboardRemove())


@router.callback_query(F.data == "del:no")
async def delete_cancelled(call: CallbackQuery, lang: str) -> None:
    await safe_edit(call, M.CANCELLED[lang])
