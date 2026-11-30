"""Boshqaruv paneli matnlari va tugma nomlari (faqat oʻzbek tilida).

Uslub: minimal — qalin sarlavha, kerak boʻlsa bitta izoh, raqamlar qalin, vaqt qiya.
"""
import time

BUTTONS = {
    "students": "📋 Oʻquvchilar roʻyxati",
    "branches": "📑 Filiallar hisoboti",
    "stats": "📊 Statistika",
    "broadcast": "📢 Reklama yuborish",
    "exit": "⬅️ Asosiy menyu",
    "cancel": "✖️ Bekor qilish",
    "send": "✅ Yuborish",
    "close_reg": "🔴 Roʻyxatni yopish",
    "open_reg": "🟢 Roʻyxatni ochish",
    "new_exam": "🔄 Yangi imtihon",
    "archive": "🗂 Arxiv",
    "rename": "✏️ Imtihon nomi",
    "confirm_close": "🔴 Ha, yopish",
    "confirm_open": "🟢 Ha, ochish",
    "continue": "Davom etish",
    "confirm_new": "✅ Ha, yangi imtihonni boshlash",
    "close": "✖️ Yopish",
}


def panel(exam_label: str, is_open: bool, total: int) -> str:
    """Panelga kirish: joriy imtihon va roʻyxat holati."""
    status = "🟢 ochiq" if is_open else "🔴 yopiq"
    return (
        "⚙️ <b>Siz boshqaruv panelidasiz</b>\n\n"
        f"Joriy imtihon: <b>{exam_label}</b>\n"
        f"Roʻyxat: <b>{status}</b> · <b>{total}</b> nafar"
    )


class Exam:
    CLOSE_CONFIRM = ("🔴 <b>Roʻyxatni yopasizmi?</b>\n\n"
                     "<i>Yangi arizalar va oʻzgartirishlar qabul qilinmaydi. Oʻquvchilarga "
                     "«Roʻyxatdan oʻtish yakunlandi» xabari koʻrsatiladi.</i>")
    OPEN_CONFIRM = "🟢 <b>Roʻyxatni ochasizmi?</b>\n\n<i>Oʻquvchilar yana roʻyxatdan oʻta oladi.</i>"
    CLOSED = "🔴 <b>Roʻyxat yopildi</b>"
    OPENED = "🟢 <b>Roʻyxat ochildi</b>"
    CANCELLED = "<b>Amal bekor qilindi</b>"
    ARCHIVE_EMPTY = "🗂 <b>Arxiv boʻsh</b>\n<i>Yangi imtihon boshlanganda joriy imtihon shu yerga oʻtadi.</i>"
    ARCHIVE_TITLE = "🗂 <b>Arxiv</b>\nExcel hisobotlarni olish uchun imtihonni tanlang."
    NOTIFY_STARTED = "<b>Yangi imtihon haqida xabar yuborilmoqda…</b>"
    ASK_TITLE = ("✏️ <b>Imtihon nomini kiriting</b>\n\n"
                 "<i>Masalan: 6-dekabr. Bu nom oʻquvchilarga va hisobotlarda koʻrinadi.</i>")
    BAD_TITLE = "⚠️ <b>Nom notoʻgʻri</b>\n<i>1–60 belgi boʻlsin, &lt; &gt; &amp; belgilarisiz. Qaytadan kiriting.</i>"

    @staticmethod
    def ask_rename(exam_label: str) -> str:
        return (f"✏️ <b>Imtihon nomini oʻzgartirish</b>\n\nJoriy imtihon: <b>{exam_label}</b>\n\n"
                "<i>Yangi nomni kiriting (masalan: 6-dekabr).</i>")

    @staticmethod
    def renamed(exam_label: str) -> str:
        return f"✅ <b>Imtihon nomi oʻzgartirildi</b>\n\nJoriy imtihon: <b>{exam_label}</b>"

    NOTIFY_SKIPPED ="ℹ️ <i>Hozir reklama yuborilmoqda — yangi imtihon haqidagi xabar yuborilmadi.</i>"

    @staticmethod
    def new_step1(exam_label: str, total: int) -> str:
        return ("🔄 <b>Yangi imtihon boshlaysizmi?</b>\n\n"
                f"Joriy imtihon <b>{exam_label}</b> ({total} nafar) arxivga oʻtadi. "
                "Barcha oʻquvchilar yangi imtihonga qaytadan roʻyxatdan oʻtadi.")

    @staticmethod
    def new_step2(exam_label: str, total: int) -> str:
        return ("⚠️ <b>Oxirgi tasdiq</b>\n\n"
                f"<b>{exam_label}</b> yakunlanadi, <b>{total}</b> ta ariza arxivga oʻtadi. "
                "Bu amalni orqaga qaytarib boʻlmaydi.")

    @staticmethod
    def new_done(exam_label: str) -> str:
        return (f"✅ <b>Yangi imtihon boshlandi</b>\n\n"
                f"Joriy imtihon: <b>{exam_label}</b>\nRoʻyxat: <b>🟢 ochiq</b>")

    @staticmethod
    def archive_item(exam_label: str, total: int) -> str:
        return f"{exam_label} — {total} nafar"

