import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

from database import get_connection
from models import URLRequest
from utils import generate_short_code


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "original_url": row["original_url"],
        "short_code": row["short_code"],
        "clicks": row["clicks"],
        "created_at": row["created_at"],
        "last_accessed": row["last_accessed"],
    }


def get_all_urls() -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM urls ORDER BY created_at DESC")
        return [_row_to_dict(row) for row in cursor.fetchall()]


def get_url_by_id(url_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM urls WHERE id = ?", (url_id,))
        row = cursor.fetchone()
        return _row_to_dict(row) if row else None


def get_url_by_short_code(short_code: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM urls WHERE short_code = ?", (short_code,))
        row = cursor.fetchone()
        return _row_to_dict(row) if row else None


def get_click_history(url_id: int) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT substr(clicked_at, 1, 10) AS date, COUNT(*) AS clicks
            FROM click_events
            WHERE url_id = ?
            GROUP BY date
            ORDER BY date
            """,
            (url_id,),
        )
        return [{"date": row["date"], "clicks": row["clicks"]} for row in cursor.fetchall()]


def create_short_url(request: URLRequest, max_attempts: int = 10) -> Dict[str, Any]:
    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.cursor()
        for _ in range(max_attempts):
            candidate = generate_short_code()
            try:
                cursor.execute(
                    "INSERT INTO urls (original_url, short_code, clicks, created_at) VALUES (?, ?, ?, ?)",
                    (request.url, candidate, 0, created_at),
                )
                conn.commit()
                return {
                    "id": cursor.lastrowid,
                    "original_url": request.url,
                    "short_code": candidate,
                    "clicks": 0,
                    "created_at": created_at,
                    "last_accessed": None,
                }
            except sqlite3.IntegrityError:
                continue

    raise RuntimeError("Could not generate a unique short URL")


def register_redirect(short_code: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM urls WHERE short_code = ?", (short_code,))
        row = cursor.fetchone()
        if not row:
            return None

        url_id = row["id"]
        now = datetime.now(timezone.utc).isoformat()
        cursor.execute(
            "UPDATE urls SET clicks = clicks + 1, last_accessed = ? WHERE id = ?",
            (now, url_id),
        )
        cursor.execute(
            "INSERT INTO click_events (url_id, clicked_at) VALUES (?, ?)",
            (url_id, now),
        )
        conn.commit()
        cursor.execute("SELECT * FROM urls WHERE id = ?", (url_id,))
        updated = cursor.fetchone()
        return _row_to_dict(updated) if updated else None
