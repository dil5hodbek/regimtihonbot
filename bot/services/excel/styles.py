"""Excel hisobotlarining umumiy uslublari va yordamchi funksiyalari."""
import io
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.worksheet import Worksheet

from ...utils.time import now

NAVY = "1F3864"
ZEBRA = "F5F8FC"
FONT = "Calibri"
_thin = Side(style="thin", color="BFBFBF")
BORDER = Border(top=_thin, left=_thin, bottom=_thin, right=_thin)
CENTER = Alignment(horizontal="center", vertical="center")
LANG_NAME = {"uz": "Oʻzbek", "ru": "Rus"}


def sheet_name(s: str) -> str:
    """Excel varaq nomi: taqiqlangan belgilarsiz, 31 belgigacha."""
    return re.sub(r"[\\/?*\[\]:]", "", s)[:31]


def new_book() -> Workbook:
    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.creator = "Registan"
    return wb


def title(ws: Worksheet, text: str, cols: int, subtitle_extra: str = "") -> None:
    """Varaq tepasidagi sarlavha (2 qator); jadval 4-qatordan boshlanadi."""
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=cols)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=cols)
    t = ws.cell(1, 1, text)
    t.font = Font(name=FONT, size=14, bold=True, color=NAVY)
    t.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 26
    s = ws.cell(2, 1, f"Registan oʻquv markazi  •  Hisobot sanasi: {now()}{subtitle_extra}")
    s.font = Font(name=FONT, size=10, italic=True, color="595959")


def header_cell(ws: Worksheet, row: int, col: int, value: str) -> None:
    c = ws.cell(row, col, value)
    c.font = Font(name=FONT, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BORDER


def paint_row(ws: Worksheet, row: int, cols: int, index: int) -> None:
    """Qatorga chegara, shrift va juft-toq fon berish."""
    fill = PatternFill("solid", fgColor=ZEBRA) if index % 2 else None
    for col in range(1, cols + 1):
        c = ws.cell(row, col)
        c.border = BORDER
        c.font = Font(name=FONT)
        if fill:
            c.fill = fill


def to_bytes(wb: Workbook) -> bytes:
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
