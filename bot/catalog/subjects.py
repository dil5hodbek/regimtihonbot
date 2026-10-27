"""Imtihon fanlari va imtihon tillari."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Subject:
    key: str
    uz: str
    ru: str
    langs: tuple[str, ...]  # imtihon tillari; bitta til bo'lsa, til so'ralmaydi

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru


SUBJECTS: tuple[Subject, ...] = (
    Subject("math", "Matematika", "Математика", ("uz", "ru")),
    Subject("native", "Ona tili", "Родной язык", ("uz",)),
    Subject("russian", "Rus tili", "Русский язык", ("ru",)),
    Subject("law", "Huquq", "Право", ("uz", "ru")),
    Subject("physics", "Fizika", "Физика", ("uz",)),
    Subject("biology", "Biologiya", "Биология", ("uz", "ru")),
    Subject("chemistry", "Kimyo", "Химия", ("uz", "ru")),
    Subject("history", "Tarix", "История", ("uz", "ru")),
)

EXAM_LANGS: dict[str, dict[str, str]] = {
    "uz": {"uz": "Oʻzbek tili", "ru": "Узбекский язык"},
    "ru": {"uz": "Rus tili", "ru": "Русский язык"},
}

_SUBJECTS = {s.key: s for s in SUBJECTS}


def subject(key: str | None) -> Subject | None:
    return _SUBJECTS.get(key)
