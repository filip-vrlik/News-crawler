# app/db.py
import os, sqlite3
from contextlib import contextmanager

DB_PATH = os.environ.get("DB_PATH", "/tmp/data.db")  # << change default to /tmp

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,
            title TEXT,
            source TEXT,
            published_at TEXT,
            summary TEXT,
            score REAL DEFAULT 0,
            countries TEXT
        )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_articles_published ON articles(published_at)")
        conn.commit()

def upsert_article(url, title, source, published_at, summary, score, countries):
    with get_conn() as conn:
        conn.execute("""
        INSERT INTO articles (url, title, source, published_at, summary, score, countries)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(url) DO UPDATE SET
          title=excluded.title,
          source=excluded.source,
          published_at=excluded.published_at,
          summary=excluded.summary,
          score=excluded.score,
          countries=excluded.countries
        """, (url, title, source, published_at, summary, score, ",".join(countries or [])))
        conn.commit()

def top_n(n=5, days=14):
    with get_conn() as conn:
        cur = conn.execute("""
        SELECT url, title, source, published_at, summary, score, countries
        FROM articles
        WHERE datetime(published_at) > datetime('now', ?)
        ORDER BY score DESC
        LIMIT ?
        """, (f'-{days} days', n))
        return [dict(r) for r in cur.fetchall()]
