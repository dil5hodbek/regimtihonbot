"""Imtihonni boshqarish: roʻyxatni ochish/yopish, yangi imtihon (ikki bosqichli tasdiq), arxiv."""
import contextlib

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from ...catalog import BRANCHES, SUBJECTS
from ...config import REQUIRED_CHANNEL
from ...database import exams, registrations, users
from ...keyboards import admin as admin_kb
from ...keyboards import user as user_kb
from ...locales import admin as A
from ...locales import messages as M
from ...services import broadcast as service
from ...utils.telegram import safe_edit
from .broadcast import start_mass_send
from .panel import show_panel
from .reports import send_branches_file, send_students_file

E = A.Exam
router = Router(name="admin-exams")


class ExamState(StatesGroup):
    new_title = State()     # yangi imtihon nomi (oxirgi tasdiqdan keyin)
    rename = State()        # joriy imtihonning yangi nomi


def _clean_title(text: str | None) -> str | None:
    """Admin kiritgan nom: 1–60 belgi, HTML belgilarisiz (xabarlar HTML rejimida yuboriladi)."""
    title = " ".join((text or "").split())
    if not 1 <= len(title) <= 60 or any(c in title for c in "<>&"):
        return None
    return title


# ─── Roʻyxatni ochish / yopish ─────────────────────────────────

@router.message(F.text == A.BUTTONS["close_reg"])
async def close_request(message: Message) -> None:
    await message.answer(E.CLOSE_CONFIRM, reply_markup=admin_kb.CLOSE_CONFIRM)


@router.message(F.text == A.BUTTONS["open_reg"])
async def open_request(message: Message) -> None:
    await message.answer(E.OPEN_CONFIRM, reply_markup=admin_kb.OPEN_CONFIRM)


@router.callback_query(F.data.in_({"adm:close", "adm:open"}))
async def toggle(call: CallbackQuery) -> None:
    opening = call.data == "adm:open"
    exams.set_open(opening)
    with contextlib.suppress(Exception):
        await call.message.delete()
    await show_panel(call.message, E.OPENED if opening else E.CLOSED)


@router.callback_query(F.data == "adm:no")
async def cancel(call: CallbackQuery) -> None:
    await safe_edit(call, E.CANCELLED)


# ─── Yangi imtihon ─────────────────────────────────────────────

@router.message(F.text == A.BUTTONS["new_exam"])
async def new_exam_step1(message: Message) -> None:
    exam = exams.current()
    await message.answer(E.new_step1(exams.label(exam), registrations.count(exam["id"])), reply_markup=admin_kb.NEW_STEP1)


@router.callback_query(F.data == "adm:new:2")
async def new_exam_step2(call: CallbackQuery) -> None:
    exam = exams.current()
    await safe_edit(call, E.new_step2(exams.label(exam), registrations.count(exam["id"])), admin_kb.NEW_STEP2)


def _notice(bot: Bot, title: str) -> service.SendOne:
    """Har bir foydalanuvchiga oʻz tilida «Roʻyxatdan oʻtish ochildi» xabari va roʻyxatdan oʻtish tugmasi."""
    texts = {lang: M.new_exam_opened(lang, title, [s.name(lang) for s in SUBJECTS], len(BRANCHES), REQUIRED_CHANNEL)
             for lang in ("uz", "ru")}  # matn har bir foydalanuvchi uchun qayta yigʻilmaydi

    async def send_one(user_id: int) -> None:
        lang = users.get_lang(user_id)
        await bot.send_message(user_id, texts[lang], reply_markup=user_kb.register_now(lang))
    return send_one


@router.callback_query(F.data == "adm:new:yes")
async def new_exam_confirmed(call: CallbackQuery, state: FSMContext) -> None:
    """Oxirgi tasdiqdan keyin imtihon nomi soʻraladi; imtihon nom kiritilgach boshlanadi."""
    with contextlib.suppress(Exception):
        await call.message.delete()
    await state.set_state(ExamState.new_title)
    await call.message.answer(E.ASK_TITLE, reply_markup=admin_kb.CANCEL)


@router.message(F.text == A.BUTTONS["rename"])
async def rename_request(message: Message, state: FSMContext) -> None:
    await state.set_state(ExamState.rename)
    await message.answer(E.ask_rename(exams.label(exams.current())), reply_markup=admin_kb.CANCEL)


# Nom kutilayotganda panelning boshqa tugmalari oʻz ishini qiladi (nom sifatida qabul qilinmaydi)
_TITLE_INPUT = F.text & ~F.text.in_(set(A.BUTTONS.values()) - {A.BUTTONS["cancel"]})


@router.message(ExamState.new_title, _TITLE_INPUT)
@router.message(ExamState.rename, _TITLE_INPUT)
async def receive_title(message: Message, state: FSMContext) -> None:
    if message.text == A.BUTTONS["cancel"]:
        await state.set_state(None)
        await show_panel(message, E.CANCELLED)
        return
    title = _clean_title(message.text)
    if not title:
        await message.answer(E.BAD_TITLE, reply_markup=admin_kb.CANCEL)
        return

    creating = await state.get_state() == ExamState.new_title.state
    await state.set_state(None)
    if not creating:
        await show_panel(message, E.renamed(exams.label(exams.rename_current(title))))
        return

    new = exams.start_new(title)
    await show_panel(message, E.new_done(exams.label(new)))

    # Barcha foydalanuvchilarga yangi imtihon ochilgani haqida xabar
    if service.is_running():
        await message.answer(E.NOTIFY_SKIPPED)
        return
    status = await message.answer(E.NOTIFY_STARTED)
    start_mass_send(status, _notice(message.bot, new["title"]), what="Xabar")


# ─── Arxiv ─────────────────────────────────────────────────────

@router.message(F.text == A.BUTTONS["archive"])
async def archive(message: Message) -> None:
    items = exams.archived()
    if not items:
        await message.answer(E.ARCHIVE_EMPTY)
        return
    await message.answer(E.ARCHIVE_TITLE, reply_markup=admin_kb.archive(
        [(E.archive_item(exams.label(e), e["total"]), e["id"]) for e in items]))


@router.callback_query(F.data.startswith("adm:arch:"))
async def archive_reports(call: CallbackQuery) -> None:
    exam = exams.get(int(call.data.rsplit(":", 1)[1]))
    if not exam:
        return
    await send_students_file(call.message, exam)
    await send_branches_file(call.message, exam)
