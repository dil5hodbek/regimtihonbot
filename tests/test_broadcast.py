"""Reklama yuborish."""
import asyncio

import pytest

from bot.database import users
from bot.services import broadcast as service

ADMIN = 42


@pytest.fixture
def audience(h, clean_db, monkeypatch):
    monkeypatch.setattr(service, "RATE", 10_000)
    for uid in (42, 100, 101, 102):
        users.touch(uid, None)
    h.session.blocked = {101}
    yield
    h.session.blocked = set()


async def wait_until(cond, timeout=3.0):
    for _ in range(int(timeout / 0.02)):
        if cond():
            return
        await asyncio.sleep(0.02)


async def test_cancel(h, audience):
    a = h.user(ADMIN)
    await a.text("/reklama")
    assert "Reklama yuborish" in h.last()[1]
    await a.text("✖️ Bekor qilish")
    assert "bekor qilindi" in h.last()[1]


async def test_photo_with_buttons_reaches_active_users_and_blocked_are_marked(h, audience):
    a = h.user(ADMIN)
    await a.text("📢 Reklama yuborish")
    await a.message(
        photo=[{"file_id": "p", "file_unique_id": "u", "width": 1, "height": 1}],
        caption="Yangi kurslar!",
        reply_markup={"inline_keyboard": [[{"text": "Batafsil", "url": "https://t.me/registan"}]]},
    )
    assert "Qabul qiluvchilar: <b>4</b> nafar" in h.last()[1]

    h.calls.clear()
    await a.press("bc:send")
    await wait_until(lambda: "Reklama yuborildi" in h.last()[1])

    copies = [m for m in h.calls if type(m).__name__ == "CopyMessage"]
    assert sorted(m.chat_id for m in copies) == [42, 100, 101, 102]
    assert all(m.reply_markup for m in copies), "tugmalar saqlanadi"
    text = h.last()[1]
    assert "Yetkazildi: <b>3</b>" in text
    assert "Botni bloklagan: <b>1</b>" in text
    assert users.active_ids() == [42, 100, 102]


async def test_stale_confirm_does_not_resend(h, audience):
    await h.user(ADMIN).press("bc:send")
    assert "eskirgan" in h.last()[1]
