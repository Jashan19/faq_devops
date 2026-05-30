import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "faqs.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS faqs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            question   TEXT    NOT NULL,
            answer     TEXT    NOT NULL,
            category   TEXT    NOT NULL DEFAULT 'General',
            created_at TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)
    # Seed a few starter FAQs if table is empty
    if conn.execute("SELECT COUNT(*) FROM faqs").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
            [
                ("What is DevOps?",
                 "DevOps is a set of practices that combines software development and IT operations.",
                 "General"),
                ("What is Docker?",
                 "Docker is a platform for developing, shipping, and running applications in containers.",
                 "Tools"),
                ("What is GitHub Actions?",
                 "GitHub Actions is a CI/CD platform that automates build, test, and deployment workflows.",
                 "Tools"),
            ],
        )
    conn.commit()
    conn.close()


def get_db():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