EXITED = {
    "uz": "<b>Asosiy menyu</b>",
    "ru": "<b>Главное меню</b>",
}


def _totals(s: dict) -> str:
    return f"Jami: <b>{s['total']}</b> nafar (UZ: {s['exam_uz']} | RU: {s['exam_ru']})"


def _report_caption(title: str, s: dict, exam: str, at: str) -> str:
    """Excel hisobot izohi: sarlavha, imtihon, jami (til kesimida) va hisobot vaqti."""
    return f"<b>{title}</b>\n{exam}\n\n{_totals(s)}\n\n<i>{at} holatiga</i>"


def students_caption(s: dict, exam: str, at: str) -> str:
    return _report_caption("📋 Oʻquvchilar roʻyxati", s, exam, at)


def branches_caption(s: dict, exam: str, at: str) -> str:
    return _report_caption("📑 Filiallar hisoboti", s, exam, at)


def stats(s: dict, exam: str, at: str) -> str:
    """Qisqa hisobot: jami, bugun, fanlar va filiallar (faqat arizasi borlari)."""
    def by_lang(x: dict) -> str:
        """Fan qaysi tillarda topshirilsa, faqat oʻshalar: UZ: 2 | RU: 1."""
        return " | ".join(f"{code.upper()}: {x[code]}" for code in x["langs"])

    subjects = [f"• {x['name']} — <b>{x['total']}</b> ({by_lang(x)})" for x in s["subjects"] if x["total"]]
    branches = [f"• {b['name']} — <b>{b['total']}</b>" for b in s["branches"] if b["total"]]
    parts = [
        f"📊 <b>Statistika</b>\n{exam}\n<i>{at} holatiga</i>",
        f"{_totals(s)}\nBugun: <b>{s['today']}</b> nafar",
    ]
    if levels := [f"• {x['name']} — <b>{x['total']}</b>" for x in s.get("levels", []) if x["total"]]:
        parts.append("<b>Darajalar:</b>\n" + "\n".join(levels))
    if subjects:
        parts.append("<b>Fanlar:</b>\n" + "\n".join(subjects))
    if branches:
        parts.append("<b>Filiallar:</b>\n" + "\n".join(branches))
    return "\n\n".join(parts)


class Broadcast:
    ASK = (
        "📢 <b>Reklama yuborish</b>\n"
        "Postni yuboring: matn, rasm, video, fayl yoki kanaldan forward (tugmalari bilan)."
    )
    BUSY = "ℹ️ <b>Reklama yuborilmoqda</b>\nTugashini kuting."
    ALREADY_RUNNING = "Reklama allaqachon yuborilmoqda"
    CANCELLED = "<b>Reklama bekor qilindi</b>"
    PREVIEW = "<b>Postning koʻrinishi:</b>"
    EXPIRED = "⚠️ <b>Post eskirgan</b>\nQaytadan boshlash uchun «📢 Reklama yuborish» tugmasini bosing."
    STARTED = "<b>Reklama yuborilmoqda…</b>"

    @staticmethod
    def confirm(count: int) -> str:
        return f"<b>Yuborishni tasdiqlang</b>\nQabul qiluvchilar: <b>{count}</b> nafar"

    @staticmethod
    def failed(msg: str) -> str:
        return f"⚠️ <b>Reklama yuborishda xatolik</b>\n<i>{msg}</i>"

    @staticmethod
    def report(s: dict, done: bool, what: str = "Reklama") -> str:
        """Yuborish hisoboti; what — «Reklama» yoki «Xabar» (yangi imtihon haqida)."""
        sec = round(time.monotonic() - s["started"])
        processed = s["sent"] + s["blocked"] + s["failed"]
        title = f"✅ <b>{what} yuborildi</b>" if done else f"<b>{what} yuborilmoqda…</b> {processed} / {s['total']}"
        return (
            f"{title}\n\n"
            f"Yetkazildi: <b>{s['sent']}</b>\n"
            f"Botni bloklagan: <b>{s['blocked']}</b>\n"
            f"Xatolik: <b>{s['failed']}</b>\n\n"
            f"<i>Vaqt: {sec // 60}:{sec % 60:02d}</i>"
        )


# Admin chatidagi buyruqlar menyusi
COMMANDS = [
    ("start", "Botni boshlash"),
    ("admin", "Boshqaruv paneli"),
    ("users", "Oʻquvchilar roʻyxati (Excel)"),
    ("filiallar", "Filiallar hisoboti (Excel)"),
    ("stats", "Statistika"),
    ("reklama", "Reklama yuborish"),
    ("restart", "Qaytadan boshlash"),
    ("cancel", "Amalni bekor qilish"),
    ("delete", "Maʼlumotlarimni oʻchirish"),
    ("help", "Yoʻriqnoma"),
]
