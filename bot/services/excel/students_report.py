"""Oʻquvchilar roʻyxati (Excel): umumiy varaq + har bir filial alohida varaqda."""
from collections import defaultdict

from openpyxl.utils import get_column_letter

from ...catalog import BRANCHES, district, level, region, subject
from ...utils.format import format_phone
from .styles import CENTER, LANG_NAME, header_cell, new_book, paint_row, sheet_name, title, to_bytes

# (sarlavha, kenglik, markazlash)
COLUMNS = [
    ("№", 6, True),
    ("Ism Familiya", 30, False),
    ("Telefon raqami", 19, False),
    ("Filial", 30, False),
    ("Fan", 14, False),
    ("Imtihon tili", 12, True),
    ("Daraja", 12, True),
    ("Hudud", 26, False),
    ("Tuman", 22, False),
    ("Roʻyxatdan oʻtgan sana", 20, True),
    ("Telegram", 18, False),
]


def _values(r, n: int) -> list:
    s, g, d, lv = subject(r["subject"]), region(r["region"]), district(r["district"]), level(r["level"])
    return [
        n,
        r["full_name"],
        format_phone(r["phone"]),
        r["branch"],
        s.uz if s else r["subject"],
        LANG_NAME.get(r["exam_lang"], r["exam_lang"]),
        f"{lv.key} ({lv.grades(s.start)})" if lv and s else (r["level"] or ""),
        g.uz if g else r["region"],
        d.uz if d else "",
        r["updated_at"],
        f"@{r['username']}" if r["username"] else "",
    ]


def _add_sheet(wb, name: str, heading: str, rows: list, exam_label: str) -> None:
    ws = wb.create_sheet(sheet_name(name))
    n = len(COLUMNS)
    title(ws, heading, n, f"  •  {exam_label}  •  Jami: {len(rows)} nafar")

    for i, (header, width, _) in enumerate(COLUMNS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
        header_cell(ws, 4, i, header)
    ws.row_dimensions[4].height = 30

    for i, r in enumerate(rows):
        row = 5 + i
        for col, value in enumerate(_values(r, i + 1), start=1):
            ws.cell(row, col, value)
        paint_row(ws, row, n, i)
        for col, (_, _, center) in enumerate(COLUMNS, start=1):
            if center:
                ws.cell(row, col).alignment = CENTER
    if not rows:
        ws.cell(5, 2, "Hozircha roʻyxatdan oʻtganlar yoʻq")

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:{get_column_letter(n)}{max(4, 4 + len(rows))}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "4:4"


def build_students_report(rows: list, exam_label: str) -> bytes:
    wb = new_book()
    _add_sheet(wb, "Barcha oʻquvchilar", "MILLIY SERTIFIKAT SINOV IMTIHONIGA ROʻYXATDAN OʻTGANLAR", rows, exam_label)

    # Arizalar filiallar boʻyicha bir marta guruhlanadi (O(N)); faqat arizasi bor filiallar uchun varaq
    by_branch: dict[str, list] = defaultdict(list)
    for r in rows:
        by_branch[r["branch"]].append(r)
    for b in BRANCHES:
        if of := by_branch.get(b.name):
            _add_sheet(wb, b.name, f"{b.name.upper()} — ROʻYXATDAN OʻTGANLAR", of, exam_label)
    return to_bytes(wb)
