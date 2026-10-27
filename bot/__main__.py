"""Ishga tushirish: python -m bot"""
import asyncio
import logging

from aiogram import Bot

from .app import create_bot, create_dispatcher, setup_profile
from .config import ADMIN_IDS, BOT_TOKEN
from .database import connection
from .utils.telegram import run

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)
log = logging.getLogger("bot")


async def main() -> None:
    bot = create_bot(BOT_TOKEN)
    dp = create_dispatcher()

    @dp.startup()
    async def on_startup(bot: Bot) -> None:
        _, me = await asyncio.gather(setup_profile(bot), run(bot.get_me()))
        log.info("@%s ishga tushdi (%s). Adminlar: %s", me.username, LOOP,
                 ", ".join(map(str, ADMIN_IDS)) or "koʻrsatilmagan")

    @dp.shutdown()
    async def on_shutdown() -> None:
        connection.close()
        log.info("Bot to'xtatildi")

    # Ctrl+C / SIGTERM da aiogram polling'ni to'g'ri to'xtatadi
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    # Linux serverda uvloop (asyncio dan 2–4 barobar tezroq event loop); Windows'da oddiy asyncio
    try:
        import uvloop
        LOOP = "uvloop"
        uvloop.run(main())
    except ImportError:
        LOOP = "asyncio"
        asyncio.run(main())
