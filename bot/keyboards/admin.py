"""Boshqaruv paneli tugmalari."""
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from ..locales.admin import BUTTONS


def _inline(*rows: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row]
                                                 for row in rows])


def panel(is_open: bool) -> ReplyKeyboardMarkup:
    """Panel: hisobotlar, reklama, roʻyxatni ochish/yopish (holatga qarab), yangi imtihon, arxiv."""
    toggle = BUTTONS["close_reg"] if is_open else BUTTONS["open_reg"]
    rows = [
        [BUTTONS["students"], BUTTONS["branches"]],
        [BUTTONS["stats"], BUTTONS["broadcast"]],
        [toggle, BUTTONS["new_exam"]],
        [BUTTONS["archive"], BUTTONS["rename"]],
        [BUTTONS["exit"]],
    ]
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=t) for t in row] for row in rows],
                               resize_keyboard=True, is_persistent=True)


CANCEL = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=BUTTONS["cancel"])]], resize_keyboard=True)

BROADCAST_CONFIRM = _inline([(BUTTONS["send"], "bc:send"), (BUTTONS["cancel"], "bc:cancel")])

CLOSE_CONFIRM = _inline([(BUTTONS["confirm_close"], "adm:close"), (BUTTONS["cancel"], "adm:no")])
OPEN_CONFIRM = _inline([(BUTTONS["confirm_open"], "adm:open"), (BUTTONS["cancel"], "adm:no")])
NEW_STEP1 = _inline([(BUTTONS["continue"], "adm:new:2"), (BUTTONS["cancel"], "adm:no")])
NEW_STEP2 = _inline([(BUTTONS["confirm_new"], "adm:new:yes")], [(BUTTONS["cancel"], "adm:no")])


def archive(items: list[tuple[str, int]]) -> InlineKeyboardMarkup:
    """items: (yozuv, imtihon id)."""
    return _inline(*[[(text, f"adm:arch:{exam_id}")] for text, exam_id in items], [(BUTTONS["close"], "nav:close")])
