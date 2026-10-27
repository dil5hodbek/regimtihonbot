""".env sozlamalari."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    sys.exit("BOT_TOKEN .env faylida ko'rsatilmagan.")

# Bir nechta admin bo'lsa vergul bilan: ADMIN_IDS=111111111,222222222
ADMIN_IDS: frozenset[int] = frozenset(int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x)

# Ro'yxatdan o'tish paroli; bo'sh qoldirilsa parol so'ralmaydi
REG_PASSWORD = os.getenv("REG_PASSWORD", "").strip()

# Majburiy obuna kanali (natijalar va yangiliklar). Bo'sh qoldirilsa obuna tekshirilmaydi.
# Bot kanalda administrator bo'lishi kerak, aks holda a'zolikni tekshira olmaydi.
REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL", "@RegImtihon_uz").strip()
CHANNEL_URL = f"https://t.me/{REQUIRED_CHANNEL.lstrip('@')}" if REQUIRED_CHANNEL else ""

DB_PATH =(ROOT / os.getenv("DB_PATH", "data/bot.db")).resolve()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS
