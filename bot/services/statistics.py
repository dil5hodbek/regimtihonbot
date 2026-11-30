"""Roʻyxatdan oʻtganlar statistikasi (admin xabari va Excel hisobotlar uchun umumiy).

Barcha koʻrsatkichlar arizalar ustidan bitta oʻtishda hisoblanadi: O(N) vaqt.
"""
from collections import Counter
from dataclasses import dataclass, field

from ..catalog import BRANCHES, LEVELS, SUBJECTS
from ..database import registrations
from ..utils.time import now


@dataclass
class Tally:
    """Arizalar boʻyicha hisoblagichlar."""
    total: int = 0
    today: int = 0
    by_lang: Counter = field(default_factory=Counter)                 # til → soni
    by_level: Counter = field(default_factory=Counter)                # daraja (A/B/C) → soni
    by_subject_lang: Counter = field(default_factory=Counter)         # (fan, til) → soni
    by_branch: Counter = field(default_factory=Counter)               # filial → soni
    by_branch_subject_lang: Counter = field(default_factory=Counter)  # (filial, fan, til) → soni


def tally(rows) -> Tally:
    t = Tally()
    today = now()[:10]
    for r in rows:
        lang, subj, branch = r["exam_lang"], r["subject"], r["branch"]
        t.total += 1
        t.today += r["created_at"].startswith(today)
        t.by_lang[lang] += 1
        t.by_level[r["level"]] += 1
        t.by_subject_lang[subj, lang] += 1
        t.by_branch[branch] += 1
        t.by_branch_subject_lang[branch, subj, lang] += 1
    return t


def collect(exam_id: int | None = None) -> dict:
    """Imtihon statistikasi (koʻrsatilmasa — joriy imtihon)."""
    rows = registrations.all_(exam_id)
    t = tally(rows)
    subjects = [
        {"name": s.uz, "langs": s.langs, "uz": t.by_subject_lang[s.key, "uz"], "ru": t.by_subject_lang[s.key, "ru"],
         "total": t.by_subject_lang[s.key, "uz"] + t.by_subject_lang[s.key, "ru"]}
        for s in SUBJECTS
    ]
    return {
        "rows": rows,
        "tally": t,
        "total": t.total,
        "today": t.today,
        "exam_uz": t.by_lang["uz"],
        "exam_ru": t.by_lang["ru"],
        "subjects": subjects,
        "levels": [{"name": lv.short("uz"), "total": t.by_level[lv.key]} for lv in LEVELS],
        "branches": sorted(({"name": b.name, "total": t.by_branch[b.name]} for b in BRANCHES),
                           key=lambda x: -x["total"]),
    }
