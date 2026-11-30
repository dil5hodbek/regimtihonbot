"""Foydalanuvchi matnlari (oʻzbek / rus).

Uslub: davlat xizmatlari va banklardagi kabi rasmiy, qisqa va aniq. Har bir xabar — qalin sarlavha,
ostida bitta izoh yoki koʻrsatma. Oʻzbekcha matnlar rasmiy imloda: oʻ/gʻ — «ʻ», tutuq belgisi — «ʼ».
"""
from ..utils.format import escape

LABELS = {
    "uz": {"app": "Ariza raqami", "date": "Sana", "status": "Holati", "name": "F.I.Sh.", "phone": "Telefon",
           "subject": "Fan", "lang": "Imtihon tili", "level": "Qiyinlik darajasi", "place": "Imtihon topshirish joyi"},
    "ru": {"app": "Номер заявки", "date": "Дата", "status": "Статус", "name": "Ф.И.О.", "phone": "Телефон",
           "subject": "Предмет", "lang": "Язык экзамена", "level": "Уровень сложности", "place": "Место сдачи экзамена"},
}

STATUS_ACCEPTED = {"uz": "Qabul qilingan", "ru": "Принята"}


def card(lang: str, d: dict, num: str | None = None, date: str | None = None) -> str:
    """Ariza maʼlumotlari bloki: ariza raqami va sanasi, shaxsiy maʼlumotlar, imtihon va topshirish joyi.

    d: name, phone, subject, exam_lang, level, branch, address (tayyor matnlar).
    """
    L = LABELS[lang]
    blocks = []
    if num or date:
        blocks.append("\n".join(x for x in (
            num and f"{L['app']}: <b>№ {num}</b>",
            date and f"{L['date']}: <b>{date}</b>",
        ) if x))
    blocks.append(f"{L['name']}: <b>{d['name']}</b>\n{L['phone']}: <b>{d['phone']}</b>")
    exam = f"{L['subject']}: <b>{d['subject']}</b>\n{L['lang']}: <b>{d['exam_lang']}</b>"
    if d.get("level"):
        exam += f"\n{L['level']}: <b>{d['level']}</b>"
    blocks.append(exam)
    place = f"<b>{L['place']}:</b>\n🏢 {d['branch']}"
    if d.get("address"):
        place += f"\n📍 {d['address']}"
    blocks.append(place)
    return "\n\n".join(blocks)


def branch_info(b: dict) -> str:
    """Filial maʼlumotlari bloki. b: name, address."""
    return f"<b>{b['name']}</b>\n📍 {b['address']}"


# ─── Boshlash ──────────────────────────────────────────────────

CHOOSE_LANG = (
    "🎓 <b>REGISTAN OʻQUV MARKAZI</b>\n"
    "<i>Milliy sertifikat sinov imtihoniga roʻyxatdan oʻtish</i>\n\n"
    "Xizmat tilini tanlang.\n"
    "Выберите язык обслуживания."
)

WELCOME = {
    "uz": (
        "🎓 <b>REGISTAN OʻQUV MARKAZI</b>\n"
        "<i>Milliy sertifikat sinov imtihoniga roʻyxatdan oʻtish</i> 📝\n\n"
        "<b>Xizmat imkoniyatlari:</b>\n"
        "• Imtihonga roʻyxatdan oʻtish\n"
        "• Maʼlumotlarni koʻrish va tahrirlash\n"
        "• Filiallar manzillari\n\n"
        "Boshlash uchun <b>«📝 Roʻyxatdan oʻtish»</b> tugmasini bosing 👇"
    ),
    "ru": (
        "🎓 <b>УЧЕБНЫЙ ЦЕНТР REGISTAN</b>\n"
        "<i>Регистрация на пробный экзамен Национального сертификата</i> 📝\n\n"
        "<b>Возможности сервиса:</b>\n"
        "• Регистрация на экзамен\n"
        "• Просмотр и изменение данных\n"
        "• Адреса филиалов\n\n"
        "Чтобы начать, нажмите <b>«📝 Регистрация»</b> 👇"
    ),
}

