"""Hududlar va Toshkent shahri tumanlari roʻyxati."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    key: str
    uz: str
    ru: str
    has_districts: bool = False

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru


@dataclass(frozen=True)
class District:
    key: str
    uz: str
    ru: str

    def name(self, lang: str) -> str:
        return self.uz if lang == "uz" else self.ru


REGIONS: tuple[Region, ...] = (
    Region("tsh_city", "Toshkent shahri", "г. Ташкент", has_districts=True),
    Region("tsh_reg", "Toshkent viloyati", "Ташкентская область"),
    Region("andijon", "Andijon viloyati", "Андижанская область"),
    Region("buxoro", "Buxoro viloyati", "Бухарская область"),
    Region("fargona", "Fargʻona viloyati", "Ферганская область"),
    Region("jizzax", "Jizzax viloyati", "Джизакская область"),
    Region("xorazm", "Xorazm viloyati", "Хорезмская область"),
    Region("namangan", "Namangan viloyati", "Наманганская область"),
    Region("navoiy", "Navoiy viloyati", "Навоийская область"),
    Region("qashqadaryo", "Qashqadaryo viloyati", "Кашкадарьинская область"),
    Region("samarqand", "Samarqand viloyati", "Самаркандская область"),
    Region("sirdaryo", "Sirdaryo viloyati", "Сырдарьинская область"),
    Region("surxondaryo", "Surxondaryo viloyati", "Сурхандарьинская область"),
    Region("qoraqalpogiston", "Qoraqalpogʻiston Respublikasi", "Республика Каракалпакстан"),
)

DISTRICTS: tuple[District, ...] = (
    District("uchtepa", "Uchtepa tumani", "Учтепинский район"),
    District("chilonzor", "Chilonzor tumani", "Чиланзарский район"),
    District("yakkasaroy", "Yakkasaroy tumani", "Яккасарайский район"),
    District("sergeli", "Sergeli tumani", "Сергелийский район"),
    District("yunusobod", "Yunusobod tumani", "Юнусабадский район"),
    District("olmazor", "Olmazor tumani", "Алмазарский район"),
    District("mirzoulugbek", "Mirzo Ulugʻbek tumani", "Мирзо-Улугбекский район"),
    District("shayxontohur", "Shayxontohur tumani", "Шайхантахурский район"),
    District("mirobod", "Mirobod tumani", "Мирабадский район"),
    District("yashnobod", "Yashnobod tumani", "Яшнабадский район"),
)

_REGIONS = {r.key: r for r in REGIONS}
_DISTRICTS = {d.key: d for d in DISTRICTS}


def region(key: str | None) -> Region | None:
    return _REGIONS.get(key)


def district(key: str | None) -> District | None:
    return _DISTRICTS.get(key)
