"""Savollar qiyinlik darajalari: har bir daraja uchun alohida test."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Level:
    key: str
    icon: str
    uz: str        # "A daraja"
    ru: str        # "Уровень A"
    grades: str    # "5–11"
    note_uz: str
    note_ru: str

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru

    def short(self, lang: str) -> str:
        """Karta va hisobotlar uchun: "A daraja (5–11-sinflar)"."""
        return f"{self.uz} ({self.grades}-sinflar)" if lang == "uz" else f"{self.ru} ({self.grades} классы)"

    def button(self, lang: str) -> str:
        return f"{self.icon} {self.uz} · {self.grades}-sinf" if lang == "uz" else f"{self.icon} {self.ru} · {self.grades} кл."


LEVELS: tuple[Level, ...] = (
    Level("A", "🔴", "A daraja", "Уровень A", "5–11",
          "haqiqiy Milliy sertifikat darajasi", "уровень настоящего Национального сертификата"),
    Level("B", "🟡", "B daraja", "Уровень B", "5–8",
          "oʻrta daraja", "средний уровень"),
    Level("C", "🟢", "C daraja", "Уровень C", "5–6",
          "eng oson daraja", "самый лёгкий уровень"),
)

_BY_KEY = {lv.key: lv for lv in LEVELS}


def level(key: str | None) -> Level | None:
    return _BY_KEY.get(key or "")
