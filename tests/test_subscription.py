"""Majburiy obuna: kanalga aʼzo boʻlmaganlardan obuna soʻraladi, aʼzolardan soʻralmaydi."""
from aiogram.exceptions import TelegramBadRequest

from bot.services import subscription

REGISTER = "📝 Roʻyxatdan oʻtish"


async def test_member_is_not_asked(h):
    u = h.user(301)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    assert "Hududni tanlang" in h.last()[1]


async def test_non_member_must_subscribe_then_check(h):
    h.session.not_subscribed.add(302)
    try:
        u = h.user(302)
        await u.text("/start")
        await u.press("lang:uz")
        await u.text(REGISTER)
        _, text, buttons, method = h.last()
        assert "Kanalimizga aʼzo boʻling" in text and "@RegImtihon_uz" in text
        assert buttons == ["📢 Kanalga aʼzo boʻlish", "✅ Aʼzolikni tekshirish"]
        assert method.reply_markup.inline_keyboard[0][0].url == "https://t.me/RegImtihon_uz"

        await u.press("chk:sub")  # hali aʼzo emas
        alert = next(m for m in reversed(h.calls) if type(m).__name__ == "AnswerCallbackQuery" and m.text)
        assert alert.show_alert and "hali kanalga aʼzo boʻlmadingiz" in alert.text

        h.session.not_subscribed.discard(302)
        await u.press("chk:sub")
        assert "Hududni tanlang" in h.last()[1]
        assert any(getattr(m, "text", "") == "✅ <b>Aʼzolik tasdiqlandi</b>" for m in h.calls)
    finally:
        h.session.not_subscribed.discard(302)


async def test_success_message_mentions_channel(h):
    u = h.user(303)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press("br:46")
    await u.text("Rakhmonov Avaz")
    await u.contact("998901112233")
    await u.press("sub:physics")
    await u.press("lvl:A")
    await u.press("nav:confirm")
    success = h.last_of("EditMessageText")
    assert "Arizangiz qabul qilindi" in success.text
    assert "natijalari <b>@RegImtihon_uz</b> kanalida eʼlon qilinadi" in success.text
    assert [b.text for row in success.reply_markup.inline_keyboard for b in row] == ["📢 Kanalga oʻtish"]


async def test_check_fails_open_when_bot_is_not_channel_admin(h, monkeypatch):
    async def denied(*args, **kwargs):
        raise TelegramBadRequest(method=None, message="Bad Request: member list is inaccessible")

    monkeypatch.setattr(h.bot, "get_chat_member", denied)
    assert await subscription.is_subscribed(h.bot, 999) is True
