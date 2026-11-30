"""Roʻyxatdan oʻtish paroli va maʼlumotlarni oʻchirish (/delete)."""
import pytest

from bot.database import registrations, users
from bot.handlers.user import registration

REGISTER = "📝 Roʻyxatdan oʻtish"


@pytest.fixture(autouse=True)
def password(monkeypatch):
    monkeypatch.setattr(registration, "REG_PASSWORD", "112233")


def deleted_ids(h) -> list[int]:
    return [m.message_id for m in h.calls if type(m).__name__ == "DeleteMessage"]


async def test_password_required_wrong_rejected_then_not_asked_again(h):
    u = h.user(201)
    await u.text("/start")
    await u.press("lang:uz")

    await u.text(REGISTER)
    assert "Parolni kiriting" in h.last()[1]
    await u.text("0000")
    assert "Parol notoʻgʻri" in h.last()[1]
    await u.text(" 112233 ")
    assert "Hududni tanlang" in h.last()[1]

    await u.text("✖️ Bekor qilish")
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    assert "Hududni tanlang" in h.last()[1]


async def test_password_messages_are_removed_from_chat(h):
    u = h.user(202)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    h.calls.clear()

    await u.text("0000")    # notoʻgʻri parol
    await u.text("112233")  # toʻgʻri parol
    deleted = deleted_ids(h)
    user_messages = [m for m in deleted if m != 77]
    bot_messages = [m for m in deleted if m == 77]  # soxta sessiyada bot xabarlari id = 77
    assert len(user_messages) == 2, "ikkala parol xabari ham oʻchiriladi"
    assert len(bot_messages) == 2, "parol soʻrovi va ogohlantirish ham oʻchiriladi"


async def test_admin_is_not_asked_for_password(h):
    a = h.user(42)
    await a.text("/start")
    await a.press("lang:uz")
    await a.text(REGISTER)
    assert "Hududni tanlang" in h.last()[1]


async def test_delete_removes_everything_and_password_is_asked_again(h):
    u = h.user(203)
    await u.text("/start")
    await u.press("lang:ru")
    await u.text("📝 Регистрация")
    await u.text("112233")
    await u.press("reg:jizzax")
    await u.press("br:46")
    await u.text("Иванов Иван")
    await u.contact("998901112233")
    await u.press("sub:physics")
    await u.press("lvl:A")
    await u.press("nav:confirm")
    assert registrations.get(203) is not None and users.is_verified(203)

    await u.text("/delete")
    assert "Удалить ваши данные?" in h.last()[1]
    await u.press("del:no")
    assert registrations.get(203) is not None, "bekor qilinsa hech narsa oʻchmaydi"

    await u.text("/delete")
    await u.press("del:yes")
    assert "Ваши данные удалены" in h.last()[1]
    assert registrations.get(203) is None
    assert not users.is_verified(203)
    assert users.get_lang(203) == "uz", "til ham oʻchirilgan (standart qiymat)"

    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    assert "Parolni kiriting" in h.last()[1]


async def test_restart_shows_welcome_menu(h):
    u = h.user(204)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.text("/restart")
    _, text, buttons, _ = h.last()
    assert "REGISTAN OʻQUV MARKAZI" in text and "Imtihonga roʻyxatdan oʻtish" in text
    assert REGISTER in buttons
    await u.text("112233")
    assert "menyudagi tugmalardan" in h.last()[1], "restartdan keyin parol kutilmaydi"
