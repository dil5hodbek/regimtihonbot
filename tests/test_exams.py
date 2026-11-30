"""Imtihon mavsumlari: roʻyxatni ochish/yopish, yangi imtihon, parol har imtihonda bir marta, arxiv, migratsiya."""
import asyncio
import sqlite3

import pytest

from bot.database import connection, exams, registrations, users
from bot.handlers.user import registration
from bot.services import broadcast as service

ADMIN = 42
REGISTER = "📝 Roʻyxatdan oʻtish"


@pytest.fixture(autouse=True)
def always_reopen():
    """Har bir testdan keyin roʻyxat ochiq holatga qaytadi (boshqa testlarga taʼsir qilmasin)."""
    yield
    exams.set_open(True)


async def register_user(h, uid: int, branch_cb: str = "br:46") -> None:
    u = h.user(uid)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press(branch_cb)
    await u.text("Rakhmonov Avaz")
    await u.contact("998901112233")
    await u.press("sub:physics")
    await u.press("lvl:A")
    await u.press("nav:confirm")


async def wait_until(cond, timeout=3.0):
    for _ in range(int(timeout / 0.02)):
        if cond():
            return
        await asyncio.sleep(0.02)


async def test_close_and_open_registration(h):
    await register_user(h, 601)
    a = h.user(ADMIN)
    await a.text("⚙️ Boshqaruv paneli")
    assert "🔴 Roʻyxatni yopish" in h.reply_buttons()

    await a.text("🔴 Roʻyxatni yopish")
    assert "Roʻyxatni yopasizmi?" in h.last()[1]
    await a.press("adm:close")
    _, text, _, _ = h.last()
    assert "Roʻyxat yopildi" in text and "🔴 yopiq" in text
    assert "🟢 Roʻyxatni ochish" in h.reply_buttons()
    assert not exams.is_open()

    # Yangi foydalanuvchi roʻyxatdan oʻta olmaydi
    u = h.user(602)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    assert "Roʻyxatdan oʻtish yakunlandi" in h.last()[1] and "@RegImtihon_uz" in h.last()[1]
    await u.text("📚 Imtihonlarim")
    assert "Roʻyxatdan oʻtish yakunlandi" in h.last()[1]

    # Arizasi borlar uni koʻradi, lekin oʻzgartira olmaydi
    old = h.user(601)
    await old.text("📚 Imtihonlarim")
    _, text, buttons, _ = h.last()
    assert "Imtihonlarim" in text and buttons == []
    await old.press("exam:cancel")
    assert "Roʻyxatdan oʻtish yakunlandi" in h.last()[1]
    assert registrations.get(601) is not None

    await a.text("🟢 Roʻyxatni ochish")
    await a.press("adm:open")
    assert "Roʻyxat ochildi" in h.last()[1] and exams.is_open()


async def test_registration_closed_mid_form_is_rejected_on_confirm(h):
    u = h.user(603)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press("br:46")
    await u.text("Rakhmonov Avaz")
    await u.contact("998901112233")
    await u.press("sub:physics")
    await u.press("lvl:A")
    exams.set_open(False)
    await u.press("nav:confirm")
    assert "Roʻyxatdan oʻtish yakunlandi" in h.last_of("EditMessageText").text
    assert registrations.get(603) is None


