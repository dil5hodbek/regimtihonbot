"""«Filiallar» boʻlimi: hudud → (tuman) → filial manzili. Callback prefiksi: "f"."""
from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from ...catalog import branch, district, region
from ...keyboards import user as kb
from ...locales import messages as M
from ...utils.telegram import safe_edit
from .context import both, branch_view, place_name

router = Router(name="branches-directory")


@router.message(F.text.in_(both("branches")))
async def open_directory(message: Message, lang: str) -> None:
    await message.answer(M.BRANCHES_REGION[lang], reply_markup=kb.regions(lang, "f"))


@router.callback_query(F.data == "fnav:regions")
async def back_to_regions(call: CallbackQuery, lang: str) -> None:
    await safe_edit(call, M.BRANCHES_REGION[lang], kb.regions(lang, "f"))


@router.callback_query(F.data.startswith("freg:"))
async def choose_region(call: CallbackQuery, lang: str) -> None:
    if not (r := region(call.data.split(":", 1)[1])):
        return
    if r.has_districts:
        await safe_edit(call, M.CHOOSE_DISTRICT[lang], kb.districts(lang, "f"))
    else:
        await safe_edit(call, M.branches_list(lang, r.name(lang)), kb.branches(lang, r.key, None, "fnav:regions", "f"))


@router.callback_query(F.data.startswith("fdst:"))
async def choose_district(call: CallbackQuery, lang: str) -> None:
    if not (d := district(call.data.split(":", 1)[1])):
        return
    await safe_edit(call, M.branches_list(lang, place_name(lang, "tsh_city", d.key)),
                    kb.branches(lang, "tsh_city", d.key, "freg:tsh_city", "f"))


@router.callback_query(F.data.startswith("fbr:"))
async def show_branch(call: CallbackQuery, lang: str) -> None:
    if not (b := branch(int(call.data.split(":", 1)[1]))):
        return
    back_data = f"fdst:{b.district}" if b.district else f"freg:{b.region}"
    await safe_edit(call, M.branch_info(branch_view(b)), kb.back(lang, back_data))
