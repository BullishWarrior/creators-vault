"""Lead storage (SQLite) and shared helpers."""
import json
import re
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY,
  source_id TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  niche TEXT NOT NULL,
  email TEXT DEFAULT '', phone TEXT DEFAULT '',
  street TEXT DEFAULT '', city TEXT DEFAULT '', country TEXT DEFAULT '',
  hours TEXT DEFAULT '',
  slug TEXT DEFAULT '',
  status TEXT NOT NULL DEFAULT 'new',
  subject TEXT DEFAULT '', body TEXT DEFAULT '',
  sent_at REAL, followup_at REAL,
  checked INTEGER NOT NULL DEFAULT 0,  -- 1 = searched the web and found no site
  why TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS suppressed (email TEXT PRIMARY KEY, at REAL);
"""


def connect(path=None):
    path = Path(path or ROOT / "data" / "leads.db")
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    have = {r["name"] for r in db.execute("PRAGMA table_info(leads)")}
    for col, kind in (("checked", "INTEGER NOT NULL DEFAULT 0"), ("why", "TEXT DEFAULT ''")):
        if col not in have:
            db.execute(f"ALTER TABLE leads ADD COLUMN {col} {kind}")
    return db


def load_config():
    path = ROOT / "config.json"
    if not path.exists():
        raise SystemExit("No config.json yet. Copy config.example.json to config.json and fill it in.")
    defaults = json.loads((ROOT / "config.example.json").read_text())
    return {**defaults, **json.loads(path.read_text())}


def clean_email(value):
    """Return one valid lowercase address, or ''."""
    value = (value or "").split(";")[0].strip().lower()
    return value if EMAIL_RE.fullmatch(value) else ""


def add_lead(db, lead):
    """Insert a lead. Returns True if it was not already known."""
    cols = ["source_id", "name", "niche", "email", "phone", "street", "city", "country", "hours"]
    cur = db.execute(
        f"INSERT OR IGNORE INTO leads ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
        [lead.get(c) or "" for c in cols],
    )
    return cur.rowcount == 1


def suppress(db, email):
    if email:
        db.execute("INSERT OR IGNORE INTO suppressed VALUES (?,?)", (email.lower(), time.time()))