async def test_new_exam_archives_notifies_and_asks_password_again(h, monkeypatch):
    monkeypatch.setattr(service, "RATE", 10_000)
    monkeypatch.setattr(registration, "REG_PASSWORD", "112233")
    users.touch(604, None)
    users.set_verified(604)
    await register_user(h, 605)
    old_exam = exams.current()
    assert registrations.get(605) is not None

    a = h.user(ADMIN)
    await a.text("🔄 Yangi imtihon")
    assert "Yangi imtihon boshlaysizmi?" in h.last()[1]
    await a.press("adm:new:2")
    assert "Oxirgi tasdiq" in h.last()[1]
    await a.press("adm:new:yes")
    assert "Imtihon nomini kiriting" in h.last()[1]
    assert exams.current()["id"] == old_exam["id"], "nom kiritilmaguncha imtihon boshlanmaydi"
    await a.text("<b>")
    assert "Nom notoʻgʻri" in h.last()[1]
    h.calls.clear()
    await a.text("  6-dekabr ")

    new_exam = exams.current()
    assert new_exam["id"] == old_exam["id"] + 1 and new_exam["is_open"] == 1
    assert new_exam["title"] == "6-dekabr"
    assert any("Yangi imtihon boshlandi" in (getattr(m, "text", "") or "") for m in h.calls)
    assert any("6-dekabr" in (getattr(m, "text", "") or "") for m in h.calls)

    # Hammaga «Roʻyxatdan oʻtish ochildi» xabari va tugma
    await wait_until(lambda: any("Xabar yuborildi" in (getattr(m, "text", "") or "") for m in h.calls))
    notices = [m for m in h.calls if "Yangi sinov imtihoniga roʻyxatdan oʻtish boshlandi" in (getattr(m, "text", "") or "")]
    assert {m.chat_id for m in notices} >= {604, 605}
    assert notices[0].reply_markup.inline_keyboard[0][0].callback_data == "go:register"

    # Eski ariza arxivda, yangi imtihonda yoʻq
    assert registrations.get(605) is None
    assert registrations.get(605, old_exam["id"]) is not None

    # Parol yangi imtihonda yana soʻraladi
    assert not users.is_verified(604)
    u = h.user(604)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    assert "Parolni kiriting" in h.last()[1]


async def test_new_exam_cancel_at_title_keeps_current_exam(h):
    before = exams.current()["id"]
    a = h.user(ADMIN)
    await a.text("🔄 Yangi imtihon")
    await a.press("adm:new:2")
    await a.press("adm:new:yes")
    await a.text("✖️ Bekor qilish")
    assert "Amal bekor qilindi" in h.last()[1]
    assert exams.current()["id"] == before


async def test_rename_current_exam(h):
    a = h.user(ADMIN)
    await a.text("⚙️ Boshqaruv paneli")
    assert "✏️ Imtihon nomi" in h.reply_buttons()
    exam_id = exams.current()["id"]
    await a.text("✏️ Imtihon nomi")
    assert "Yangi nomni kiriting" in h.last()[1]
    await a.text("6-dekabr")
    assert "Imtihon nomi oʻzgartirildi" in h.last()[1] and "6-dekabr" in h.last()[1]
    assert exams.current()["id"] == exam_id
    assert exams.current()["title"].startswith("6-dekabr")

    # Oʻsha nomni qayta qoʻyish «2-sinov» qoʻshmaydi
    title = exams.current()["title"]
    await a.text("✏️ Imtihon nomi")
    await a.text(title)
    assert exams.current()["title"] == title


async def test_archive_lists_exams_and_sends_reports(h):
    a = h.user(ADMIN)
    await a.text("🗂 Arxiv")
    _, text, buttons, method = h.last()
    assert "Arxiv" in text and buttons[-1] == "✖️ Yopish"
    first = method.reply_markup.inline_keyboard[0][0]
    h.calls.clear()
    await a.press(first.callback_data)
    docs = [m for m in h.calls if type(m).__name__ == "SendDocument"]
    assert len(docs) == 2
    assert docs[0].document.filename.startswith("oquvchilar_imtihon")
    assert "№" in docs[0].caption


def test_migration_moves_old_registrations_to_first_exam(tmp_path):
    conn = sqlite3.connect(tmp_path / "old.db", isolation_level=None)
    conn.executescript("""
        CREATE TABLE registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, telegram_id INTEGER NOT NULL UNIQUE, username TEXT,
            full_name TEXT NOT NULL, phone TEXT NOT NULL, region TEXT NOT NULL, district TEXT, branch TEXT NOT NULL,
            subject TEXT NOT NULL, exam_lang TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        INSERT INTO registrations VALUES (7, 1, NULL, 'Aziz', '+998901112233', 'sirdaryo', NULL,
            'Registan Guliston', 'math', 'uz', '2026-10-27 10:00:00', '2026-10-27 10:00:00');
    """)
    connection.init_schema(conn)
    rows = conn.execute("SELECT id, exam_id, full_name FROM registrations").fetchall()
    assert rows == [(7, 1, "Aziz")], "ariza raqami saqlanadi va 1-imtihonga oʻtadi"
    assert conn.execute("SELECT COUNT(*) FROM exams WHERE archived_at IS NULL").fetchone()[0] == 1
    connection.init_schema(conn)  # takroriy ishga tushirish xavfsiz
    assert conn.execute("SELECT COUNT(*) FROM registrations").fetchone()[0] == 1
