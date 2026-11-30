"""Savollar qiyinlik darajalari: har bir daraja uchun alohida test.

Daraja qaysi sinflar materialini oʻz ichiga olishi fanga bogʻliq: oraliq fan oʻqitila boshlangan sinfdan
(Subject.start) daraja chegarasigacha (upto). Masalan, Kimyo (7-sinfdan): A — 7–11, B — 7–8, C — 7.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Level:
    key: str
    icon: str
    uz: str        # "A daraja"
    ru: str        # "Уровень A"
    upto: int      # eng yuqori sinf
    note_uz: str
    note_ru: str

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru

    def grades(self, start: int) -> str:
        """Fan uchun sinflar oraligʻi: "7–11" yoki bitta sinf boʻlsa "8"."""
        end = max(start, self.upto)
        return str(start) if end == start else f"{start}–{end}"

    def grades_text(self, lang: str, start: int) -> str:
        """"7–11-sinflar" / "8-sinf" (ruscha: "7–11 классы" / "8 класс")."""
        g = self.grades(start)
        single = "–" not in g
        if lang == "uz":
            return f"{g}-sinf" if single else f"{g}-sinflar"
        return f"{g} класс" if single else f"{g} классы"

    def short(self, lang: str, start: int | None = None) -> str:
        """Karta uchun: "A daraja (7–11-sinflar)"; fan nomaʼlum boʻlsa — "A daraja"."""
        name = self.name(lang)
        return f"{name} ({self.grades_text(lang, start)})" if start else name

    def button(self, lang: str, start: int) -> str:
        suffix = "sinf" if lang == "uz" else "кл."
        sep = "-" if lang == "uz" else " "
        return f"{self.icon} {self.name(lang)} · {self.grades(start)}{sep}{suffix}"


LEVELS: tuple[Level, ...] = (
    Level("A", "🔴", "A daraja", "Уровень A", 11,
          "haqiqiy Milliy sertifikat darajasi", "уровень настоящего Национального сертификата"),
    Level("B", "🟡", "B daraja", "Уровень B", 8,
          "oʻrta daraja", "средний уровень"),
    Level("C", "🟢", "C daraja", "Уровень C", 6,
          "eng oson daraja", "самый лёгкий уровень"),
)

_BY_KEY = {lv.key: lv for lv in LEVELS}


def level(key: str | None) -> Level | None:
    return _BY_KEY.get(key or "")
