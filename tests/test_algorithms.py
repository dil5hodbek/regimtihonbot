"""Yordamchi algoritmlar: imlo meʼyorlash, ism va telefon tekshiruvi, statistika hisoblagichi, tezlik cheklagich."""
import asyncio
import time

import pytest

from bot.services.broadcast import RateLimiter
from bot.services.statistics import tally
from bot.utils.format import is_valid_name, name_from_profile, normalize_apostrophes, normalize_name, normalize_phone


@pytest.mark.parametrize(("raw", "expected"), [
    ("O'zbekiston", "Oʻzbekiston"),
    ("Qo‘qon, G`ijduvon", "Qoʻqon, Gʻijduvon"),
    ("ma'lumot", "maʼlumot"),
    ("San'at va ta'lim", "Sanʼat va taʼlim"),
    ("Toʻraqoʻrgʻon", "Toʻraqoʻrgʻon"),  # allaqachon toʻgʻri — oʻzgarmaydi
])
def test_normalize_apostrophes(raw, expected):
    assert normalize_apostrophes(raw) == expected


@pytest.mark.parametrize(("raw", "expected"), [
    ("aliyev  vali", "Aliyev Vali"),
    ("QO'CHQOROV o'tkir", "Qoʻchqorov Oʻtkir"),
    ("петров-водкин иван", "Петров-Водкин Иван"),
])
def test_normalize_name(raw, expected):
    assert normalize_name(raw) == expected


@pytest.mark.parametrize(("name", "ok"), [
    # Cheklov yoʻq: har qanday boʻsh boʻlmagan matn
    ("Aliyev Vali", True), ("Vali", True), ("Ali 2bek", True), ("A B C D E", True), ("Иванов", True),
    ("", False), ("   ", False),
])
def test_is_valid_name(name, ok):
    assert is_valid_name(name) is ok


@pytest.mark.parametrize(("raw", "expected"), [
    ("90 123 45 67", "+998901234567"),
    ("+998 (90) 123-45-67", "+998901234567"),
    ("8 90 123 45 67", "+998901234567"),
    ("998901234567", "+998901234567"),
    ("12345", None), ("998001234567", None), ("+7 901 234 56 78", None),
])
def test_normalize_phone(raw, expected):
    assert normalize_phone(raw) == expected


def test_tally_single_pass_counts():
    today = time.strftime("%Y-%m-%d")
    rows = [
        {"level": "A", "exam_lang": "uz", "subject": "math", "branch": "A", "region": "tsh_city", "district": "chilonzor", "created_at": f"{today} 10:00:00"},
        {"level": "B", "exam_lang": "ru", "subject": "math", "branch": "A", "region": "tsh_city", "district": "chilonzor", "created_at": "2020-01-01 10:00:00"},
        {"level": None, "exam_lang": "uz", "subject": "physics", "branch": "B", "region": "buxoro", "district": None, "created_at": "2020-01-01 10:00:00"},
    ]
    t = tally(rows)
    assert (t.total, t.by_lang["uz"], t.by_lang["ru"]) == (3, 2, 1)
    assert t.by_subject_lang["math", "uz"] == 1 and t.by_subject_lang["math", "ru"] == 1
    assert t.by_branch == {"A": 2, "B": 1}
    assert t.by_branch_subject_lang["A", "math", "ru"] == 1


async def test_rate_limiter_spaces_requests():
    limiter = RateLimiter(rate=50)  # 20 ms oraliq
    start = time.monotonic()
    await asyncio.gather(*(limiter.wait() for _ in range(6)))
    assert time.monotonic() - start >= 0.09  # 5 oraliq × 20 ms (aniqlikka zaxira bilan)


@pytest.mark.parametrize(("first", "last", "expected"), [
    ("Vali", "Aliyev", "Aliyev Vali"),
    ("vali 🇺🇿", "ALIYEV", "Aliyev Vali"),
    ("Avaz_2008", "Rakhmonov", "Rakhmonov Avaz"),
    ("Bek", None, "Bek"),          # bitta soʻz ham taklif qilinadi
    ("🔥🔥", None, None),
])
def test_name_from_profile(first, last, expected):
    assert name_from_profile(first, last) == expected
