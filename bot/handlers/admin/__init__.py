"""Administrator qismi: faqat .env dagi ADMIN_IDS ro'yxatidagi foydalanuvchilar uchun ishlaydi."""
from aiogram import Router
from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from ...config import is_admin
from . import broadcast, exams, panel, reports


class IsAdmin(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        return bool(event.from_user) and is_admin(event.from_user.id)


router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())
# Tartib: panel tugmalari reklama posti kutilayotganda ham ishlaydi (reklama holati oxirida)
router.include_routers(panel.router, reports.router, exams.router, broadcast.router)
