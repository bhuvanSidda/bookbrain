import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookbrain.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            title TEXT,
            summary TEXT,
            tags TEXT,
            note TEXT,
            saved_at TEXT NOT NULL
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS bookmarks_fts USING fts5(
            title, summary, tags, note,
            content=bookmarks, content_rowid=id
        );

        CREATE TRIGGER IF NOT EXISTS bookmarks_ai AFTER INSERT ON bookmarks BEGIN
            INSERT INTO bookmarks_fts(rowid, title, summary, tags, note)
            VALUES (new.id, new.title, new.summary, new.tags, new.note);
        END;

        CREATE TRIGGER IF NOT EXISTS bookmarks_ad AFTER DELETE ON bookmarks BEGIN
            INSERT INTO bookmarks_fts(bookmarks_fts, rowid, title, summary, tags, note)
            VALUES ('delete', old.id, old.title, old.summary, old.tags, old.note);
        END;

        CREATE TRIGGER IF NOT EXISTS bookmarks_au AFTER UPDATE ON bookmarks BEGIN
            INSERT INTO bookmarks_fts(bookmarks_fts, rowid, title, summary, tags, note)
            VALUES ('delete', old.id, old.title, old.summary, old.tags, old.note);
            INSERT INTO bookmarks_fts(rowid, title, summary, tags, note)
            VALUES (new.id, new.title, new.summary, new.tags, new.note);
        END;
    """)
    conn.close()


def save_bookmark(url, title, summary, tags, note=None):
    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO bookmarks (url, title, summary, tags, note, saved_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (url, title, summary, tags, note, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def search_bookmarks(query):
    conn = get_db()
    rows = conn.execute(
        "SELECT b.* FROM bookmarks b "
        "JOIN bookmarks_fts f ON b.id = f.rowid "
        "WHERE bookmarks_fts MATCH ? ORDER BY rank",
        (query,),
    ).fetchall()
    conn.close()
    return rows


def list_all():
    conn = get_db()
    rows = conn.execute("SELECT * FROM bookmarks ORDER BY saved_at DESC").fetchall()
    conn.close()
    return rows


def by_tag(tag):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM bookmarks WHERE tags LIKE ? ORDER BY saved_at DESC",
        ("%{}%".format(tag),),
    ).fetchall()
    conn.close()
    return rows


def recent(n=10):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM bookmarks ORDER BY saved_at DESC LIMIT ?", (n,)
    ).fetchall()
    conn.close()
    return rows


def get_by_id(bookmark_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)
    ).fetchone()
    conn.close()
    return row


def delete_bookmark(bookmark_id):
    conn = get_db()
    conn.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))
    conn.commit()
    conn.close()


init_db()
