"""Filiallar statistikasi (Excel): har filial bitta qatorda, tepada fanlar, har fan ostida Oʻzbek / Rus, oxirida Jami.

Sonlar oldindan hisoblangan (filial, fan, til) hisoblagichidan olinadi: jadval O(B × C) da quriladi.
"""
from collections import Counter

from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from ...catalog import BRANCHES, SUBJECTS
from .styles import CENTER, FONT, LANG_NAME, header_cell, new_book, paint_row, to_bytes


def build_branches_report(by_branch_subject_lang: Counter, by_branch: Counter) -> bytes:
    wb = new_book()
    ws = wb.create_sheet("Filiallar")

    # 1-qator: fan nomi (tillari boʻyicha birlashtirilgan), 2-qator: Oʻzbek / Rus
    ws.column_dimensions["A"].width = 32
    ws.merge_cells("A1:A2")
    header_cell(ws, 1, 1, "Filial")
    header_cell(ws, 2, 1, None)

    cols, col = [], 2
    for s in SUBJECTS:
        if len(s.langs) > 1:
            ws.merge_cells(start_row=1, start_column=col, end_row=1, end_column=col + len(s.langs) - 1)
        for i, lang in enumerate(s.langs):
            header_cell(ws, 1, col, s.uz if i == 0 else None)
            header_cell(ws, 2, col, LANG_NAME[lang])
            ws.column_dimensions[get_column_letter(col)].width = 10
            cols.append((s.key, lang))
            col += 1

    total_col = col
    ws.column_dimensions[get_column_letter(total_col)].width = 10
    ws.merge_cells(start_row=1, start_column=total_col, end_row=2, end_column=total_col)
    header_cell(ws, 1, total_col, "Jami")
    header_cell(ws, 2, total_col, None)

    for i, b in enumerate(BRANCHES):
        row = 3 + i
        counts = [by_branch_subject_lang[b.name, key, lang] for key, lang in cols]
        for c, value in enumerate([b.name, *counts, by_branch[b.name]], start=1):
            ws.cell(row, c, value)
        paint_row(ws, row, total_col, i)
        for c in range(2, total_col + 1):
            ws.cell(row, c).alignment = CENTER
        ws.cell(row, total_col).font = Font(name=FONT, bold=True)

    ws.freeze_panes = "B3"
    return to_bytes(wb)
