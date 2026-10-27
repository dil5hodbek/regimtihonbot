"""Bot foydalanuvchilari: til, parol tasdiqlangani (imtihon boʻyicha), botni bloklagani."""
from ..utils.time import now
from . import exams
from .connection import db


def touch(user_id: int, username: str | None) -> None:
    """Foydalanuvchini qo'shish yoki yangilash; botga qaytgan foydalanuvchi yana faol hisoblanadi."""
    db.execute(
        """INSERT INTO users (telegram_id, username, first_seen) VALUES (?, ?, ?)
           ON CONFLICT(telegram_id) DO UPDATE SET username = excluded.username, blocked = 0""",
        (user_id, username, now()),
    )


# Til har bir xabarda kerak boʻladi — xotirada saqlanadi (bot bitta jarayonda ishlaydi, kesh doim toʻgʻri)
_lang_cache: dict[int, str] = {}


def clear_cache() -> None:
    _lang_cache.clear()


def set_lang(user_id: int, lang: str) -> None:
    db.execute("UPDATE users SET lang = ? WHERE telegram_id = ?", (lang, user_id))
    _lang_cache[user_id] = lang


def get_lang(user_id: int) -> str:
    if (lang := _lang_cache.get(user_id)) is None:
        row = db.execute("SELECT lang FROM users WHERE telegram_id = ?", (user_id,)).fetchone()
        lang = _lang_cache[user_id] = (row and row["lang"]) or "uz"
    return lang


# verified ustunida parol tasdiqlangan imtihon id si saqlanadi (0 — tasdiqlanmagan).
# Parol har bir imtihon uchun bir marta soʻraladi: yangi imtihon ochilganda yana soʻraladi.

def is_verified(user_id: int) -> bool:
    """Foydalanuvchi joriy imtihon uchun parolni tasdiqlaganmi."""
    row = db.execute("SELECT verified FROM users WHERE telegram_id = ?", (user_id,)).fetchone()
    return bool(row) and row["verified"] == exams.current_id()


def set_verified(user_id: int) -> None:
    db.execute("UPDATE users SET verified = ? WHERE telegram_id = ?", (exams.current_id(), user_id))


def active_ids() -> list[int]:
    return [r["telegram_id"] for r in db.execute("SELECT telegram_id FROM users WHERE blocked = 0 ORDER BY rowid")]


def set_blocked(user_id: int) -> None:
    db.execute("UPDATE users SET blocked = 1 WHERE telegram_id = ?", (user_id,))


def delete(user_id: int) -> None:
    """Foydalanuvchini butunlay oʻchirish: arizasi va profili (til, parol tasdigʻi) bitta tranzaksiyada."""
    with db:
        db.execute("BEGIN")
        db.execute("DELETE FROM registrations WHERE telegram_id = ?", (user_id,))
        db.execute("DELETE FROM users WHERE telegram_id = ?", (user_id,))
    _lang_cache.pop(user_id, None)
