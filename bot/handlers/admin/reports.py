"""Hisobotlar: statistika, oʻquvchilar va filiallar Excel fayllari (joriy yoki arxivdagi imtihon boʻyicha)."""
import asyncio
import sqlite3

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, Message

from ...database import exams
from ...locales import admin as A
from ...services.excel.branches_report import build_branches_report
from ...services.excel.students_report import build_students_report
from ...services.statistics import collect
from ...utils.telegram import answer_long
from ...utils.time import human_date, now, stamp

router = Router(name="admin-reports")


async def _uploading(message: Message) -> None:
    await message.bot.send_chat_action(message.chat.id, ChatAction.UPLOAD_DOCUMENT)


async def send_students_file(message: Message, exam: sqlite3.Row) -> None:
    s, name = collect(exam["id"]), exams.label(exam)
    # Excel CPU ishi alohida oqimda (bot boshqalarga javob berishda davom etadi), «fayl yuklanmoqda» bilan parallel
    _, data = await asyncio.gather(_uploading(message), asyncio.to_thread(build_students_report, s["rows"], name))
    file = BufferedInputFile(data, filename=f"oquvchilar_imtihon{exam['id']}_{stamp()}.xlsx")
    await message.answer_document(file, caption=A.students_caption(s, name, human_date(now())))


async def send_branches_file(message: Message, exam: sqlite3.Row) -> None:
    s, name = collect(exam["id"]), exams.label(exam)
    t = s["tally"]
    _, data = await asyncio.gather(_uploading(message),
                                   asyncio.to_thread(build_branches_report, t.by_branch_subject_lang, t.by_branch))
    file = BufferedInputFile(data, filename=f"filiallar_imtihon{exam['id']}_{stamp()}.xlsx")
    await message.answer_document(file, caption=A.branches_caption(s, name, human_date(now())))


@router.message(Command("stats"))
@router.message(F.text == A.BUTTONS["stats"])
async def send_stats(message: Message) -> None:
    exam = exams.current()
    await answer_long(message, A.stats(collect(exam["id"]), exams.label(exam), human_date(now())))


@router.message(Command("users"))
@router.message(F.text == A.BUTTONS["students"])
async def send_students(message: Message) -> None:
    await send_students_file(message, exams.current())


@router.message(Command("filiallar"))
@router.message(F.text == A.BUTTONS["branches"])
async def send_branches(message: Message) -> None:
    await send_branches_file(message, exams.current())
