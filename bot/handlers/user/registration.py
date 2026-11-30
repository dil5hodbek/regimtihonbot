"""Roʻyxatdan oʻtish: kanalga obuna → parol → hudud → (tuman) → filial → F.I.Sh. → telefon → fan → til → daraja → tasdiqlash."""
import asyncio
import contextlib
import hmac
import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, User

from ...catalog import LEVELS, branch, district, level, region, subject
from ...config import REG_PASSWORD, REQUIRED_CHANNEL, is_admin
from ...database import exams, registrations, users
from ...keyboards import user as kb
from ...locales import messages as M
from ...services.subscription import is_subscribed
from ...utils.format import app_no, is_valid_name, name_from_profile, normalize_name, normalize_phone
from ...utils.telegram import delete_many, run, safe_edit, set_reply_keyboard
from ...utils.time import human_date
from .context import Registration, application_view, both, branch_view, place_name, show_application, show_menu

router = Router(name="registration")

FORM_FIELDS = ("region", "branch", "name", "phone", "subject", "exam_lang", "level")


def _callback_arg(call: CallbackQuery) -> str:
    return call.data.split(":", 1)[1]


# ─── Boshlash va parol ─────────────────────────────────────────

async def begin(message: Message, user: User, lang: str, header: str | None = None) -> None:
    """Mavjud arizani yoki roʻyxatdan oʻtishni koʻrsatish.

    Roʻyxatdan oʻtish davomida pastda asosiy menyu oʻrniga faqat «✖️ Bekor qilish» turadi.
    header berilsa (masalan, «Parol tasdiqlandi»), klaviatura shu xabar bilan, aks holda jimgina almashtiriladi.
    """
    if reg := registrations.get(user.id):
        await show_application(message, lang, reg)
        return
    regions = message.answer(M.CHOOSE_REGION[lang], reply_markup=kb.regions(lang))
    if header:
        await message.answer(header, reply_markup=kb.cancel(lang))
        await regions
    else:
        await set_reply_keyboard(message, kb.cancel(lang), then=regions)


def needs_password(user_id: int) -> bool:
    """Parolni bir marta toʻgʻri kiritganlardan va adminlardan qayta soʻralmaydi."""
    return bool(REG_PASSWORD) and not is_admin(user_id) and not users.is_verified(user_id)


async def proceed(message: Message, user: User, state: FSMContext, lang: str) -> None:
    """Obuna tasdiqlangandan keyin: kerak boʻlsa parol, aks holda roʻyxatdan oʻtishning oʻzi."""
    if await registration_closed(message, user, lang):
        return
    if needs_password(user.id):
        await state.set_state(Registration.password)
        prompt = await message.answer(M.ASK_PASSWORD[lang], reply_markup=kb.cancel(lang))
        await state.update_data(pw_messages=[prompt.message_id])
        return
    await begin(message, user, lang)


async def registration_closed(message: Message, user: User, lang: str) -> bool:
    """Roʻyxat yopiq boʻlsa: arizasi borlarga karta (faqat koʻrish), qolganlarga «Roʻyxatdan oʻtish yakunlandi»."""
    if exams.is_open():
        return False
    if reg := registrations.get(user.id):
        await show_application(message, lang, reg)
    else:
        await message.answer(M.reg_closed(lang, REQUIRED_CHANNEL))
    return True


async def start_registration(message: Message, user: User, state: FSMContext, lang: str) -> None:
    await state.clear()
    if await registration_closed(message, user, lang):
        return
    # Kanalga aʼzo boʻlganlardan obuna soʻralmaydi
    if not await is_subscribed(message.bot, user.id):
        await message.answer(M.subscribe(lang, REQUIRED_CHANNEL), reply_markup=kb.subscribe(lang))
        return
    await proceed(message, user, state, lang)


@router.message(F.text.in_(both("register")))
async def register(message: Message, state: FSMContext, lang: str) -> None:
    await start_registration(message, message.from_user, state, lang)