HELP = {
    "uz": (
        "ℹ️ <b>Xizmatdan foydalanish tartibi</b>\n\n"
        "1. <b>«📝 Roʻyxatdan oʻtish»</b> tugmasini bosing.\n"
        "2. Kanalimizga aʼzo boʻling va filial bergan parolni kiriting.\n"
        "3. Hudud va filialni tanlang.\n"
        "4. Familiya, ism va telefon raqamingizni yuboring.\n"
        "5. Imtihon fani va tilini tanlab, maʼlumotlarni tasdiqlang.\n\n"
        "Filiallar manzilini <b>«🏢 Filiallar»</b> boʻlimidan bilib olishingiz mumkin.\n\n"
        "<b>Buyruqlar:</b>\n"
        "/start — botni boshlash\n"
        "/restart — qaytadan boshlash\n"
        "/cancel — amalni bekor qilish\n"
        "/delete — maʼlumotlarimni oʻchirish\n"
        "/help — yoʻriqnoma"
    ),
    "ru": (
        "ℹ️ <b>Порядок пользования сервисом</b>\n\n"
        "1. Нажмите <b>«📝 Регистрация»</b>.\n"
        "2. Подпишитесь на наш канал и введите пароль, выданный филиалом.\n"
        "3. Выберите регион и филиал.\n"
        "4. Отправьте фамилию, имя и номер телефона.\n"
        "5. Выберите предмет и язык экзамена и подтвердите данные.\n\n"
        "Адреса филиалов доступны в разделе <b>«🏢 Филиалы»</b>.\n\n"
        "<b>Команды:</b>\n"
        "/start — запустить бота\n"
        "/restart — начать заново\n"
        "/cancel — отменить действие\n"
        "/delete — удалить мои данные\n"
        "/help — инструкция"
    ),
}

DELETE_CONFIRM = {
    "uz": (
        "⚠️ <b>Maʼlumotlaringizni oʻchirmoqchimisiz?</b>\n\n"
        "Arizangiz, tanlangan til va parol tasdigʻi butunlay oʻchiriladi. "
        "Botdan qayta foydalanish uchun parol bilan qaytadan roʻyxatdan oʻtishingiz kerak boʻladi."
    ),
    "ru": (
        "⚠️ <b>Удалить ваши данные?</b>\n\n"
        "Заявка, выбранный язык и подтверждение пароля будут удалены безвозвратно. "
        "Чтобы снова пользоваться ботом, потребуется заново пройти регистрацию с паролем."
    ),
}
DELETED = {
    "uz": "✅ <b>Maʼlumotlaringiz oʻchirildi</b>\nBotdan qayta foydalanish uchun /start buyrugʻini yuboring.",
    "ru": "✅ <b>Ваши данные удалены</b>\nЧтобы снова воспользоваться ботом, отправьте /start.",
}

MENU = {
    "register": {"uz": "📝 Roʻyxatdan oʻtish", "ru": "📝 Регистрация"},
    "my_app": {"uz": "📚 Imtihonlarim", "ru": "📚 Мои экзамены"},
    "branches": {"uz": "🏢 Filiallar", "ru": "🏢 Филиалы"},
    "help": {"uz": "ℹ️ Yoʻriqnoma", "ru": "ℹ️ Инструкция"},
    "lang": {"uz": "🌐 Til", "ru": "🌐 Язык"},
    "cancel": {"uz": "✖️ Bekor qilish", "ru": "✖️ Отмена"},
    "admin_enter": {"uz": "⚙️ Boshqaruv paneli", "ru": "⚙️ Панель управления"},
    "back": {"uz": "⬅️ Orqaga", "ru": "⬅️ Назад"},
}

# Kiritish maydonidagi yordamchi yozuv (placeholder)
PLACEHOLDER = {
    "menu": {"uz": "Boʻlimni tanlang", "ru": "Выберите раздел"},
    "name": {"uz": "Familiya Ism", "ru": "Фамилия Имя"},
    "phone": {"uz": "+998 90 123 45 67", "ru": "+998 90 123 45 67"},
    "password": {"uz": "Parol", "ru": "Пароль"},
}

