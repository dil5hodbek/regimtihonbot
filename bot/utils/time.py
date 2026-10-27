"""O'zbekiston vaqti (UTC+5, yozgi vaqt yo'q)."""
from datetime import datetime, timedelta, timezone

TASHKENT = timezone(timedelta(hours=5))


def now() -> str:
    """"YYYY-MM-DD HH:MM:SS"."""
    return datetime.now(TASHKENT).strftime("%Y-%m-%d %H:%M:%S")


UZ_MONTHS = ("Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun",
             "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr")


def month_title() -> str:
    """Imtihon nomi joriy oy boʻyicha: "Noyabr 2026"."""
    d = datetime.now(TASHKENT)
    return f"{UZ_MONTHS[d.month - 1]} {d.year}"


def human_date(ts: str) -> str:
    """"2026-10-27 13:05:00" → "27.10.2026 13:05"."""
    return datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y %H:%M")


def stamp() -> str:
    """Fayl nomlari uchun: "YYYY-MM-DD-HH-MM"."""
    return datetime.now(TASHKENT).strftime("%Y-%m-%d-%H-%M")
