"""Majburiy obuna: foydalanuvchi kanalga aʼzo ekanini tekshirish."""
import logging

from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramAPIError

from ..config import REQUIRED_CHANNEL

log = logging.getLogger(__name__)

_MEMBER_STATUSES = {ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.MEMBER}


async def is_subscribed(bot: Bot, user_id: int) -> bool:
    """Kanal sozlanmagan yoki bot aʼzolikni tekshira olmasa (kanalda admin emas) — True: roʻyxatdan oʻtish toʻxtamaydi."""
    if not REQUIRED_CHANNEL:
        return True
    try:
        member = await bot.get_chat_member(REQUIRED_CHANNEL, user_id)
    except TelegramAPIError as e:
        log.warning("%s aʼzoligini tekshirib boʻlmadi (bot kanalda administratormi?): %s", REQUIRED_CHANNEL, e)
        return True
    if member.status in _MEMBER_STATUSES:
        return True
    # Cheklangan (restricted) foydalanuvchi kanalda qolgan boʻlishi mumkin
    return member.status == ChatMemberStatus.RESTRICTED and bool(getattr(member, "is_member", False))
