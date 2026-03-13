import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from web_mouse.models import BrowserEvent, SessionInfo

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    captcha_type TEXT NOT NULL,
    created_at TEXT NOT NULL,
    completed_at TEXT,
    captcha_solved INTEGER,
    event_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    timestamp REAL NOT NULL,
    page_timestamp REAL NOT NULL,
    x REAL,
    y REAL,
    page_x REAL,
    page_y REAL,
    button INTEGER,
    key TEXT,
    code TEXT,
    scroll_x REAL,
    scroll_y REAL,
    width INTEGER,
    height INTEGER,
    meta TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_events_session_id ON events(session_id);
"""


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.executescript(SCHEMA)
    conn.close()


def _get_conn(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def create_session(db_path: Path, captcha_type: str) -> str:
    session_id = uuid.uuid4().hex[:16]
    created_at = datetime.now(timezone.utc).isoformat()
    conn = _get_conn(db_path)
    try:
        conn.execute(
            "INSERT INTO sessions (id, captcha_type, created_at) VALUES (?, ?, ?)",
            (session_id, captcha_type, created_at),
        )
        conn.commit()
    finally:
        conn.close()
    return session_id


def insert_events(db_path: Path, session_id: str, events: list[BrowserEvent]) -> int:
    if not events:
        return 0
    conn = _get_conn(db_path)
    try:
        rows = [
            (
                session_id,
                e.event_type,
                e.timestamp,
                e.page_timestamp,
                e.x,
                e.y,
                e.page_x,
                e.page_y,
                e.button,
                e.key,
                e.code,
                e.scroll_x,
                e.scroll_y,
                e.width,
                e.height,
                json.dumps(e.meta) if e.meta else None,
            )
            for e in events
        ]
        conn.executemany(
            """INSERT INTO events
            (session_id, event_type, timestamp, page_timestamp, x, y, page_x, page_y,
             button, key, code, scroll_x, scroll_y, width, height, meta)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            rows,
        )
        conn.execute(
            "UPDATE sessions SET event_count = event_count + ? WHERE id = ?",
            (len(events), session_id),
        )
        conn.commit()
        return len(events)
    finally:
        conn.close()


def complete_session(db_path: Path, session_id: str, captcha_solved: bool) -> bool:
    completed_at = datetime.now(timezone.utc).isoformat()
    conn = _get_conn(db_path)
    try:
        cursor = conn.execute(
            "UPDATE sessions SET completed_at = ?, captcha_solved = ? WHERE id = ?",
            (completed_at, int(captcha_solved), session_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def list_sessions(db_path: Path) -> list[SessionInfo]:
    conn = _get_conn(db_path)
    try:
        rows = conn.execute(
            "SELECT id, captcha_type, created_at, completed_at, captcha_solved, event_count "
            "FROM sessions ORDER BY created_at DESC"
        ).fetchall()
        return [
            SessionInfo(
                id=r["id"],
                captcha_type=r["captcha_type"],
                created_at=r["created_at"],
                completed_at=r["completed_at"],
                captcha_solved=bool(r["captcha_solved"]) if r["captcha_solved"] is not None else None,
                event_count=r["event_count"],
            )
            for r in rows
        ]
    finally:
        conn.close()


def get_session(db_path: Path, session_id: str) -> SessionInfo | None:
    conn = _get_conn(db_path)
    try:
        r = conn.execute(
            "SELECT id, captcha_type, created_at, completed_at, captcha_solved, event_count "
            "FROM sessions WHERE id = ?",
            (session_id,),
        ).fetchone()
        if r is None:
            return None
        return SessionInfo(
            id=r["id"],
            captcha_type=r["captcha_type"],
            created_at=r["created_at"],
            completed_at=r["completed_at"],
            captcha_solved=bool(r["captcha_solved"]) if r["captcha_solved"] is not None else None,
            event_count=r["event_count"],
        )
    finally:
        conn.close()


def export_session(db_path: Path, session_id: str) -> dict | None:
    session = get_session(db_path, session_id)
    if session is None:
        return None
    conn = _get_conn(db_path)
    try:
        rows = conn.execute(
            "SELECT event_type, timestamp, page_timestamp, x, y, page_x, page_y, "
            "button, key, code, scroll_x, scroll_y, width, height, meta "
            "FROM events WHERE session_id = ? ORDER BY timestamp",
            (session_id,),
        ).fetchall()
        events = []
        for r in rows:
            event = {
                "event_type": r["event_type"],
                "timestamp": r["timestamp"],
                "page_timestamp": r["page_timestamp"],
                "x": r["x"],
                "y": r["y"],
                "page_x": r["page_x"],
                "page_y": r["page_y"],
                "button": r["button"],
                "key": r["key"],
                "code": r["code"],
                "scroll_x": r["scroll_x"],
                "scroll_y": r["scroll_y"],
                "width": r["width"],
                "height": r["height"],
                "meta": json.loads(r["meta"]) if r["meta"] else None,
            }
            events.append(event)
        return {
            "session": session.model_dump(),
            "events": events,
        }
    finally:
        conn.close()
