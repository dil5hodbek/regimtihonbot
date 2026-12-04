"""Registan filiallari: nomi, hududi, tumani (faqat Toshkent shahri uchun) va manzili."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Branch:
    id: int
    name: str
    region: str
    district: str | None
    address: str


_RAW = (
    ("Registan Uchtepa", "tsh_city", "uchtepa", "Uchtepa tumani, Lutfiy koʻchasi, 65-uy"),
    ("Registan Uchtepa Akademiya", "tsh_city", "uchtepa", "Uchtepa tumani, Nayman mahallasi, 22-uy"),
    ("Registan Uchtepa Hokimiyat", "tsh_city", "uchtepa", "Farhod koʻchasi, 3-B uy"),
    ("Registan Chilonzor", "tsh_city", "chilonzor", "Chilonzor tumani, Kichik halqa yoʻli, 6/1-uy"),
    ("Registan Algoritm", "tsh_city", "chilonzor", "Chilonzor tumani, Algoritm dahasi, 2A-uy"),
    ("Registan Drujba", "tsh_city", "chilonzor", "Chilonzor tumani, Furqat koʻchasi, Olmazor mahallasi, 15/3-uy"),
    ("Registan Yakkasaroy", "tsh_city", "yakkasaroy", "Yakkasaroy tumani, Shota Rustaveli koʻchasi, 53-uy"),
    ("Registan Sergeli", "tsh_city", "sergeli", "Sergeli tumani, Mehrigiyo koʻchasi, 1A-uy"),
    ("Registan Shahriston", "tsh_city", "yunusobod", "Yunusobod tumani, Amir Temur koʻchasi, 141-uy"),
    ("Registan Universam", "tsh_city", "yunusobod", "Yunusobod tumani, Amir Temur koʻchasi, 129-uy"),
    ("Registan Mega", "tsh_city", "yunusobod", "Yunusobod tumani, Yangi shahar koʻchasi, 16-uy"),
    ("Registan Sampi", "tsh_city", "yunusobod", "Yunusobod tumani, Bogʻishamol koʻchasi, 25-uy"),
    ("Registan Sayram", "tsh_city", "yunusobod", "Yunusobod tumani, Yangi Yunusobod koʻchasi, 25-uy"),
    ("Registan Shohsaroy", "tsh_city", "yunusobod", "Yunusobod tumani, Ahmad Donish koʻchasi, 4A-uy"),
    ("Registan Yunusobod Akademiya", "tsh_city", "yunusobod", "Yunusobod tumani, Sitor koʻchasi, 4A-uy (Korzinka)"),
    ("Registan Olmazor", "tsh_city", "olmazor", "Olmazor tumani, Universitet koʻchasi, 1-uy"),
    ("Registan Chorsu", "tsh_city", "olmazor", "Olmazor tumani, Beruniy koʻchasi, 1A-uy"),
    ("Registan Mirzo Ulugʻbek", "tsh_city", "mirzoulugbek", "Mirzo Ulugʻbek tumani, Buyuk Ipak yoʻli koʻchasi, 77-uy"),
    ("Registan TTZ Diadora", "tsh_city", "mirzoulugbek", "Mirzo Ulugʻbek tumani, Yuzrabot koʻchasi, 40-uy"),
    ("Registan Shayxontohur", "tsh_city", "shayxontohur", "Shayxontohur tumani, Qoratosh koʻchasi, 2-uy"),
    ("Registan Qoʻyliq", "tsh_city", "mirobod", "Mirobod tumani, Fargʻona yoʻli koʻchasi, 769-uy"),
    ("Registan Yashnobod", "tsh_city", "yashnobod", "Yashnobod tumani, Beshariq koʻchasi, 79-uy"),
    ("Registan Risoviy", "tsh_city", "yashnobod", "Yashnobod tumani, Fargʻona yoʻli koʻchasi, 12-B uy"),
    ("Registan Chirchiq", "tsh_reg", None, "Chirchiq shahri, 35-uy"),
    ("Registan Qibray", "tsh_reg", None, "Qibray tumani, Zebiniso koʻchasi, 2-uy"),
    ("Registan Nurafshon", "tsh_reg", None, "Nurafshon shahri, Toshkent yoʻli koʻchasi, 80-uy"),
    ("Registan Olmaliq", "tsh_reg", None, "Olmaliq shahri, Ehtirom koʻchasi (2-qavat)"),
    ("Registan Yangiyoʻl", "tsh_reg", None, "Yangiyoʻl shahri, Samarqand koʻchasi (1-oilaviy poliklinika)"),
    ("Registan Samarqand", "samarqand", None, "Samarqand shahri, Buyuk Ipak yoʻli koʻchasi, 32-uy"),
    ("Registan Samarqand Dagbitskiy", "samarqand", None, "Samarqand shahri, Dahbet koʻchasi, 234-uy"),
    ("Registan Bulungʻur", "samarqand", None, "Bulungʻur tumani, 26-uy"),
    ("Registan Kattaqoʻrgʻon", "samarqand", None, "Kattaqoʻrgʻon shahri, Amir Temur koʻchasi, 30-uy"),
    ("Registan Narpay", "samarqand", None, "Narpay tumani, Rabotolchin mahallasi (14-maktab)"),
    ("Registan Qarshi", "qashqadaryo", None, "Qarshi shahri, Islom Karimov koʻchasi, 37-uy"),
    ("Registan Kitob", "qashqadaryo", None, "Kitob tumani, 478-uy"),
    ("Registan Shahrisabz", "qashqadaryo", None, "Shahrisabz tumani, 10-uy"),
    ("Registan Koson", "qashqadaryo", None, "Koson tumani, Uch Qirra shaharchasi"),
    ("Registan Fargʻona", "fargona", None, "Fargʻona shahri, Yuksalish koʻchasi, 79B-uy"),
    ("Registan Rishton", "fargona", None, "Rishton shahri"),
    ("Registan Qoʻqon", "fargona", None, "Qoʻqon shahri, Turon koʻchasi, 30A-uy"),
    ("Registan Dangʻara", "fargona", None, "Dangʻara tumani, Navbahor koʻchasi, 153-uy"),
    ("Registan Fargʻona Abituriyent", "fargona", None, "Fargʻona shahri"),
    ("Registan Bagʻdod", "fargona", None, "Bagʻdod tumani, Mustaqillik koʻchasi, 1-uy"),
    ("Registan Namangan", "namangan", None, "Namangan shahri, Sardoba, A. Navoiy koʻchasi, 23A-uy"),
    ("Registan Toʻraqoʻrgʻon", "namangan", None, "Toʻraqoʻrgʻon tumani, Musaffo savdo markazi"),
    ("Registan Andijon", "andijon", None, "Andijon shahri, Boburshoh koʻchasi, 43-uy"),
    ("Registan Jizzax", "jizzax", None, "Jizzax shahri, Sharof Rashidov shoh koʻchasi"),
    ("Registan Urganch", "xorazm", None, "Urganch shahri, Yangi Shovot koʻchasi, 19-uy"),
    ("Registan Navoiy", "navoiy", None, "Navoiy shahri, Xalqlar doʻstligi koʻchasi, 63-uy"),
    ("Registan Nukus", "qoraqalpogiston", None, "Nukus shahri, Saraev koʻchasi, 83-uy"),
    ("Registan Buxoro", "buxoro", None, "Buxoro shahri, Mustaqillik koʻchasi, 12-uy"),
    ("Registan Denov", "surxondaryo", None, "Denov shahri, Sharof Rashidov koʻchasi, 172-uy"),
    ("Registan Termiz", "surxondaryo", None, "Termiz shahri, Alisher Navoiy koʻchasi, 12A-uy"),
    ("Registan Guliston", "sirdaryo", None, "Guliston shahri, Sayxun koʻchasi"),
    ("Registan Asaka", "andijon", None, "Asaka shahri"),
    ("Registan Ishtixon", "samarqand", None, "Ishtixon tumani"),
)

BRANCHES: tuple[Branch, ...] = tuple(Branch(i, *row) for i, row in enumerate(_RAW))


_BY_NAME = {b.name: b for b in BRANCHES}


def branch_by_name(name: str | None) -> Branch | None:
    """Arizada saqlangan filial nomi boʻyicha (manzilini koʻrsatish uchun)."""
    return _BY_NAME.get(name)


def branch(branch_id: int) -> Branch | None:
    return BRANCHES[branch_id] if 0 <= branch_id < len(BRANCHES) else None


def branches_of(region_key: str, district_key: str | None = None) -> list[Branch]:
    return [b for b in BRANCHES if b.region == region_key and (not district_key or b.district == district_key)]
