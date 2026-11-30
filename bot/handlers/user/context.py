"""Foydalanuvchi handlerlari uchun umumiy yordamchilar: FSM holatlari, menyu va maʼlumotlarni koʻrsatish.

Foydalanuvchi tili handlerlarga `lang` parametri sifatida Language middleware orqali keladi.
"""
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, User

from ...catalog import EXAM_LANGS, Branch, branch_by_name, district, level, region, subject
from ...config import is_admin
from ...database import exams
from ...keyboards import user as kb
from ...locales import messages as M
from ...utils.format import app_no, escape, format_phone
from ...utils.time import human_date


class Registration(StatesGroup):
    """Matn kutiladigan bosqichlar; tugma bilan tanlanadiganlari FSM maʼlumotida saqlanadi."""
    password = State()
    name = State()
    phone = State()


def both(key: str) -> set[str]:
    """Menyu tugmasining ikkala tildagi matni (F.text.in_ uchun)."""
    return {M.MENU[key]["uz"], M.MENU[key]["ru"]}


async def show_menu(message: Message, user: User, lang: str, text: str) -> None:
    await message.answer(text, reply_markup=kb.menu(lang, is_admin(user.id)))


def place_name(lang: str, region_key: str, district_key: str | None = None) -> str:
    r = region(region_key).name(lang)
    d = district(district_key)
    return f"{r}, {d.name(lang)}" if d else r


def branch_view(b: Branch) -> dict:
    """Filial kartasi uchun maʼlumotlar."""
    return {"name": b.name, "address": b.address}


def application_view(lang: str, d: dict) -> dict:
    """FSM yoki bazadagi ariza maʼlumotlarini xabar uchun tayyorlash (filial manzili katalogdan)."""
    b = branch_by_name(d["branch"])
    return {
        "name": escape(d["name"]),
        "phone": format_phone(d["phone"]),
        "branch": d["branch"],
        "address": b.address if b else None,
        "subject": subject(d["subject"]).name(lang),
        "exam_lang": EXAM_LANGS[d["exam_lang"]][lang],
        "level": lv.short(lang, subject(d["subject"]).start) if (lv := level(d.get("level"))) else None,
    }


def from_row(r) -> dict:
    return {"name": r["full_name"], "phone": r["phone"], "branch": r["branch"],
            "subject": r["subject"], "exam_lang": r["exam_lang"],
            "level": r["level"]}


def application_text(lang: str, reg) -> str:
    exam = exams.get(reg["exam_id"])
    return M.my_app(lang, app_no(reg["id"]), human_date(reg["updated_at"]), application_view(lang, from_row(reg)),
                    exam["title"] if exam else "")


def application_markup(lang: str):
    """Roʻyxat ochiq boʻlsa — oʻzgartirish va bekor qilish; yopiq boʻlsa — tugmalarsiz (faqat koʻrish)."""
    return kb.update(lang) if exams.is_open() else None


async def show_application(message: Message, lang: str, reg) -> None:
    """«Imtihonlarim» kartasi."""
    await message.answer(application_text(lang, reg), reply_markup=application_markup(lang))
