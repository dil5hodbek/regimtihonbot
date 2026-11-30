"""SQLite ulanishi, jadvallar sxemasi va migratsiyalar."""
import re
import sqlite3

from ..config import DB_PATH
from ..utils.format import normalize_apostrophes
from ..utils.time import month_title, now

_REGISTRATIONS_COLUMNS = """
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        exam_id     INTEGER NOT NULL REFERENCES exams(id),
        telegram_id INTEGER NOT NULL,
        username    TEXT,
        full_name   TEXT NOT NULL,
        phone       TEXT NOT NULL,
        region      TEXT NOT NULL,
        district    TEXT,
        branch      TEXT NOT NULL,
        subject     TEXT NOT NULL,
        exam_lang   TEXT NOT NULL,
        level       TEXT,
        created_at  TEXT NOT NULL,
        updated_at  TEXT NOT NULL,
        UNIQUE (telegram_id, exam_id)
"""
_COPY_COLUMNS = ("id, telegram_id, username, full_name, phone, region, district, branch, subject, exam_lang, "
                 "created_at, updated_at")


def ensure_current_exam(conn: sqlite3.Connection) -> int:
    """Faol (arxivlanmagan) imtihon boʻlmasa — joriy oy nomi bilan ochiq imtihon yaratadi. Faol imtihon id sini qaytaradi."""
    row = conn.execute("SELECT id FROM exams WHERE archived_at IS NULL ORDER BY id DESC LIMIT 1").fetchone()
    if row:
        return row[0]
    return conn.execute("INSERT INTO exams (title, is_open, created_at) VALUES (?, 1, ?)",
                        (month_title(), now())).lastrowid


def migrate_registrations_to_exams(conn: sqlite3.Connection) -> None:
    """Eski sxema (bitta foydalanuvchi — bitta ariza) → imtihonlar boʻyicha arizalar.

    Mavjud arizalar birinchi faol imtihonga oʻtkaziladi; ariza raqamlari (id) saqlanadi. Takroriy ishga tushirish xavfsiz.
    """
    cols = {row[1] for row in conn.execute("PRAGMA table_info(registrations)")}
    if not cols or "exam_id" in cols:
        return
    conn.execute("BEGIN")
    try:
        exam_id = ensure_current_exam(conn)
        conn.execute(f"CREATE TABLE registrations_new ({_REGISTRATIONS_COLUMNS})")
        conn.execute(f"INSERT INTO registrations_new ({_COPY_COLUMNS}, exam_id) "
                     f"SELECT {_COPY_COLUMNS}, ? FROM registrations", (exam_id,))
        conn.execute("DROP TABLE registrations")
        conn.execute("ALTER TABLE registrations_new RENAME TO registrations")
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;
        PRAGMA busy_timeout = 5000;
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            username    TEXT,
            lang        TEXT,
            first_seen  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS exams (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            is_open     INTEGER NOT NULL DEFAULT 1,
            created_at  TEXT NOT NULL,
            archived_at TEXT
        );
        CREATE TABLE IF NOT EXISTS sessions (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    """)
    migrate_registrations_to_exams(conn)
    conn.execute(f"CREATE TABLE IF NOT EXISTS registrations ({_REGISTRATIONS_COLUMNS})")
    ensure_current_exam(conn)

    # Eski nom formati "Oktabr 2026 (2)" → "Oktabr 2026 · 2-sinov"
    for exam_id, title in conn.execute("SELECT id, title FROM exams WHERE title LIKE '% (%)'").fetchall():
        if m := re.fullmatch(r"(.+) \((\d+)\)", title):
            conn.execute("UPDATE exams SET title = ? WHERE id = ?", (f"{m[1]} · {m[2]}-sinov", exam_id))

    # Eski bazalarga keyinroq qoʻshilgan ustunlarni qoʻshish
    if "level" not in {row[1] for row in conn.execute("PRAGMA table_info(registrations)")}:
        conn.execute("ALTER TABLE registrations ADD COLUMN level TEXT")  # savollar qiyinlik darajasi: A / B / C
    user_cols = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    for col in ("verified", "blocked"):
        if col not in user_cols:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col} INTEGER NOT NULL DEFAULT 0")

    conn.executescript("""
        CREATE INDEX IF NOT EXISTS idx_registrations_exam ON registrations(exam_id);
        CREATE INDEX IF NOT EXISTS idx_registrations_branch ON registrations(branch);
        CREATE INDEX IF NOT EXISTS idx_users_blocked ON users(blocked);
    """)

    # Botning oldingi (Node.js) versiyasidan qolgan, boshqa formatdagi sessiyalarni oʻchirish
    conn.execute("DELETE FROM sessions WHERE key NOT LIKE '%:%:%'")

    # Eski yozuvlardagi filial nomi va F.I.Sh.ni rasmiy imloga keltirish (oʻ/gʻ — «ʻ»); takroriy ishga tushirish xavfsiz
    conn.create_function("uz_norm", 1, normalize_apostrophes, deterministic=True)
    conn.execute("""UPDATE registrations SET branch = uz_norm(branch), full_name = uz_norm(full_name)
                    WHERE branch != uz_norm(branch) OR full_name != uz_norm(full_name)""")


DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Bot bitta jarayonda ishlaydi; soʻrovlar qisqa, shuning uchun bitta ulanish yetarli
db = sqlite3.connect(DB_PATH, check_same_thread=False, isolation_level=None)
db.row_factory = sqlite3.Row
init_schema(db)


def close() -> None:
    db.close()
