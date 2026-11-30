"""Navigatsiya: «⬅️ Orqaga», «✖️ Bekor qilish», «✖️ Yopish» va yopiladigan asosiy menyu."""
from bot.database import registrations

REGISTER = "📝 Roʻyxatdan oʻtish"


async def start(h, uid):
    u = h.user(uid)
    await u.text("/start")
    await u.press("lang:uz")
    return u


async def test_main_menu_collapses_and_has_placeholder(h):
    await start(h, 401)
    markup = h.last()[3].reply_markup
    assert markup.one_time_keyboard is True
    assert markup.input_field_placeholder == "Boʻlimni tanlang"


async def test_every_list_has_an_exit(h):
    u = await start(h, 402)
    await u.text(REGISTER)
    assert h.reply_buttons() == ["✖️ Bekor qilish"], "asosiy menyu yopiladi, pastda faqat Bekor qilish"
    assert any(type(m).__name__ == "DeleteMessage" for m in h.calls), "klaviatura yordamchi xabari chatda qolmaydi"
    assert not any("Bosqichlarni" in (getattr(m, "text", "") or "") for m in h.calls), "ortiqcha sarlavha yoʻq"
    assert "✖️ Bekor qilish" not in h.last()[2], "hududlar roʻyxatida inline bekor qilish yoʻq"
    await u.press("reg:tsh_city")
    assert h.last()[2][-1] == "⬅️ Orqaga"
    await u.press("dst:chilonzor")
    assert h.last()[2][-1] == "⬅️ Orqaga"

    await u.text("🏢 Filiallar")
    assert h.last()[2][-1] == "✖️ Yopish"


async def test_inline_cancel_closes_list_and_returns_menu(h):
    u = await start(h, 403)
    await u.text(REGISTER)
    h.calls.clear()
    await u.press("nav:cancel")
    assert any(type(m).__name__ == "DeleteMessage" for m in h.calls)
    _, text, buttons, _ = h.last()
    assert "Amal bekor qilindi" in text and REGISTER in buttons


async def test_close_deletes_message(h):
    u = await start(h, 404)
    await u.text("🏢 Filiallar")
    h.calls.clear()
    await u.press("nav:close")
    assert [type(m).__name__ for m in h.calls if type(m).__name__ != "AnswerCallbackQuery"] == ["DeleteMessage"]


async def test_back_from_phone_to_name_and_from_name_to_branch(h):
    u = await start(h, 405)
    await u.text(REGISTER)
    await u.press("reg:tsh_city")
    await u.press("dst:yunusobod")
    await u.press("br:10")
    _, _, buttons, _ = h.last()
    assert buttons == ["Aliyev Vali", "⬅️ Orqaga"]

    await u.text("Aliyev Vali")
    _, _, buttons, _ = h.last()
    assert buttons == ["📞 Raqamni yuborish", "⬅️ Orqaga"]

    await u.text("⬅️ Orqaga")  # telefon → ism
    assert "familiya va ismingizni kiriting" in h.last()[1]

    await u.text("⬅️ Orqaga")  # ism → filial
    _, text, buttons, _ = h.last()
    assert "Filialni tanlang" in text and "Yunusobod tumani" in text
    assert "Registan Mega" in buttons and buttons[-1] == "⬅️ Orqaga"

    await u.press("br:11")  # boshqa filialni tanlab davom etish
    await u.text("Aliyev Vali")
    await u.text("90 123 45 67")
    await u.press("sub:math")
    await u.press("el:uz")
    await u.press("lvl:B")
    _, text, buttons, _ = h.last()
    assert buttons == ["✅ Tasdiqlash", "⬅️ Orqaga", "✏️ Qayta toʻldirish"]

    await u.press("nav:subjects")  # tasdiqlashdan fanga qaytish
    assert "Imtihon fanini tanlang" in h.last()[1]
    await u.press("sub:physics")
    await u.press("lvl:C")
    await u.press("nav:confirm")
    row = registrations.get(405)
    assert (row["branch"], row["subject"]) == ("Registan Sampi", "physics")


async def test_back_without_active_step_opens_main_menu(h):
    u = await start(h, 406)
    await u.text("⬅️ Orqaga")
    _, text, buttons, _ = h.last()
    assert "Asosiy menyu" in text and REGISTER in buttons


async def test_my_exams_card_and_cancel_with_confirmation(h):
    u = h.user(405)  # oldingi testda Registan Sampi, Fizika
    await u.text("📚 Imtihonlarim")
    _, text, buttons, _ = h.last()
    assert text.startswith("📚 <b>Imtihonlarim</b>")
    assert "<b>Imtihon topshirish joyi:</b>\n🏢 Registan Sampi\n📍 Yunusobod tumani" in text
    assert "Fan: <b>Fizika</b>" in text and "Holati: <b>Qabul qilingan</b>" in text
    assert buttons == ["✏️ Maʼlumotlarni oʻzgartirish", "✖️ Imtihonni bekor qilish"]

    await u.press("exam:cancel")
    _, text, buttons, _ = h.last()
    assert "Imtihonni bekor qilasizmi?" in text and "<b>Fizika</b> — Registan Sampi" in text
    assert buttons == ["✅ Ha, bekor qilish", "⬅️ Orqaga"]

    await u.press("exam:show")  # voz kechish — karta qaytadi
    assert "Imtihon topshirish joyi" in h.last()[1]
    assert registrations.get(405) is not None

    await u.press("exam:cancel")
    await u.press("exam:cancel:yes")
    assert "Imtihon bekor qilindi" in h.last()[1]
    assert registrations.get(405) is None

    await u.text("📚 Imtihonlarim")
    assert "Siz hali roʻyxatdan oʻtmagansiz" in h.last()[1]


async def test_name_button_cleans_emoji_and_digits_from_profile(h):
    u = h.user(407, first_name="Vali 🇺🇿", last_name="aliyev2")
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press("br:46")
    _, text, buttons, _ = h.last()
    assert buttons == ["Aliyev Vali", "⬅️ Orqaga"]
    assert "Yoki pastdagi <b>«Aliyev Vali»</b> tugmasini bosing." in text

    await u.text("Aliyev Vali")  # tugmani bosish — shu matn yuboriladi
    assert "Iltimos, telefon raqamingizni yuboring." in h.last()[1]


async def test_no_exams_offers_register_button(h):
    u = await start(h, 408)
    await u.text("📚 Imtihonlarim")
    _, text, buttons, _ = h.last()
    assert text.startswith("ℹ️ <b>Siz hali roʻyxatdan oʻtmagansiz</b>")
    assert buttons == ["📝 Roʻyxatdan oʻtish"]
    await u.press("go:register")
    assert "Hududni tanlang" in h.last()[1]
