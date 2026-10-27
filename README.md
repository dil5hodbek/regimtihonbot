# Registan — Milliy sertifikat sinov imtihoni boti

Registan o'quv markazining rasmiy Telegram boti: o'quvchilarni Milliy sertifikat sinov (mock) imtihoniga ro'yxatdan o'tkazadi, adminlarga Excel hisobot, statistika va reklama yuborish imkonini beradi.

**Texnologiyalar:** Python 3.12+ · aiogram 3 · SQLite · openpyxl

## Imkoniyatlar

**Foydalanuvchi uchun** (o'zbek va rus tillarida)
- 📝 Ro'yxatdan o'tish: parol → hudud → (Toshkent shahri uchun tuman) → filial → F.I.Sh. → telefon → fan → imtihon tili → tasdiqlash
- 📄 Mening arizam — ariza raqami va ma'lumotlarni ko'rish, o'zgartirish
- 🏢 Filiallar — barcha filiallar manzillari
- ℹ️ Yoʻriqnoma (/help) — foydalanish tartibi
- 🌐 Til — oʻzbek / rus tilini almashtirish
- /cancel — joriy amalni bekor qilish
- /restart — qaytadan boshlash (jarayon tozalanadi, til saqlanadi)
- /delete — maʼlumotlarni butunlay oʻchirish (tasdiqlash bilan): ariza, til va parol tasdigʻi oʻchadi, keyingi safar parol yana soʻraladi

**Majburiy obuna:** «Roʻyxatdan oʻtish» bosilganda foydalanuvchi `.env` dagi `REQUIRED_CHANNEL` (@RegImtihon_uz) kanaliga aʼzo ekani tekshiriladi; aʼzo boʻlmasa, kanal havolasi va «✅ Aʼzolikni tekshirish» tugmasi chiqadi, aʼzolardan soʻralmaydi. Roʻyxatdan oʻtish yakunida natijalar shu kanalda eʼlon qilinishi aytiladi. ⚠️ Bot kanalda **administrator** boʻlishi shart — aks holda tekshiruv oʻtkazib yuboriladi (logda ogohlantirish).

Parol `.env` dagi `REG_PASSWORD` orqali beriladi. Uni bir marta to'g'ri kiritgan foydalanuvchidan qayta so'ralmaydi, adminlardan umuman so'ralmaydi; parol yozilgan xabar chatdan avtomatik o'chiriladi.

Bitta Telegram akkaunt — bitta ariza. Qayta ro'yxatdan o'tilsa, mavjud ariza yangilanadi (ariza raqami saqlanadi).

**Admin uchun** (`.env` dagi `ADMIN_IDS`)

Admin menyusida qoʻshimcha **«⚙️ Boshqaruv paneli»** tugmasi bor. Panel pastki menyu tugmalari bilan ishlaydi; **«⬅️ Asosiy menyu»** oddiy menyuga qaytaradi.

| Tugma / buyruq | Natija |
|---|---|
| 📋 Oʻquvchilar roʻyxati · `/users` | O'quvchilar ro'yxati: umumiy varaq + har bir filial alohida varaqda |
| 📑 Filiallar hisoboti · `/filiallar` | Filial × fan × o'zbek/rus jadvali, oxirida jami |
| 📊 Statistika · `/stats` | Qisqacha hisobot: fanlar, hududlar, filiallar, faol va botni bloklaganlar |
| 📢 Reklama yuborish · `/reklama` | Matn, rasm, video, fayl yoki tugmali forward postni barcha faol foydalanuvchilarga yuborish. Avval ko'rinishi va qabul qiluvchilar soni chiqadi, tasdiqlangach fonda yuboriladi (~25 xabar/soniya), jarayon va yakuniy hisobot ko'rsatiladi. Botni bloklaganlar avtomatik belgilanadi. |
| 🔴 Roʻyxatni yopish / 🟢 Roʻyxatni ochish | Joriy imtihonga roʻyxatni yopish yoki ochish (tasdiqlash bilan). Yopiq boʻlsa oʻquvchilarga «Roʻyxatdan oʻtish yakunlandi» chiqadi, arizalarni faqat koʻrish mumkin. |
| 🔄 Yangi imtihon | Ikki bosqichli tasdiq bilan: joriy imtihon arxivga oʻtadi, roʻyxati ochiq yangi imtihon (oy nomi bilan) boshlanadi, barcha foydalanuvchilarga «Roʻyxatdan oʻtish ochildi» xabari yuboriladi. Parol har bir imtihon uchun bir marta soʻraladi. |
| 🗂 Arxiv | Oʻtgan imtihonlar roʻyxati; tanlangan imtihon boʻyicha ikkala Excel hisobot. |

## O'rnatish (Windows)

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```

`.env` faylida `BOT_TOKEN`, `ADMIN_IDS` va `REG_PASSWORD` ni to'ldiring, so'ng:

```bash
.venv\Scripts\python -m bot
```

Linux serverda: `python3 -m venv .venv`, `.venv/bin/pip install -r requirements.txt`, `.venv/bin/python -m bot`.

Admin chat ID sini bilish uchun botga `/id` yuboring. Admin buyruqlari menyuda ko'rinishi uchun admin botga kamida bir marta `/start` bosgan bo'lishi kerak (so'ng botni qayta ishga tushiring).

## Serverda doimiy ishlatish (Linux, systemd)

`/etc/systemd/system/registan-bot.service`:

```ini
[Unit]
Description=Registan Milliy sertifikat boti
After=network-online.target

[Service]
WorkingDirectory=/opt/registan-bot
ExecStart=/opt/registan-bot/.venv/bin/python -m bot
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now registan-bot
journalctl -u registan-bot -f      # loglar
```

## Ma'lumotlar va zaxira nusxa

Barcha ma'lumotlar `data/bot.db` faylida (arizalar, foydalanuvchilar, jarayondagi sessiyalar). Zaxira nusxa uchun shu faylni (va yonidagi `bot.db-wal`, `bot.db-shm`) muntazam nusxalab turing. Bot qayta ishga tushganda foydalanuvchilar to'ldirayotgan arizalar yo'qolmaydi.

## Filiallar, hududlar, fanlar va matnlarni o'zgartirish

| Fayl | Nima bor |
|---|---|
| `bot/catalog/branches.py` | Filiallar: nomi, hududi, tumani, manzili |
| `bot/catalog/regions.py` | Hududlar va Toshkent shahri tumanlari |
| `bot/catalog/subjects.py` | Fanlar va imtihon tillari (`langs`; bitta til bo'lsa, til so'ralmaydi) |
| `bot/locales/messages.py` | Foydalanuvchiga ko'rinadigan barcha matnlar (o'zbek / rus) |
| `bot/locales/admin.py` | Admin paneli matnlari va tugmalari |
| `bot/locales/profile.py` | Botning Telegram profilidagi tavsifi |

O'zgartirishdan keyin botni qayta ishga tushiring. Diqqat: arizalarda filial **nomi** saqlanadi — mavjud filial nomini o'zgartirsangiz, eski arizalar eski nom bilan qoladi.

## Testlar

```bash
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

Testlar soxta Telegram sessiyasi bilan ishlaydi (internetga so'rov yubormaydi, haqiqiy bazaga tegmaydi): ro'yxatdan o'tish, parol, admin paneli, Excel hisobotlar va reklama tekshiriladi.

## Loyiha tuzilmasi

```
bot/
├── __main__.py                  Ishga tushirish: python -m bot
├── app.py                       Bot va Dispatcher: FSM ombori, middleware, handlerlar, xatolar, bot profili
├── config.py                    .env sozlamalari (token, adminlar, parol, baza yo'li)
├── middlewares.py               Tugma bosilishiga javob, Telegram so'rovlarini qayta yuborish
│
├── catalog/                     Ma'lumotnomalar
│   ├── regions.py               Hududlar va Toshkent shahri tumanlari
│   ├── branches.py              Filiallar
│   └── subjects.py              Fanlar va imtihon tillari
│
├── locales/                     Matnlar
│   ├── messages.py              Foydalanuvchi matnlari (uz / ru)
│   ├── admin.py                 Admin paneli matnlari va tugma nomlari
│   └── profile.py               Bot tavsifi va buyruqlar izohi
│
├── keyboards/                   Tugmalar
│   ├── user.py                  Asosiy menyu, hudud/filial/fan tanlash, ism va telefon
│   └── admin.py                 Admin paneli va reklama tasdiqlash
│
├── handlers/                    Bot javoblari (admin qismi foydalanuvchi qismidan oldin)
│   ├── user/
│   │   ├── __init__.py          Foydalanuvchi routerlarini yig'ish (tartib muhim)
│   │   ├── context.py           Umumiy yordamchilar va FSM holatlari
│   │   ├── menu.py              /start, til tanlash, Mening arizam, Bekor qilish
│   │   ├── branches_directory.py «Filiallar» bo'limi
│   │   └── registration.py      Ro'yxatdan o'tish: parol → … → tasdiqlash
│   └── admin/
│       ├── __init__.py          Faqat ADMIN_IDS uchun filtr
│       ├── panel.py             Admin panelga kirish va chiqish
│       ├── reports.py           Statistika va Excel hisobotlar
│       └── broadcast.py         Reklama yuborish
│
├── services/                    Biznes logika
│   ├── statistics.py            Statistika hisoblash
│   ├── broadcast.py             Ommaviy xabar yuborish
│   └── excel/
│       ├── styles.py            Excel uslublari
│       ├── students_report.py   O'quvchilar ro'yxati
│       └── branches_report.py   Filiallar statistikasi
│
├── database/                    Ma'lumotlar bazasi (SQLite)
│   ├── connection.py            Ulanish, jadvallar, migratsiyalar
│   ├── users.py                 Foydalanuvchilar
│   ├── registrations.py         Arizalar
│   └── storage.py               aiogram FSM ombori (sessiyalar)
│
└── utils/                       Yordamchi funksiyalar
    ├── format.py                Telefon, ism, ariza raqami formatlash va tekshirish
    ├── telegram.py              Xabarni tahrirlash, uzun xabarni bo'lish
    └── time.py                  O'zbekiston vaqti

tests/                           Avtomatik testlar (pytest)
data/                            Ma'lumotlar bazasi fayli (bot.db)
```

## Matnlar va imlo

- Oʻzbekcha matnlar rasmiy lotin imlosida: **oʻ/gʻ** — `ʻ` (U+02BB), tutuq belgisi — `ʼ` (U+02BC). Foydalanuvchi qaysi apostrofni yozishidan qatʼi nazar (`'`, `‘`, `’`, `` ` ``), F.I.Sh. rasmiy koʻrinishga keltiriladi va har soʻz bosh harf bilan saqlanadi (`aliyev o'tkir` → `Aliyev Oʻtkir`).
- Telefon raqami har qanday shaklda qabul qilinadi (`90 123 45 67`, `+998 (90) 123-45-67`, `8 90 …`) va `+998XXXXXXXXX` koʻrinishida saqlanadi.

## Algoritmlar

- **Statistika va Excel:** barcha koʻrsatkichlar arizalar ustidan bitta oʻtishda hisoblanadi (O(N)); filiallar jadvali tayyor hisoblagichdan O(filiallar × ustunlar) da quriladi.
- **Reklama:** navbat + 8 ta parallel ishchi + umumiy tezlik cheklagich (25 xabar/soniya). Tarmoq kechikishi tezlikni pasaytirmaydi, Telegram chegarasi esa oshmaydi; hisobot alohida vazifada har 3 soniyada yangilanadi.
- **Parol** doimiy vaqtli taqqoslash (`hmac.compare_digest`) bilan tekshiriladi.

## Serverda ishlatish (Docker)

Bot Hetzner serverda `/home/registon/oylik-imtihon` papkasida `oylik-imtihon-bot` konteyneri sifatida ishlaydi (`restart: unless-stopped` — server qayta yonganda avtomatik ishga tushadi, Linux'da uvloop bilan).

```bash
cd /home/registon/oylik-imtihon
docker compose -p oylik-imtihon up -d --build   # yangilash / qayta yigʻish
docker logs -f oylik-imtihon-bot                 # loglar
docker compose -p oylik-imtihon restart          # qayta ishga tushirish
```

Baza `data/bot.db` konteynerdan tashqarida turadi va yangilashda saqlanib qoladi. `.env` faqat serverda (`chmod 600`), repoga qoʻshilmaydi.
