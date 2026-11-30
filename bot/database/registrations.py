"""Imtihonga roʻyxatdan oʻtish arizalari. Har bir imtihonda bitta foydalanuvchi — bitta ariza (qayta topshirilsa yangilanadi).

exam_id koʻrsatilmasa — joriy (faol) imtihon.
"""
import sqlite3

from ..utils.time import now
from . import exams
from .connection import db


def get(telegram_id: int, exam_id: int | None = None) -> sqlite3.Row | None:
    return db.execute("SELECT * FROM registrations WHERE telegram_id = ? AND exam_id = ?",
                      (telegram_id, exam_id or exams.current_id())).fetchone()


def save(*, telegram_id: int, username: str | None, full_name: str, phone: str, region: str,
         district: str | None, branch: str, subject: str, exam_lang: str,
         level: str | None = None) -> sqlite3.Row:
    """Joriy imtihonga arizani saqlaydi va bazadagi yozuvni (ariza raqami bilan) qaytaradi."""
    ts, exam_id = now(), exams.current_id()
    db.execute(
        """INSERT INTO registrations
             (exam_id, telegram_id, username, full_name, phone, region, district, branch, subject, exam_lang,
              level, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(telegram_id, exam_id) DO UPDATE SET
             username = excluded.username, full_name = excluded.full_name, phone = excluded.phone,
             region = excluded.region, district = excluded.district, branch = excluded.branch,
             subject = excluded.subject, exam_lang = excluded.exam_lang,
             level = excluded.level, updated_at = excluded.updated_at""",
        (exam_id, telegram_id, username, full_name, phone, region, district, branch, subject, exam_lang, level, ts, ts),
    )
    return get(telegram_id, exam_id)


def delete(telegram_id: int) -> None:
    """Joriy imtihondagi arizani bekor qilish (foydalanuvchi profili va parol tasdigʻi saqlanadi)."""
    db.execute("DELETE FROM registrations WHERE telegram_id = ? AND exam_id = ?", (telegram_id, exams.current_id()))


def all_(exam_id: int | None = None) -> list[sqlite3.Row]:
    return db.execute("SELECT * FROM registrations WHERE exam_id = ? ORDER BY id",
                      (exam_id or exams.current_id(),)).fetchall()


def count(exam_id: int | None = None) -> int:
    return db.execute("SELECT COUNT(*) FROM registrations WHERE exam_id = ?",
                      (exam_id or exams.current_id(),)).fetchone()[0]