MAIN_MENU = {"uz": "<b>Asosiy menyu</b>", "ru": "<b>Главное меню</b>"}
BTN = {
    "back": {"uz": "⬅️ Orqaga", "ru": "⬅️ Назад"},
    "confirm": {"uz": "✅ Tasdiqlash", "ru": "✅ Подтвердить"},
    "restart": {"uz": "✏️ Qayta toʻldirish", "ru": "✏️ Заполнить заново"},
    "update": {"uz": "✏️ Maʼlumotlarni oʻzgartirish", "ru": "✏️ Изменить данные"},
    "exam_cancel": {"uz": "✖️ Imtihonni bekor qilish", "ru": "✖️ Отменить регистрацию"},
    "exam_cancel_yes": {"uz": "✅ Ha, bekor qilish", "ru": "✅ Да, отменить"},
    "send_phone": {"uz": "📞 Raqamni yuborish", "ru": "📞 Отправить номер"},
    "close": {"uz": "✖️ Yopish", "ru": "✖️ Закрыть"},
    "cancel": {"uz": "✖️ Bekor qilish", "ru": "✖️ Отмена"},
    "channel_join": {"uz": "📢 Kanalga aʼzo boʻlish", "ru": "📢 Подписаться на канал"},
    "channel_open": {"uz": "📢 Kanalga oʻtish", "ru": "📢 Перейти в канал"},
    "channel_check": {"uz": "✅ Aʼzolikni tekshirish", "ru": "✅ Проверить подписку"},
    "delete_yes": {"uz": "🗑 Ha, oʻchirish", "ru": "🗑 Да, удалить"},
    "delete_no": {"uz": "✖️ Bekor qilish", "ru": "✖️ Отмена"},
}

# ─── Parol ─────────────────────────────────────────────────────

ASK_PASSWORD = {
    "uz": "<b>Parolni kiriting</b>\nRoʻyxatdan oʻtish uchun filial tomonidan berilgan parolni yuboring.",
    "ru": "<b>Введите пароль</b>\nДля регистрации отправьте пароль, выданный филиалом.",
}
BAD_PASSWORD = {
    "uz": "⚠️ <b>Parol notoʻgʻri</b>\nIltimos, tekshirib, qaytadan kiriting.",
    "ru": "⚠️ <b>Неверный пароль</b>\nПожалуйста, проверьте и введите снова.",
}
PASSWORD_OK = {"uz": "✅ <b>Parol tasdiqlandi</b>", "ru": "✅ <b>Пароль подтверждён</b>"}

# ─── Majburiy obuna ────────────────────────────────────────────


def subscribe(lang: str, channel: str) -> str:
    if lang == "uz":
        return (
            "<b>Kanalimizga aʼzo boʻling</b>\n\n"
            f"Roʻyxatdan oʻtish uchun <b>{channel}</b> kanaliga aʼzo boʻlishingiz kerak. "
            "Sinov imtihoni natijalari va yangiliklar shu kanalda eʼlon qilinadi.\n\n"
            "Aʼzo boʻlgach, <b>«✅ Aʼzolikni tekshirish»</b> tugmasini bosing."
        )
    return (
        "<b>Подпишитесь на наш канал</b>\n\n"
        f"Для регистрации необходимо подписаться на канал <b>{channel}</b>. "
        "В нём публикуются результаты пробного экзамена и новости.\n\n"
        "После подписки нажмите <b>«✅ Проверить подписку»</b>."
    )


NOT_SUBSCRIBED = {
    "uz": "Siz hali kanalga aʼzo boʻlmadingiz. Avval aʼzo boʻling, soʻng qayta tekshiring.",
    "ru": "Вы ещё не подписались на канал. Подпишитесь и проверьте снова.",
}
SUBSCRIBED = {"uz": "✅ <b>Aʼzolik tasdiqlandi</b>", "ru": "✅ <b>Подписка подтверждена</b>"}


def channel_note(lang: str, channel: str) -> str:
    """Roʻyxatdan oʻtish yakunidagi eslatma."""
    if lang == "uz":
        return (f"Sinov imtihoni natijalari <b>{channel}</b> kanalida eʼlon qilinadi. "
                "Yangiliklardan xabardor boʻlish uchun kanalga aʼzo boʻling.")
    return (f"Результаты пробного экзамена публикуются в канале <b>{channel}</b>. "
            "Подпишитесь, чтобы быть в курсе новостей.")

# ─── Hudud va filial ───────────────────────────────────────────

