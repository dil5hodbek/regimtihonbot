"""Test muhiti: soxta Telegram sessiyasi bilan bot (internetga so'rov yuborilmaydi, haqiqiy bazaga tegmaydi)."""
import os
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

# Sozlamalar bot modullari import qilinishidan oldin beriladi
_tmp = Path(tempfile.mkdtemp(prefix="registan-bot-"))
os.environ.update({"BOT_TOKEN": "1:test", "ADMIN_IDS": "42", "REG_PASSWORD": "",
                   "REQUIRED_CHANNEL": "@RegImtihon_uz", "DB_PATH": str(_tmp / "test.db")})

from aiogram.client.session.base import BaseSession  # noqa: E402
from aiogram.exceptions import TelegramForbiddenError  # noqa: E402
from aiogram.methods import CopyMessage, EditMessageText, GetChatMember, SendDocument, SendMessage  # noqa: E402
from aiogram.types import ChatMemberLeft, ChatMemberMember, Message, MessageId, Update, User  # noqa: E402

from bot.app import create_bot, create_dispatcher  # noqa: E402
from bot.database import users  # noqa: E402
from bot.database.connection import db  # noqa: E402

ADMIN_ID = 42


class FakeSession(BaseSession):
    """Telegram API o'rniga so'rovlarni yozib boradi va oddiy javob qaytaradi."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list = []
        self.blocked: set[int] = set()  # bu foydalanuvchilarga yuborish 403 bilan tugaydi
        self.not_subscribed: set[int] = set()  # bu foydalanuvchilar kanalga aʼzo emas

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, GetChatMember):
            user = User(id=method.user_id, is_bot=False, first_name="X")
            if method.user_id in self.not_subscribed:
                return ChatMemberLeft(user=user)
            return ChatMemberMember(user=user)
        if isinstance(method, CopyMessage):
            if method.chat_id in self.blocked:
                raise TelegramForbiddenError(method=method, message="Forbidden: bot was blocked by the user")
            return MessageId(message_id=77)
        if isinstance(method, (SendMessage, SendDocument, EditMessageText)):
            chat_id = getattr(method, "chat_id", None) or 0
            return Message.model_validate({
                "message_id": 77, "date": datetime.now(), "chat": {"id": chat_id, "type": "private"},
                "text": getattr(method, "text", None) or "x",
            }).as_(bot)
        return True

    async def stream_content(self, *args, **kwargs):  # pragma: no cover — testlarda fayl yuklanmaydi
        yield b""

    async def close(self) -> None:
        pass


class Harness:
    def __init__(self) -> None:
        self.session = FakeSession()
        self.bot = create_bot("1:test", session=self.session)
        self.dp = create_dispatcher()
        self._update_id = 0

    @property
    def calls(self) -> list:
        return self.session.calls

    def last(self):
        """Oxirgi ko'rinadigan javob: (metod nomi, matn, tugmalar ro'yxati, metod)."""
        for m in reversed(self.calls):
            if type(m).__name__ in ("AnswerCallbackQuery", "DeleteMessage", "SendChatAction"):
                continue
            text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
            markup = getattr(m, "reply_markup", None)
            buttons = []
            if markup is not None and hasattr(markup, "inline_keyboard"):
                buttons = [b.text for row in markup.inline_keyboard for b in row]
            elif markup is not None and hasattr(markup, "keyboard"):
                buttons = [b.text for row in markup.keyboard for b in row]
            return type(m).__name__, text, buttons, m
        return None, "", [], None

    def last_of(self, method_name: str):
        """Berilgan turdagi oxirgi soʻrov (masalan, "EditMessageText")."""
        return next(m for m in reversed(self.calls) if type(m).__name__ == method_name)

    def reply_buttons(self) -> list[str]:
        """Oxirgi yuborilgan pastki (reply) klaviatura tugmalari."""
        for m in reversed(self.calls):
            markup = getattr(m, "reply_markup", None)
            if markup is not None and hasattr(markup, "keyboard"):
                return [b.text for row in markup.keyboard for b in row]
        return []

    async def feed(self, payload: dict) -> None:
        self._update_id += 1
        await self.dp.feed_update(self.bot, Update.model_validate({"update_id": self._update_id, **payload}, context={"bot": self.bot}))

    def user(self, user_id: int, first_name: str = "Vali", last_name: str = "Aliyev") -> "UserClient":
        return UserClient(self, user_id, first_name, last_name)


class UserClient:
    """Bitta foydalanuvchi nomidan xabar yuborish va tugma bosish."""

    def __init__(self, h: Harness, user_id: int, first_name: str, last_name: str) -> None:
        self.h = h
        self.frm = {"id": user_id, "is_bot": False, "first_name": first_name, "last_name": last_name}
        self.chat = {"id": user_id, "type": "private"}

    def _message(self, **extra) -> dict:
        return {"message_id": 1000 + self.h._update_id, "date": datetime.now(), "chat": self.chat, "from": self.frm, **extra}

    async def message(self, **extra) -> None:
        await self.h.feed({"message": self._message(**extra)})

    async def text(self, t: str) -> None:
        extra = {"text": t}
        if t.startswith("/"):
            extra["entities"] = [{"type": "bot_command", "offset": 0, "length": len(t.split()[0])}]
        await self.message(**extra)

    async def contact(self, phone: str, user_id: int | None = None) -> None:
        await self.message(contact={"phone_number": phone, "first_name": "X", "user_id": user_id or self.frm["id"]})

    async def press(self, data: str) -> None:
        await self.h.feed({"callback_query": {
            "id": str(self.h._update_id), "from": self.frm, "chat_instance": "x", "data": data,
            "message": {"message_id": 77, "date": datetime.now(), "chat": self.chat, "text": "x"},
        }})


@pytest.fixture(scope="session")
def harness() -> Harness:
    return Harness()


@pytest.fixture
def h(harness: Harness) -> Harness:
    harness.calls.clear()
    return harness


@pytest.fixture
def clean_db(harness):
    """Statistika va reklama testlari uchun toza jadvallar (xotiradagi keshlar ham tozalanadi)."""
    db.execute("DELETE FROM registrations")
    db.execute("DELETE FROM users")
    db.execute("DELETE FROM sessions")
    users.clear_cache()
    harness.dp.storage._cache.clear()
