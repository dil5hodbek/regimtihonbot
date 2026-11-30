"""Imtihon fanlari va imtihon tillari."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Subject:
    key: str
    uz: str
    ru: str
    langs: tuple[str, ...]  # imtihon tillari; bitta til bo'lsa, til so'ralmaydi
    start: int = 5          # test qaysi sinf materialidan boshlanadi (daraja oraligʻi shundan hisoblanadi)
    upto: tuple[tuple[str, int], ...] = ()  # daraja → oxirgi sinf, umumiy qoidadan farq qilsa

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru


SUBJECTS: tuple[Subject, ...] = (
    Subject("math", "Matematika", "Математика", ("uz", "ru")),
    Subject("native", "Ona tili", "Родной язык", ("uz",)),
    Subject("russian", "Rus tili", "Русский язык", ("ru",)),
    Subject("law", "Huquq", "Право", ("uz", "ru"), start=8, upto=(("B", 9),)),
    Subject("physics", "Fizika", "Физика", ("uz",), start=6, upto=(("B", 9), ("C", 8))),
    Subject("biology", "Biologiya", "Биология", ("uz", "ru")),
    Subject("chemistry", "Kimyo", "Химия", ("uz", "ru"), start=7, upto=(("B", 9), ("C", 8))),
    Subject("history", "Tarix", "История", ("uz", "ru")),
)

EXAM_LANGS: dict[str, dict[str, str]] = {
    "uz": {"uz": "Oʻzbek tili", "ru": "Узбекский язык"},
    "ru": {"uz": "Rus tili", "ru": "Русский язык"},
}

_SUBJECTS = {s.key: s for s in SUBJECTS}


def subject(key: str | None) -> Subject | None:
    return _SUBJECTS.get(key)
