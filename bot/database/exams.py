"""Imtihonlar (mavsumlar): bir vaqtda faqat bitta faol imtihon; oʻtganlari arxivda saqlanadi."""
import sqlite3

from ..utils.time import month_title, now
from .connection import db, ensure_current_exam


def label(exam: sqlite3.Row) -> str:
    """"№2 · Noyabr 2026"."""
    return f"№{exam['id']} · {exam['title']}"


# Joriy imtihon deyarli har bir xabarda kerak — xotirada saqlanadi, faqat shu modul orqali oʻzgaradi
_current: sqlite3.Row | None = None


def _invalidate() -> None:
    global _current
    _current = None


def current() -> sqlite3.Row:
    """Faol imtihon (har doim mavjud: kerak boʻlsa avtomatik yaratiladi)."""
    global _current
    if _current is None:
        row = db.execute("SELECT * FROM exams WHERE archived_at IS NULL ORDER BY id DESC LIMIT 1").fetchone()
        _current = row or get(ensure_current_exam(db))
    return _current


def current_id() -> int:
    return current()["id"]


def get(exam_id: int) -> sqlite3.Row | None:
    return db.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()


def is_open() -> bool:
    return bool(current()["is_open"])


def set_open(flag: bool) -> None:
    db.execute("UPDATE exams SET is_open = ? WHERE id = ?", (int(flag), current_id()))
    _invalidate()


def _unique_title(title: str) -> str:
    """Bir oyda ikkinchi imtihon ochilsa: "Noyabr 2026 · 2-sinov"."""
    taken = {r["title"] for r in db.execute("SELECT title FROM exams")}
    if title not in taken:
        return title
    n = 2
    while f"{title} · {n}-sinov" in taken:
        n += 1
    return f"{title} · {n}-sinov"


def start_new(title: str | None = None) -> sqlite3.Row:
    """Joriy imtihonni arxivlab, roʻyxati ochiq yangi imtihon boshlaydi (bitta tranzaksiyada).

    title — admin kiritgan nom; berilmasa joriy oy nomi ("Noyabr 2026")."""
    with db:
        db.execute("BEGIN")
        db.execute("UPDATE exams SET is_open = 0, archived_at = ? WHERE archived_at IS NULL", (now(),))
        exam_id = db.execute("INSERT INTO exams (title, is_open, created_at) VALUES (?, 1, ?)",
                             (_unique_title(title or month_title()), now())).lastrowid
    _invalidate()
    return get(exam_id)


def rename_current(title: str) -> sqlite3.Row:
    """Joriy imtihon nomini oʻzgartirish (boshqa imtihonda shu nom boʻlsa "· 2-sinov" qoʻshiladi)."""
    exam_id = current_id()
    with db:
        db.execute("BEGIN")
        db.execute("UPDATE exams SET title = '' WHERE id = ?", (exam_id,))  # oʻz eski nomi band hisoblanmasin
        db.execute("UPDATE exams SET title = ? WHERE id = ?", (_unique_title(title), exam_id))
    _invalidate()
    return get(exam_id)


def archived() -> list[sqlite3.Row]:
    """Arxivdagi imtihonlar (yangisi birinchi) va ulardagi arizalar soni."""
    return db.execute("""
        SELECT e.*, COUNT(r.id) AS total
        FROM exams e LEFT JOIN registrations r ON r.exam_id = e.id
        WHERE e.archived_at IS NOT NULL
        GROUP BY e.id ORDER BY e.id DESC
    """).fetchall()
