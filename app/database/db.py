
import sqlite3
from pathlib import Path


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "nova.db"

DB_VERSION = 3

DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    conn = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==========================================
# DATABASE SCHEMA
# ==========================================

SCHEMA = """

CREATE TABLE IF NOT EXISTS users (

    telegram_id INTEGER PRIMARY KEY,

    first_name TEXT,

    username TEXT,

    memory_enabled INTEGER NOT NULL DEFAULT 1,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);


CREATE TABLE IF NOT EXISTS settings (

    telegram_id INTEGER PRIMARY KEY,

    memory_enabled INTEGER NOT NULL DEFAULT 1,

    daily_checkins INTEGER NOT NULL DEFAULT 0,

    reply_style TEXT DEFAULT 'balanced',

    personality_mode TEXT DEFAULT 'nova',

    timezone TEXT,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS profiles (

    telegram_id INTEGER PRIMARY KEY,

    bio TEXT,

    occupation TEXT,

    education TEXT,

    location TEXT,

    favorite_topics TEXT,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS memories (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    category TEXT NOT NULL,

    content TEXT NOT NULL,

    importance TEXT DEFAULT 'medium',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS goals (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    title TEXT NOT NULL,

    description TEXT,

    status TEXT DEFAULT 'active',

    progress INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS life_events (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    title TEXT NOT NULL,

    notes TEXT,

    importance TEXT DEFAULT 'high',

    event_date DATE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS relationships (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    person_name TEXT NOT NULL,

    relationship TEXT,

    notes TEXT,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS chat_history (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    role TEXT NOT NULL,

    message TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS reports (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    telegram_id INTEGER NOT NULL,

    report_text TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS analytics (

    telegram_id INTEGER PRIMARY KEY,

    messages_sent INTEGER DEFAULT 0,

    memories_saved INTEGER DEFAULT 0,

    days_active INTEGER DEFAULT 0,

    last_message TIMESTAMP,

    FOREIGN KEY (telegram_id)
        REFERENCES users(telegram_id)
        ON DELETE CASCADE

);


-- ======================================
-- INDEXES
-- ======================================

CREATE INDEX IF NOT EXISTS idx_memories_user
ON memories(telegram_id);

CREATE INDEX IF NOT EXISTS idx_chat_user
ON chat_history(telegram_id);

CREATE INDEX IF NOT EXISTS idx_goals_user
ON goals(telegram_id);

CREATE INDEX IF NOT EXISTS idx_events_user
ON life_events(telegram_id);

CREATE INDEX IF NOT EXISTS idx_reports_user
ON reports(telegram_id);

CREATE INDEX IF NOT EXISTS idx_relationships_user
ON relationships(telegram_id);

CREATE INDEX IF NOT EXISTS idx_chat_created
ON chat_history(telegram_id, created_at);

PRAGMA user_version = 3;

"""


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

def init_db(reset=False):

    print("Initializing Nova V3 database...")

    if reset:

        print("Resetting existing database...")

        for suffix in ("", "-wal", "-shm"):

            file_path = Path(str(DB_PATH) + suffix)

            if file_path.exists():
                file_path.unlink()

        print("Old database removed.")

    conn = get_connection()

    try:

        conn.execute("PRAGMA journal_mode = WAL")

        conn.executescript(SCHEMA)

        # Validate foreign keys.
        violations = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:

            raise sqlite3.IntegrityError(
                f"Foreign key violations: {violations}"
            )

        conn.commit()

        print("Nova V3 database initialized successfully.")

        return True

    except Exception:

        conn.rollback()

        print("Database initialization failed.")

        raise

    finally:

        conn.close()


# ==========================================
# DATABASE STATUS
# ==========================================

def check_database():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = [row["name"] for row in cursor.fetchall()]

        print("\n========== NOVA DATABASE ==========")

        print("Database:", DB_PATH)
        print("Version:", conn.execute(
            "PRAGMA user_version"
        ).fetchone()[0])

        for table in tables:

            count = conn.execute(
                f"SELECT COUNT(*) FROM [{table}]"
            ).fetchone()[0]

            print(f"{table}: {count} records")

        print("===================================\n")

        return tables

    finally:

        conn.close()
