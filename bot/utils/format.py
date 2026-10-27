"""Matn va raqamlarni formatlash, tekshirish va me'yorlash."""
import html
import re

# Rasmiy oʻzbek lotin yozuvi: oʻ/gʻ — U+02BB (ʻ), tutuq belgisi — U+02BC (ʼ)
OKINA = "ʻ"
TUTUQ = "ʼ"
_APOSTROPHES = "'`‘’ʻʼ´"
_OG_RE = re.compile(rf"([oOgG])[{_APOSTROPHES}]")
_TUTUQ_RE = re.compile(rf"(?<=\w)[{_APOSTROPHES}](?=\w)")


def normalize_apostrophes(text: str) -> str:
    """Har xil apostroflarni rasmiy belgilarga keltirish: o'/g' → oʻ/gʻ, so'z ichidagi qolganlari → ʼ."""
    if not text:
        return text
    text = _OG_RE.sub(lambda m: m.group(1) + OKINA, text)
    return _TUTUQ_RE.sub(lambda m: m.group(0) if m.group(0) == OKINA else TUTUQ, text)


def escape(s: str) -> str:
    return html.escape(str(s), quote=False)


def app_no(reg_id: int) -> str:
    """Ariza raqami: 45 → "000045"."""
    return str(reg_id).zfill(6)


def format_phone(p: str) -> str:
    """"998901234567" → "+998 90 123 45 67"."""
    d = re.sub(r"\D", "", str(p))
    if len(d) != 12:
        return p
    return f"+{d[:3]} {d[3:5]} {d[5:8]} {d[8:10]} {d[10:]}"


def normalize_phone(text: str) -> str | None:
    """Qo'lda kiritilgan O'zbekiston raqamini "+998XXXXXXXXX" ko'rinishiga keltirish; noto'g'ri bo'lsa None.

    Qabul qilinadi: 901234567, 90 123 45 67, 998901234567, +998 (90) 123-45-67, 8 90 123 45 67.
    """
    d = re.sub(r"\D", "", text)
    if len(d) == 10 and d.startswith("8"):  # eski format: 8 90 ...
        d = d[1:]
    if len(d) == 9:
        d = "998" + d
    if len(d) == 12 and d.startswith("998") and d[3] != "0":
        return "+" + d
    return None


def is_valid_name(s: str) -> bool:
    """F.I.Sh.ga cheklov yoʻq: har qanday boʻsh boʻlmagan matn qabul qilinadi."""
    return bool(s and s.strip())


_NOT_NAME_CHARS = re.compile(rf"[^\w\s{_APOSTROPHES}-]|[\d_]")


def name_from_profile(first_name: str | None, last_name: str | None) -> str | None:
    """Telegram profilidan F.I.Sh. taklifi (familiya oldin): emoji, raqam va belgilar olib tashlanadi.

    "Vali 🇺🇿" + "Aliyev" → "Aliyev Vali". Tozalangach hech narsa qolmasa — None.
    """
    raw = " ".join(x for x in (last_name, first_name) if x)
    cleaned = " ".join(_NOT_NAME_CHARS.sub(" ", raw).split())
    return normalize_name(cleaned) if cleaned else None


def normalize_name(s: str) -> str:
    """F.I.Sh.ni me'yorlash: ortiqcha bo'shliqlar, rasmiy apostroflar, har so'z (va chiziqcha qismi) bosh harf bilan.

    "aliyev  o'tkir" → "Aliyev Oʻtkir", "ПЕТРОВ-ВОДКИН иван" → "Петров-Водкин Иван".
    """
    words = normalize_apostrophes(" ".join(s.split())).split(" ")
    return " ".join("-".join(part[:1].upper() + part[1:].lower() for part in w.split("-")) for w in words)
