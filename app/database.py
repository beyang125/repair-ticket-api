"""Database setup: everything about the SQLite file lives here."""
import os
import sqlite3

# The database is one file. Tests can point to a different one.
DB_PATH = os.getenv("TICKETS_DB", "tickets.db")


def init_db():
    """Create the tickets table if it does not exist yet."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            device        TEXT NOT NULL,
            problem       TEXT NOT NULL,
            status        TEXT NOT NULL DEFAULT 'pending',
            created_at    TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


def get_db():
    """Open a connection for one request, then save and close it."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
