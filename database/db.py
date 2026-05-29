"""
database/db.py
==============
SQLite-based search history, favorites, and weather cache.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            city        TEXT NOT NULL,
            country     TEXT,
            temp        REAL,
            description TEXT,
            searched_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            city    TEXT UNIQUE NOT NULL,
            country TEXT,
            added_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS weather_cache (
            city       TEXT PRIMARY KEY,
            data       TEXT,
            cached_at  TEXT
        )
    """)

    conn.commit()
    conn.close()


# ── Search History ────────────────────────────────────────────────────────────

def add_search(city, country, temp, description):
    conn = get_conn()
    conn.execute(
        "INSERT INTO search_history (city, country, temp, description) VALUES (?,?,?,?)",
        (city.title(), country, round(temp, 1), description)
    )
    conn.commit()
    conn.close()


def get_history(limit=20):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM search_history ORDER BY searched_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_history():
    conn = get_conn()
    conn.execute("DELETE FROM search_history")
    conn.commit()
    conn.close()


# ── Favorites ─────────────────────────────────────────────────────────────────

def add_favorite(city, country=""):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT OR IGNORE INTO favorites (city, country) VALUES (?,?)",
            (city.title(), country)
        )
        conn.commit()
        result = True
    except:
        result = False
    conn.close()
    return result


def remove_favorite(city):
    conn = get_conn()
    conn.execute("DELETE FROM favorites WHERE city=?", (city.title(),))
    conn.commit()
    conn.close()


def get_favorites():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM favorites ORDER BY city").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def is_favorite(city):
    conn = get_conn()
    row = conn.execute(
        "SELECT 1 FROM favorites WHERE city=?", (city.title(),)
    ).fetchone()
    conn.close()
    return row is not None


# ── Weather Cache (15-min TTL) ────────────────────────────────────────────────

def cache_weather(city, data):
    conn = get_conn()
    conn.execute(
        "INSERT OR REPLACE INTO weather_cache (city, data, cached_at) VALUES (?,?,?)",
        (city.lower(), json.dumps(data), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


def get_cached(city, ttl_minutes=15):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM weather_cache WHERE city=?", (city.lower(),)
    ).fetchone()
    conn.close()
    if not row:
        return None
    cached_at = datetime.fromisoformat(row["cached_at"])
    age = (datetime.now() - cached_at).total_seconds() / 60
    if age > ttl_minutes:
        return None
    return json.loads(row["data"])


# ── Stats ─────────────────────────────────────────────────────────────────────

def get_stats():
    conn = get_conn()
    total    = conn.execute("SELECT COUNT(*) FROM search_history").fetchone()[0]
    top_city = conn.execute(
        "SELECT city, COUNT(*) as cnt FROM search_history GROUP BY city ORDER BY cnt DESC LIMIT 1"
    ).fetchone()
    favs     = conn.execute("SELECT COUNT(*) FROM favorites").fetchone()[0]
    conn.close()
    return {
        "total_searches": total,
        "top_city":       dict(top_city) if top_city else None,
        "favorites":      favs,
    }


# Init on import
init_db()