CHOOSE_REGION = {
    "uz": "<b>Hududni tanlang</b>\nImtihon topshiriladigan hududni koʻrsating.",
    "ru": "<b>Выберите регион</b>\nУкажите регион, где будете сдавать экзамен.",
}
CHOOSE_DISTRICT = {
    "uz": "<b>Toshkent shahri</b>\nTumanni tanlang.",
    "ru": "<b>г. Ташкент</b>\nВыберите район.",
}


def choose_branch(lang: str, place: str) -> str:
    if lang == "uz":
        return f"<b>Filialni tanlang</b>\n{place}"
    return f"<b>Выберите филиал</b>\n{place}"


def branch_selected(lang: str, b: dict) -> str:
    title = "✅ <b>Filial tanlandi</b>" if lang == "uz" else "✅ <b>Филиал выбран</b>"
    return f"{title}\n\n{branch_info(b)}"


# ─── F.I.Sh. va telefon ────────────────────────────────────────

def ask_name(lang: str, suggestion: str | None = None) -> str:
    """F.I.Sh. soʻrovi; Telegram profilidagi ism toʻgʻri boʻlsa, uni tugma orqali yuborish taklif qilinadi."""
    if lang == "uz":
        text = ("<b>Iltimos, familiya va ismingizni kiriting.</b>\n\n"
                "Maʼlumotni pasportdagi kabi yozing. Masalan: <i>Rakhmonov Avaz</i>")
        hint = "\n\nYoki pastdagi <b>«{}»</b> tugmasini bosing."
    else:
        text = ("<b>Пожалуйста, введите фамилию и имя.</b>\n\n"
                "Укажите данные как в паспорте. Например: <i>Rakhmonov Avaz</i>")
        hint = "\n\nИли нажмите кнопку <b>«{}»</b> ниже."
    return text + (hint.format(escape(suggestion)) if suggestion else "")


BAD_NAME = {
    "uz": "⚠️ <b>Familiya va ismingizni matn koʻrinishida yuboring</b>\nMasalan: <i>Rakhmonov Avaz</i>",
    "ru": "⚠️ <b>Отправьте фамилию и имя текстом</b>\nНапример: <i>Rakhmonov Avaz</i>",
}

ASK_PHONE = {
    "uz": (
        "<b>Iltimos, telefon raqamingizni yuboring.</b>\n\n"
        "Buning uchun <b>«📞 Raqamni yuborish»</b> tugmasini bosing yoki raqamni toʻgʻridan-toʻgʻri kiriting.\n\n"
        "Misol uchun: <i>+998 90 123 45 67</i>"
    ),
    "ru": (
        "<b>Пожалуйста, отправьте номер телефона.</b>\n\n"
        "Для этого нажмите кнопку <b>«📞 Отправить номер»</b> или введите номер вручную.\n\n"
        "Например: <i>+998 90 123 45 67</i>"
    ),
}
BAD_PHONE = {
    "uz": "⚠️ <b>Telefon raqami notoʻgʻri</b>\nTugma orqali yuboring yoki <i>+998 90 123 45 67</i> shaklida kiriting.",
    "ru": "⚠️ <b>Неверный номер телефона</b>\nОтправьте кнопкой или введите в формате <i>+998 90 123 45 67</i>.",
}
FOREIGN_CONTACT = {
    "uz": "⚠️ <b>Faqat oʻzingizning raqamingizni yuboring</b>\nPastdagi <b>«📞 Raqamni yuborish»</b> tugmasidan foydalaning.",
    "ru": "⚠️ <b>Отправьте только свой номер</b>\nВоспользуйтесь кнопкой <b>«📞 Отправить номер»</b> ниже.",
}
PHONE_ACCEPTED = {"uz": "✅ <b>Telefon raqami qabul qilindi</b>", "ru": "✅ <b>Номер телефона принят</b>"}

# ─── Fan va til ────────────────────────────────────────────────

CHOOSE_SUBJECT = {
    "uz": "<b>Imtihon fanini tanlang</b>\nRoʻyxatdan faqat bitta fan tanlanadi.",
    "ru": "<b>Выберите предмет экзамена</b>\nМожно выбрать только один предмет.",
}


def choose_exam_lang(lang: str, subject_name: str) -> str:
    if lang == "uz":
        return f"<b>Imtihon tilini tanlang</b>\nFan: <b>{subject_name}</b>"
    return f"<b>Выберите язык экзамена</b>\nПредмет: <b>{subject_name}</b>"


