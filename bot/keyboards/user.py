"""Foydalanuvchi tugmalari: asosiy menyu, hudud/filial/fan tanlash, ism va telefon kiritish.

Navigatsiya qoidasi: ichki darajalarda inline «⬅️ Orqaga»; maʼlumotnoma roʻyxatida «✖️ Yopish».
Roʻyxatdan oʻtish davomida asosiy menyu yopiladi va pastda faqat «✖️ Bekor qilish» turadi.
p — callback prefiksi: "" roʻyxatdan oʻtish uchun, "f" filiallar maʼlumotnomasi uchun.
"""
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from ..catalog import DISTRICTS, EXAM_LANGS, LEVELS, REGIONS, SUBJECTS, branches_of
from ..config import CHANNEL_URL
from ..locales.messages import BTN, MENU, PLACEHOLDER

Row = list[tuple[str, str]]


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _grid(items: Row, per_row: int, *tail: Row) -> InlineKeyboardMarkup:
    """Inline tugmalarni n tadan qatorlarga joylash; tail — oxiridagi navigatsiya qatorlari."""
    buttons = [_button(t, d) for t, d in items]
    rows = [buttons[i:i + per_row] for i in range(0, len(buttons), per_row)]
    rows += [[_button(t, d) for t, d in row] for row in tail if row]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _reply(rows: list[list[str | KeyboardButton]], placeholder: str, *, one_time: bool = False) -> ReplyKeyboardMarkup:
    keyboard = [[b if isinstance(b, KeyboardButton) else KeyboardButton(text=b) for b in row] for row in rows]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=one_time,
                               input_field_placeholder=placeholder)


def _back(l: str, data: str) -> Row:
    return [(BTN["back"][l], data)]


def _exit(l: str, p: str) -> Row:
    """Yuqori daraja: maʼlumotnomada — «Yopish»; roʻyxatdan oʻtishda «Bekor qilish» pastki menyuda turadi."""
    return [(BTN["close"][l], "nav:close")] if p else []


# ─── Pastki (reply) klaviaturalar ──────────────────────────────

def menu(l: str, is_admin: bool = False) -> ReplyKeyboardMarkup:
    """Asosiy menyu: tugma bosilgach yopiladi (⌨️ belgisi orqali qayta ochiladi)."""
    rows = [
        [MENU["register"][l]],
        [MENU["my_app"][l], MENU["branches"][l]],
        [MENU["help"][l], MENU["lang"][l]],
    ]
    if is_admin:
        rows.append([MENU["admin_enter"][l]])
    return _reply(rows, PLACEHOLDER["menu"][l], one_time=True)


def name(l: str, full_name: str | None) -> ReplyKeyboardMarkup:
    """1-qator: Telegram profilidagi ism (bir bosishda yuboriladi), 2-qator: «⬅️ Orqaga»."""
    rows = [[full_name]] if full_name else []
    return _reply([*rows, [MENU["back"][l]]], PLACEHOLDER["name"][l])


def phone(l: str) -> ReplyKeyboardMarkup:
    """1-qator: raqamni yuborish, 2-qator: «⬅️ Orqaga»."""
    return _reply([[KeyboardButton(text=BTN["send_phone"][l], request_contact=True)],
                   [MENU["back"][l]]], PLACEHOLDER["phone"][l])


def cancel(l: str) -> ReplyKeyboardMarkup:
    return _reply([[MENU["cancel"][l]]], PLACEHOLDER["password"][l])


# ─── Inline klaviaturalar ──────────────────────────────────────

def lang() -> InlineKeyboardMarkup:
    return _grid([("🇺🇿 Oʻzbekcha", "lang:uz"), ("🇷🇺 Русский", "lang:ru")], 2)


def regions(l: str, p: str = "") -> InlineKeyboardMarkup:
    return _grid([(r.name(l), f"{p}reg:{r.key}") for r in REGIONS], 2, _exit(l, p))


def districts(l: str, p: str = "") -> InlineKeyboardMarkup:
    return _grid([(d.name(l), f"{p}dst:{d.key}") for d in DISTRICTS], 2, _back(l, f"{p}nav:regions"))


def branches(l: str, region_key: str, district_key: str | None, back_data: str, p: str = "") -> InlineKeyboardMarkup:
    items = [(b.name, f"{p}br:{b.id}") for b in branches_of(region_key, district_key)]
    return _grid(items, 1, _back(l, back_data))


def back(l: str, data: str) -> InlineKeyboardMarkup:
    return _grid([], 1, _back(l, data))


def subjects(l: str) -> InlineKeyboardMarkup:
    return _grid([(s.name(l), f"sub:{s.key}") for s in SUBJECTS], 2)


def exam_langs(l: str, langs: tuple[str, ...]) -> InlineKeyboardMarkup:
    flag = {"uz": "🇺🇿", "ru": "🇷🇺"}
    items = [(f"{flag[code]} {EXAM_LANGS[code][l]}", f"el:{code}") for code in langs]
    return _grid(items, 2, _back(l, "nav:subjects"))


def levels(l: str, start: int) -> InlineKeyboardMarkup:
    """Daraja tugmalari; sinflar oraligʻi tanlangan fanga qarab (start — fan boshlanadigan sinf)."""
    return _grid([(lv.button(l, start), f"lvl:{lv.key}") for lv in LEVELS], 1, _back(l, "nav:subjects"))


def confirm(l: str) -> InlineKeyboardMarkup:
    return _grid([(BTN["confirm"][l], "nav:confirm")], 1,
                 [(BTN["back"][l], "nav:subjects"), (BTN["restart"][l], "nav:restart")])


def update(l: str) -> InlineKeyboardMarkup:
    """«Imtihonlarim» kartasi: maʼlumotlarni oʻzgartirish yoki imtihonni bekor qilish."""
    return _grid([(BTN["update"][l], "nav:restart"), (BTN["exam_cancel"][l], "exam:cancel")], 1)


def register_now(l: str) -> InlineKeyboardMarkup:
    """Imtihon yoʻq boʻlganda — roʻyxatdan oʻtishni shu yerdan boshlash."""
    return _grid([(MENU["register"][l], "go:register")], 1)


def exam_cancel_confirm(l: str) -> InlineKeyboardMarkup:
    return _grid([(BTN["exam_cancel_yes"][l], "exam:cancel:yes")], 1, _back(l, "exam:show"))


def subscribe(l: str) -> InlineKeyboardMarkup:
    """Majburiy obuna: kanalga havola va aʼzolikni qayta tekshirish."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=BTN["channel_join"][l], url=CHANNEL_URL)],
        [_button(BTN["channel_check"][l], "chk:sub")],
    ])


def channel(l: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=BTN["channel_open"][l], url=CHANNEL_URL)]])


def delete_confirm(l: str) -> InlineKeyboardMarkup:
    return _grid([(BTN["delete_yes"][l], "del:yes"), (BTN["delete_no"][l], "del:no")], 2)
