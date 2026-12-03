"""Admin paneli: kirish/chiqish, ruxsatlar, statistika va Excel hisobotlar."""
import io

import pytest
from openpyxl import load_workbook

from bot.database import registrations

ADMIN = 42


@pytest.fixture
def sample(clean_db):
    registrations.save(telegram_id=1, username=None, full_name="Karimov Ali", phone="+998901112233",
                       region="tsh_city", district="yunusobod", branch="Registan Mega", subject="math", exam_lang="ru")
    registrations.save(telegram_id=2, username="madina", full_name="Yusupova Madina", phone="+998901112244",
                       region="tsh_city", district="yunusobod", branch="Registan Mega", subject="math", exam_lang="uz")
    registrations.save(telegram_id=3, username=None, full_name="Rahimov Sardor", phone="+998901112255",
                       region="buxoro", district=None, branch="Registan Buxoro", subject="physics", exam_lang="uz")


def last_workbook(h):
    doc = next(m for m in reversed(h.calls) if type(m).__name__ == "SendDocument")
    return load_workbook(io.BytesIO(doc.document.data)), doc.document.filename


async def test_admin_enter_and_exit(h):
    a = h.user(ADMIN)
    await a.text("/start")
    await a.press("lang:uz")
    assert "⚙️ Boshqaruv paneli" in h.last()[2]

    await a.text("⚙️ Boshqaruv paneli")
    _, text, buttons, _ = h.last()
    assert text.startswith("⚙️ <b>Siz boshqaruv panelidasiz</b>") and "Joriy imtihon: <b>№" in text
    assert "⬅️ Asosiy menyu" in buttons

    await a.text("⬅️ Asosiy menyu")
    _, text, buttons, _ = h.last()
    assert "Asosiy menyu" in text
    assert "📝 Roʻyxatdan oʻtish" in buttons


async def test_regular_user_cannot_use_admin_commands(h):
    u = h.user(500)
    for cmd in ("/admin", "/users", "/stats", "/reklama", "📊 Statistika"):
        await u.text(cmd)
        assert "menyudagi tugmalardan foydalaning" in h.last()[1], cmd


async def test_stats_by_subject_and_lang(h, sample):
    await h.user(ADMIN).text("/stats")
    text = h.last()[1]
    assert text.startswith("📊 <b>Statistika</b>\n№") and "holatiga</i>" in text
    assert "Jami: <b>3</b> nafar (UZ: 2 | RU: 1)" in text
    assert "Matematika — <b>2</b> (UZ: 1 | RU: 1)" in text
    assert "Fizika — <b>1</b> (UZ: 1)" in text
    assert "Rus tili" not in text, "arizasi yoʻq fanlar koʻrsatilmaydi"
    assert "Registan Mega — <b>2</b>" in text
    assert "Registan Uchtepa" not in text, "arizasi yoʻq filiallar koʻrsatilmaydi"
    assert "Hudud" not in text and "foydalanuvchilari" not in text


async def test_students_excel(h, sample):
    await h.user(ADMIN).text("/users")
    wb, filename = last_workbook(h)
    assert filename.startswith("oquvchilar_") and filename.endswith(".xlsx")
    assert wb.sheetnames == ["Barcha oʻquvchilar", "Registan Mega", "Registan Buxoro"]
    ws = wb.worksheets[0]
    assert [c.value for c in ws[4]][:6] == ["№", "Ism Familiya", "Telefon raqami", "Filial", "Fan", "Imtihon tili"]
    assert [c.value for c in ws[5]][:6] == [1, "Karimov Ali", "+998 90 111 22 33", "Registan Mega", "Matematika", "Rus"]
    assert ws[6][10].value == "@madina"
    assert ws[4][6].value == "Daraja"


async def test_branches_excel(h, sample):
    await h.user(ADMIN).text("📑 Filiallar hisoboti")
    wb, _ = last_workbook(h)
    ws = wb.worksheets[0]
    assert (ws.cell(1, 2).value, ws.cell(2, 2).value, ws.cell(2, 3).value) == ("Matematika", "Oʻzbek", "Rus")
    assert ws.cell(1, ws.max_column).value == "Jami"

    rows = {r[0].value: [c.value for c in r] for r in ws.iter_rows(min_row=3)}
    assert len(rows) == 55
    assert rows["Registan Mega"][1:3] == [1, 1]
    assert rows["Registan Mega"][-1] == 2
    assert rows["Registan Buxoro"][-1] == 1


async def test_report_captions_are_formatted(h, sample):
    await h.user(ADMIN).text("/users")
    doc = next(m for m in reversed(h.calls) if type(m).__name__ == "SendDocument")
    assert doc.caption.startswith("<b>📋 Oʻquvchilar roʻyxati</b>")
    assert "Jami: <b>3</b> nafar (UZ: 2 | RU: 1)" in doc.caption
    assert doc.caption.endswith("holatiga</i>")