@router.callback_query(F.data == "go:register")
async def register_from_button(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    """«Imtihonlarim»dagi «📝 Roʻyxatdan oʻtish» tugmasi: tugma olib tashlanadi, roʻyxatdan oʻtish boshlanadi."""
    with contextlib.suppress(Exception):
        await call.message.edit_reply_markup(reply_markup=None)
    await start_registration(call.message, call.from_user, state, lang)


@router.callback_query(F.data == "chk:sub")
async def check_subscription(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    if not await is_subscribed(call.bot, call.from_user.id):
        await call.answer(M.NOT_SUBSCRIBED[lang], show_alert=True)
        return
    await safe_edit(call, M.SUBSCRIBED[lang])
    await state.clear()
    await proceed(call.message, call.from_user, state, lang)


@router.message(Registration.password, F.text)
async def check_password(message: Message, state: FSMContext, lang: str) -> None:
    """Parol (toʻgʻri yoki notoʻgʻri) chatda qolmaydi; muvaffaqiyatdan soʻng soʻrov va ogohlantirishlar ham oʻchiriladi.

    Oʻchirish va javob soʻrovlari parallel yuboriladi.
    """
    pw_messages: list[int] = (await state.get_data()).get("pw_messages", [])

    # Doimiy vaqtli taqqoslash: javob vaqtidan parolni taxmin qilib boʻlmaydi
    if not hmac.compare_digest(message.text.strip().encode(), REG_PASSWORD.encode()):
        _, warning = await asyncio.gather(delete_many(message.bot, message.chat.id, [message.message_id]),
                                          run(message.answer(M.BAD_PASSWORD[lang])))
        await state.update_data(pw_messages=[*pw_messages, warning.message_id])
        return

    users.set_verified(message.from_user.id)
    await delete_many(message.bot, message.chat.id, [message.message_id, *pw_messages])
    await state.set_state(None)
    await state.update_data(pw_messages=None)
    await begin(message, message.from_user, lang, header=M.PASSWORD_OK[lang])


# ─── Hudud, tuman, filial ──────────────────────────────────────

@router.callback_query(F.data == "nav:regions")
async def back_to_regions(call: CallbackQuery, lang: str) -> None:
    await safe_edit(call, M.CHOOSE_REGION[lang], kb.regions(lang))


@router.callback_query(F.data == "nav:restart")
async def restart(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    if not exams.is_open():
        await safe_edit(call, M.reg_closed(lang, REQUIRED_CHANNEL))
        return
    await set_reply_keyboard(call.message, kb.cancel(lang), then=safe_edit(call, M.CHOOSE_REGION[lang], kb.regions(lang)))


@router.callback_query(F.data.startswith("reg:"))
async def choose_region(call: CallbackQuery, lang: str) -> None:
    if not (r := region(_callback_arg(call))):
        return
    if r.has_districts:
        await safe_edit(call, M.CHOOSE_DISTRICT[lang], kb.districts(lang))
    else:
        await safe_edit(call, M.choose_branch(lang, r.name(lang)), kb.branches(lang, r.key, None, "nav:regions"))


@router.callback_query(F.data.startswith("dst:"))
async def choose_district(call: CallbackQuery, lang: str) -> None:
    if not (d := district(_callback_arg(call))):
        return
    await safe_edit(call, M.choose_branch(lang, place_name(lang, "tsh_city", d.key)),
                    kb.branches(lang, "tsh_city", d.key, "reg:tsh_city"))


@router.callback_query(F.data.startswith("br:"))
async def choose_branch(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    if not (b := branch(int(_callback_arg(call)))):
        return
    await state.update_data(region=b.region, district=b.district, branch=b.name)
    await state.set_state(Registration.name)

    await safe_edit(call, M.branch_selected(lang, branch_view(b)))
    suggestion = name_from_profile(call.from_user.first_name, call.from_user.last_name)
    await call.message.answer(M.ask_name(lang, suggestion), reply_markup=kb.name(lang, suggestion))


# ─── F.I.Sh. va telefon ────────────────────────────────────────

@router.message(Registration.name, F.text.in_(both("back")))
async def back_from_name(message: Message, state: FSMContext, lang: str) -> None:
    """Ism bosqichidan filial tanlashga qaytish (hudud va tuman saqlanadi)."""
    data = await state.get_data()
    await state.set_state(None)
    region_key, district_key = data.get("region"), data.get("district")
    if not region_key:
        await begin(message, message.from_user, lang)
        return
    back_data = "reg:tsh_city" if district_key else "nav:regions"
    await set_reply_keyboard(message, kb.cancel(lang), then=message.answer(
        M.choose_branch(lang, place_name(lang, region_key, district_key)),
        reply_markup=kb.branches(lang, region_key, district_key, back_data)))


@router.message(Registration.phone, F.text.in_(both("back")))
async def back_from_phone(message: Message, state: FSMContext, lang: str) -> None:
    """Telefon bosqichidan ism kiritishga qaytish."""
    await state.set_state(Registration.name)
    suggestion = name_from_profile(message.from_user.first_name, message.from_user.last_name)
    await message.answer(M.ask_name(lang, suggestion), reply_markup=kb.name(lang, suggestion))


@router.message(Registration.name, F.text)
async def enter_name(message: Message, state: FSMContext, lang: str) -> None:
    if not is_valid_name(message.text):
        await message.answer(M.BAD_NAME[lang])
        return
    await state.update_data(name=normalize_name(message.text))
    await state.set_state(Registration.phone)
    await message.answer(M.ASK_PHONE[lang], reply_markup=kb.phone(lang))


@router.message(Registration.name)
async def name_not_text(message: Message, lang: str) -> None:
    """Stiker, rasm va h.k. yuborilsa — ism matn koʻrinishida soʻraladi."""
    await message.answer(M.BAD_NAME[lang])


async def accept_phone(message: Message, state: FSMContext, lang: str, phone: str) -> None:
    await state.update_data(phone=phone)
    await state.set_state(None)  # maʼlumotlar saqlanadi, matn kutilmaydi
    await message.answer(M.PHONE_ACCEPTED[lang], reply_markup=kb.cancel(lang))
    await message.answer(M.CHOOSE_SUBJECT[lang], reply_markup=kb.subjects(lang))


@router.message(Registration.phone, F.contact)
async def phone_contact(message: Message, state: FSMContext, lang: str) -> None:
    c = message.contact
    if c.user_id != message.from_user.id:  # boshqa odamning kontakti yoki qoʻlda yaratilgan kontakt
        await message.answer(M.FOREIGN_CONTACT[lang])
        return
    await accept_phone(message, state, lang, "+" + re.sub(r"\D", "", c.phone_number))


@router.message(Registration.phone, F.text)
async def phone_text(message: Message, state: FSMContext, lang: str) -> None:
    if not (phone := normalize_phone(message.text)):
        await message.answer(M.BAD_PHONE[lang])
        return
    await accept_phone(message, state, lang, phone)


# ─── Fan va imtihon tili ───────────────────────────────────────

async def _form(state: FSMContext) -> dict | None:
    """Toʻliq toʻldirilgan ariza maʼlumotlari yoki None (sessiya eskirgan)."""
    data = await state.get_data()
    return data if all(data.get(k) for k in FORM_FIELDS) else None


async def show_confirm(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    if not (data := await _form(state)):
        await call.message.answer(M.EXPIRED[lang])
        return
    await safe_edit(call, M.confirm(lang, application_view(lang, data)), kb.confirm(lang))


async def ask_level(call: CallbackQuery, lang: str, s) -> None:
    await safe_edit(call, M.choose_level(lang, LEVELS, s.name(lang), s.start), kb.levels(lang, s.start))


@router.callback_query(F.data == "nav:subjects")
async def back_to_subjects(call: CallbackQuery, lang: str) -> None:
    await safe_edit(call, M.CHOOSE_SUBJECT[lang], kb.subjects(lang))


@router.callback_query(F.data.startswith("sub:"))
async def choose_subject(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    if not (s := subject(_callback_arg(call))):
        return
    await state.update_data(subject=s.key, level=None)
    # Bitta tilli fanlarda (Ona tili, Rus tili, Fizika) til soʻralmaydi
    if len(s.langs) == 1:
        await state.update_data(exam_lang=s.langs[0])
        await ask_level(call, lang, s)
        return
    await safe_edit(call, M.choose_exam_lang(lang, s.name(lang)), kb.exam_langs(lang, s.langs))


@router.callback_query(F.data.in_({"el:uz", "el:ru"}))
async def choose_exam_lang(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    code = _callback_arg(call)
    s = subject((await state.get_data()).get("subject"))
    if not s or code not in s.langs:
        await call.message.answer(M.EXPIRED[lang])
        return
    await state.update_data(exam_lang=code)
    await ask_level(call, lang, s)


@router.callback_query(F.data.startswith("lvl:"))
async def choose_level(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    """Savollar qiyinlik darajasi (A / B / C) — har biri uchun alohida test."""
    if not (lv := level(_callback_arg(call))):
        return
    await state.update_data(level=lv.key)
    await show_confirm(call, state, lang)


# ─── Tasdiqlash ────────────────────────────────────────────────

@router.callback_query(F.data == "nav:confirm")
async def confirm(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    if not exams.is_open():  # toʻldirish davomida roʻyxat yopilgan boʻlishi mumkin
        await state.clear()
        await safe_edit(call, M.reg_closed(lang, REQUIRED_CHANNEL))
        await show_menu(call.message, call.from_user, lang, M.MAIN_MENU[lang])
        return
    if not (data := await _form(state)):
        await call.message.answer(M.EXPIRED[lang])
        return

    row = registrations.save(
        telegram_id=call.from_user.id,
        username=call.from_user.username,
        full_name=data["name"],
        phone=data["phone"],
        region=data["region"],
        district=data.get("district"),
        branch=data["branch"],
        subject=data["subject"],
        exam_lang=data["exam_lang"],
        level=data["level"],
    )
    await state.clear()
    text = M.success(lang, app_no(row["id"]), human_date(row["updated_at"]), application_view(lang, data))
    if REQUIRED_CHANNEL:
        text += "\n\n" + M.channel_note(lang, REQUIRED_CHANNEL)
    await safe_edit(call, text, kb.channel(lang) if REQUIRED_CHANNEL else None)
    # Roʻyxatdan oʻtish tugadi: pastdagi «Bekor qilish» oʻrniga asosiy menyu qaytadi
    await show_menu(call.message, call.from_user, lang, M.MAIN_MENU[lang])
