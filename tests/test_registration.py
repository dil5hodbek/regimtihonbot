"""Roʻyxatdan oʻtish jarayoni (parolsiz)."""
from bot.database import registrations

REGISTER = "📝 Roʻyxatdan oʻtish"


async def test_full_registration_tashkent_district_two_lang_subject(h):
    u = h.user(101)
    await u.text("/start")
    assert h.last()[2] == ["🇺🇿 Oʻzbekcha", "🇷🇺 Русский"]

    await u.press("lang:uz")
    _, text, buttons, _ = h.last()
    assert "Xizmat imkoniyatlari" in text and "sinov imtihoniga" in text
    assert REGISTER in buttons and "ℹ️ Yoʻriqnoma" in buttons
    assert "⚙️ Boshqaruv paneli" not in buttons, "oddiy foydalanuvchida panel tugmasi yoʻq"

    await u.text(REGISTER)
    assert "Hududni tanlang" in h.last()[1]

    await u.press("reg:tsh_city")
    assert "Toshkent shahri" in h.last()[1]
    await u.press("dst:yunusobod")
    assert "Registan Mega" in h.last()[2]

    await u.press("br:10")
    _, text, buttons, _ = h.last()
    assert "Iltimos, familiya va ismingizni kiriting." in text
    assert "Yoki pastdagi <b>«Aliyev Vali»</b> tugmasini bosing." in text
    assert "Aliyev Vali" in buttons, "Telegram ismi tugma sifatida taklif qilinadi"

    await u.message(sticker={"file_id": "s", "file_unique_id": "s", "type": "regular", "width": 1, "height": 1,
                             "is_animated": False, "is_video": False})
    assert "matn koʻrinishida" in h.last()[1]
    await u.text("aliyev   vali")  # kichik harf va ortiqcha boʻshliq — meʼyorlanadi
    assert "Iltimos, telefon raqamingizni yuboring." in h.last()[1]

    await u.text("123")
    assert "notoʻgʻri" in h.last()[1]
    await u.text("90 123 45 67")
    assert "Imtihon fanini tanlang" in h.last()[1]

    await u.press("sub:math")
    assert h.last()[2] == ["🇺🇿 Oʻzbek tili", "🇷🇺 Rus tili", "⬅️ Orqaga"]
    await u.press("el:ru")
    _, text, buttons, _ = h.last()
    assert "Savollar qiyinlik darajasini tanlang" in text
    assert "haqiqiy Milliy sertifikat darajasi, 5–11-sinflar" in text and "5–8-sinflar" in text and "5–6-sinflar" in text
    assert buttons == ["🔴 A daraja · 5–11-sinf", "🟡 B daraja · 5–8-sinf", "🟢 C daraja · 5–6-sinf", "⬅️ Orqaga"]
    await u.press("lvl:B")
    assert "Maʼlumotlarni tekshiring" in h.last()[1]
    assert "Qiyinlik darajasi: <b>B daraja (5–8-sinflar)</b>" in h.last()[1]

    await u.press("nav:confirm")
    text = h.last_of("EditMessageText").text
    assert "Arizangiz qabul qilindi" in text and "B daraja (5–8-sinflar)" in text
    assert "Asosiy menyu" in h.last()[1] and REGISTER in h.reply_buttons(), "yakunda asosiy menyu qaytadi"

    row = registrations.get(101)
    assert f"№ {row['id']:06d}" in text
    assert (row["full_name"], row["phone"], row["branch"], row["district"], row["subject"], row["exam_lang"]) == (
        "Aliyev Vali", "+998901234567", "Registan Mega", "yunusobod", "math", "ru")
    assert row["level"] == "B"


async def test_single_lang_subject_skips_lang_and_update_keeps_number(h):
    u = h.user(101)
    first_id = registrations.get(101)["id"]
    await u.text(REGISTER)
    text = h.last()[1]
    assert "Imtihonlarim" in text and "Qabul qilingan" in text and "📍 Yunusobod tumani" in text

    await u.press("nav:restart")
    await u.press("reg:samarqand")
    await u.press("br:28")
    await u.text("Aliyev Vali")
    await u.contact("998911112233")
    await u.press("sub:physics")
    assert "Savollar qiyinlik darajasini tanlang" in h.last()[1], "til soʻralmaydi, darajaga oʻtiladi"
    assert h.last()[2][:3] == ["🔴 A daraja · 6–11-sinf", "🟡 B daraja · 6–9-sinf", "🟢 C daraja · 6–8-sinf"], "Fizika 6-sinfdan"
    await u.press("lvl:C")
    assert "Maʼlumotlarni tekshiring" in h.last()[1]
    await u.press("nav:confirm")

    row = registrations.get(101)
    assert row["id"] == first_id
    assert (row["exam_lang"], row["branch"], row["phone"]) == ("uz", "Registan Samarqand", "+998911112233")
    assert row["level"] == "C"
    assert "C daraja (6–8-sinflar)" in h.last_of("EditMessageText").text


async def test_foreign_contact_rejected_and_cancel_returns_to_menu(h):
    u = h.user(102, "Ivan", "Ivanov")
    await u.text("/start")
    await u.press("lang:ru")
    await u.text("📝 Регистрация")
    await u.press("reg:buxoro")
    await u.press("br:50")
    await u.text("Иванов Иван")
    await u.contact("998911112233", user_id=999)
    assert "только свой номер" in h.last()[1]

    await u.text("✖️ Отмена")
    assert "Действие отменено" in h.last()[1]
    assert registrations.get(102) is None


async def test_cancel_command(h):
    u = h.user(105)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press("br:46")
    await u.text("/cancel")
    assert "Amal bekor qilindi" in h.last()[1]
    await u.text("Aliyev Vali")
    assert "menyudagi tugmalardan" in h.last()[1], "bekor qilingach ism kutilmaydi"


async def test_menu_button_during_name_step_is_not_taken_as_name(h):
    u = h.user(104)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text(REGISTER)
    await u.press("reg:jizzax")
    await u.press("br:46")
    await u.text("📚 Imtihonlarim")
    assert "Siz hali roʻyxatdan oʻtmagansiz" in h.last()[1]


async def test_branches_directory_shows_address_without_phone(h):
    u = h.user(103)
    await u.text("/start")
    await u.press("lang:uz")
    await u.text("🏢 Filiallar")
    await u.press("freg:samarqand")
    await u.press("fbr:28")
    _, text, buttons, _ = h.last()
    assert "Registan Samarqand" in text
    assert "Samarqand shahri" in text and "☎" not in text and "+998" not in text
    assert buttons == ["⬅️ Orqaga"]


async def test_help_and_unknown_text(h):
    u = h.user(103)
    await u.text("ℹ️ Yoʻriqnoma")
    assert "Xizmatdan foydalanish tartibi" in h.last()[1]
    await u.text("/help")
    assert "Xizmatdan foydalanish tartibi" in h.last()[1]
    await u.text("salom")
    assert "menyudagi tugmalardan" in h.last()[1]


def test_level_ranges_follow_subject_start_grade():
    from bot.catalog import LEVELS, subject
    def ranges(key):
        return [lv.grades(subject(key)) for lv in LEVELS]
    assert ranges("math") == ["5–11", "5–8", "5–6"]
    assert ranges("physics") == ["6–11", "6–9", "6–8"]
    assert ranges("chemistry") == ["7–11", "7–9", "7–8"]
    assert ranges("law") == ["8–11", "8–9", "8"]