def choose_level(lang: str, levels) -> str:
    """Savollar qiyinlik darajasi: har bir daraja — alohida test."""
    if lang == "uz":
        rows = [f"{lv.icon} <b>{lv.uz}</b> — {lv.note_uz}, {lv.grades}-sinflar materiallari" for lv in levels]
        return "<b>Savollar qiyinlik darajasini tanlang</b>\n\n" + "\n".join(rows)
    rows = [f"{lv.icon} <b>{lv.ru}</b> — {lv.note_ru}, материалы {lv.grades} классов" for lv in levels]
    return "<b>Выберите уровень сложности вопросов</b>\n\n" + "\n".join(rows)


# ─── Tasdiqlash va natija ──────────────────────────────────────

def confirm(lang: str, d: dict) -> str:
    if lang == "uz":
        return (f"<b>Maʼlumotlarni tekshiring</b>\n\n{card(lang, d)}\n\n"
                "Maʼlumotlar toʻgʻri boʻlsa, <b>«✅ Tasdiqlash»</b> tugmasini bosing.")
    return (f"<b>Проверьте данные</b>\n\n{card(lang, d)}\n\n"
            "Если данные верны, нажмите <b>«✅ Подтвердить»</b>.")


def success(lang: str, num: str, date: str, d: dict) -> str:
    if lang == "uz":
        return (f"✅ <b>Arizangiz qabul qilindi</b>\n\n{card(lang, d, num, date)}\n\n"
                "Sinov imtihoni sanasi va vaqti haqida filial xodimlari siz bilan bogʻlanadi.")
    return (f"✅ <b>Ваша заявка принята</b>\n\n{card(lang, d, num, date)}\n\n"
            "О дате и времени пробного экзамена с вами свяжутся сотрудники филиала.")


def my_app(lang: str, num: str, date: str, d: dict, exam_title: str = "") -> str:
    """«Imtihonlarim»: roʻyxatdan oʻtilgan imtihon kartasi va holati."""
    suffix = f" · {exam_title}" if exam_title else ""
    if lang == "uz":
        title = f"📚 <b>Imtihonlarim</b>\n<i>Milliy sertifikat sinov imtihoni{suffix}</i>"
    else:
        title = f"📚 <b>Мои экзамены</b>\n<i>Пробный экзамен Национального сертификата{suffix}</i>"
    status = f"{LABELS[lang]['status']}: <b>{STATUS_ACCEPTED[lang]}</b>"
    return f"{title}\n\n{card(lang, d, num, date)}\n\n{status}"


NO_APP = {
    "uz": ("ℹ️ <b>Siz hali roʻyxatdan oʻtmagansiz</b>\n\n"
           "Faol imtihonlaringiz yoʻq. Milliy sertifikat sinov imtihoniga yozilish uchun "
           "quyidagi <b>«📝 Roʻyxatdan oʻtish»</b> tugmasini bosing."),
    "ru": ("ℹ️ <b>Вы ещё не зарегистрированы</b>\n\n"
           "Активных экзаменов нет. Чтобы записаться на пробный экзамен Национального сертификата, "
           "нажмите кнопку <b>«📝 Регистрация»</b> ниже."),
}


def reg_closed(lang: str, channel: str) -> str:
    """Roʻyxat yopiq: yangi arizalar va oʻzgartirishlar qabul qilinmaydi."""
    where = (f"Keyingi imtihon haqida <b>{channel}</b> kanalida eʼlon qilinadi." if lang == "uz"
             else f"О следующем экзамене будет объявлено в канале <b>{channel}</b>.") if channel else ""
    if lang == "uz":
        return f"⚠️ <b>Roʻyxatdan oʻtish yakunlandi</b>\n{where}".rstrip()
    return f"⚠️ <b>Регистрация завершена</b>\n{where}".rstrip()


