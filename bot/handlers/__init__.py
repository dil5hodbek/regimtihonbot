"""Bot javoblari: admin qismi foydalanuvchi qismidan oldin tekshiriladi."""
from aiogram import Router

from . import admin, user

router = Router(name="root")
router.include_routers(admin.router, user.router)
