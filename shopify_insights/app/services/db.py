import sqlite3
from contextlib import contextmanager

DB_PATH = 'shopify_insights.db'

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.commit()
        conn.close()

def init_db():
    with get_db() as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS brand_insights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            website_url TEXT,
            brand_name TEXT,
            insights_json TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS competitor_insights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand_id INTEGER,
            website_url TEXT,
            brand_name TEXT,
            insights_json TEXT,
            FOREIGN KEY(brand_id) REFERENCES brand_insights(id)
        )''')