def new_exam_opened(lang: str, title: str, subjects: list[str], branches: int, channel: str = "") -> str:
    """Yangi imtihon eʼloni (barcha foydalanuvchilarga): nima, qaysi fanlar, qaysi tilda, qayerda, qanday yozilish."""
    if lang == "uz":
        results = f"\n<i>Natijalar {channel} kanalida eʼlon qilinadi.</i>\n" if channel else ""
        return (
            "📢 <b>Yangi sinov imtihoniga roʻyxatdan oʻtish boshlandi</b>\n\n"
            f"<b>Milliy sertifikat sinov imtihoni</b>\n<i>{title}</i>\n\n"
            "Bilimingizni haqiqiy imtihon formatida sinab koʻring va tayyorgarlik darajangizni oldindan aniqlang.\n\n"
            f"<b>Fanlar:</b> {', '.join(subjects)}\n"
            "<b>Imtihon tili:</b> oʻzbek yoki rus\n"
            f"<b>Imtihon joyi:</b> Registan oʻquv markazining {branches} ta filiali\n"
            f"{results}\n"
            "Roʻyxatdan oʻtish uchun quyidagi <b>«📝 Roʻyxatdan oʻtish»</b> tugmasini bosing 👇"
        )
    results = f"\n<i>Результаты будут опубликованы в канале {channel}.</i>\n" if channel else ""
    return (
        "📢 <b>Открыта регистрация на новый пробный экзамен</b>\n\n"
        f"<b>Пробный экзамен Национального сертификата</b>\n<i>{title}</i>\n\n"
        "Проверьте свои знания в формате настоящего экзамена и заранее оцените уровень подготовки.\n\n"
        f"<b>Предметы:</b> {', '.join(subjects)}\n"
        "<b>Язык экзамена:</b> узбекский или русский\n"
        f"<b>Место:</b> {branches} филиалов учебного центра Registan\n"
        f"{results}\n"
        "Чтобы записаться, нажмите кнопку <b>«📝 Регистрация»</b> ниже 👇"
    )


def exam_cancel_confirm(lang: str, subject_name: str, branch_name: str) -> str:
    if lang == "uz":
        return ("⚠️ <b>Imtihonni bekor qilasizmi?</b>\n\n"
                f"<b>{subject_name}</b> — {branch_name}\n\n"
                "<i>Arizangiz oʻchiriladi. Keyin istalgan vaqtda qaytadan roʻyxatdan oʻtishingiz mumkin.</i>")
    return ("⚠️ <b>Отменить регистрацию на экзамен?</b>\n\n"
            f"<b>{subject_name}</b> — {branch_name}\n\n"
            "<i>Заявка будет удалена. Зарегистрироваться снова можно в любое время.</i>")


EXAM_CANCELLED = {
    "uz": ("✅ <b>Imtihon bekor qilindi</b>\n\n"
           "Qaytadan yozilish uchun quyidagi <b>«📝 Roʻyxatdan oʻtish»</b> tugmasini bosing."),
    "ru": ("✅ <b>Регистрация отменена</b>\n\n"
           "Чтобы записаться снова, нажмите кнопку <b>«📝 Регистрация»</b> ниже."),
}

# ─── Filiallar boʻlimi ─────────────────────────────────────────

BRANCHES_REGION = {
    "uz": "<b>Filiallar</b>\nManzilni koʻrish uchun hududni tanlang.",
    "ru": "<b>Филиалы</b>\nВыберите регион, чтобы увидеть адрес.",
}


def branches_list(lang: str, place: str) -> str:
    return f"<b>{'Filiallar' if lang == 'uz' else 'Филиалы'}</b>\n{place}"


# ─── Xizmat xabarlari ──────────────────────────────────────────

CANCELLED = {"uz": "<b>Amal bekor qilindi</b>", "ru": "<b>Действие отменено</b>"}
EXPIRED = {
    "uz": "⚠️ <b>Sessiya muddati tugagan</b>\n<b>«📝 Roʻyxatdan oʻtish»</b> tugmasini qayta bosing.",
    "ru": "⚠️ <b>Сессия истекла</b>\nНажмите <b>«📝 Регистрация»</b> заново.",
}
ERROR = {
    "uz": "⚠️ <b>Texnik nosozlik</b>\nBirozdan soʻng qayta urinib koʻring.",
    "ru": "⚠️ <b>Техническая ошибка</b>\nПовторите попытку немного позже.",
}
USE_BUTTONS = {
    "uz": "ℹ️ Iltimos, menyudagi tugmalardan foydalaning.",
    "ru": "ℹ️ Пожалуйста, воспользуйтесь кнопками меню.",
}
