"""Quote jobs and the request log, in one SQLite file (backend/data/quotes.sqlite).

Every request is kept: its kind (link or upload), the link or the upload's description fingerprint, when it came
and how it ended, so we can see later whether people send the same links (the user, 16 Dec 2026: "we need to see
if users are sending same links at all"), before any caching is built.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import threading

DATA = Path(__file__).resolve().parents[1] / "data"
DB = DATA / "quotes.sqlite"
_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS quotes (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,              -- link | upload
    url TEXT,                        -- the link as sent
    listing TEXT,                    -- site and listing number (myhome:26768439, ss:35499335) or upload:<fingerprint>
    photos INTEGER,                  -- photos uploaded
    status TEXT NOT NULL,            -- queued | reading | pricing | done | failed
    error TEXT,
    result TEXT,                     -- the quote as JSON
    created TEXT NOT NULL,
    finished TEXT
);
CREATE INDEX IF NOT EXISTS quotes_listing ON quotes (listing);
"""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path=None):
    path = Path(path or DB)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


class Store:
    def __init__(self, path=None):
        self.db = connect(path)
        with _lock, self.db:  # jobs that were running when the server stopped never finish
            self.db.execute("UPDATE quotes SET status='failed', error='the server restarted', finished=? "
                            "WHERE status NOT IN ('done', 'failed')", (now(),))

    def add(self, id, kind, url=None, listing=None, photos=None):
        with _lock, self.db:
            self.db.execute("INSERT INTO quotes (id, kind, url, listing, photos, status, created) "
                            "VALUES (?, ?, ?, ?, ?, 'queued', ?)", (id, kind, url, listing, photos, now()))

    def step(self, id, status):
        with _lock, self.db:
            self.db.execute("UPDATE quotes SET status=? WHERE id=?", (status, id))

    def finish(self, id, result=None, error=None):
        with _lock, self.db:
            self.db.execute("UPDATE quotes SET status=?, result=?, error=?, finished=? WHERE id=?",
                            ("failed" if error else "done", json.dumps(result, ensure_ascii=False, default=str)
                             if result is not None else None, error, now(), id))

    def get(self, id):
        with _lock:
            row = self.db.execute("SELECT * FROM quotes WHERE id=?", (id,)).fetchone()
        if not row:
            return None
        out = dict(row)
        out["result"] = json.loads(out["result"]) if out["result"] else None
        return out

    def repeats(self):
        """How often the same listing was asked for: [(listing, times, first, last)], most asked first."""
        with _lock:
            rows = self.db.execute("SELECT listing, COUNT(*) n, MIN(created), MAX(created) FROM quotes "
                                   "GROUP BY listing HAVING n > 1 ORDER BY n DESC").fetchall()
        return [tuple(r) for r in rows]
