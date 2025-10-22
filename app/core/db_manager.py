import sqlite3
import os
from datetime import datetime
import asyncio

DATABASE_FILE = "documents.db"
DB_FOLDER = "app/db" # Store DB in a subfolder to keep root clean

# Ensure the DB folder exists
os.makedirs(DB_FOLDER, exist_ok=True)
DATABASE_PATH = os.path.join(DB_FOLDER, DATABASE_FILE)

def init_db():
    """Initializes the SQLite database and creates the documents table if it doesn't exist."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_number TEXT,
                period TEXT,
                avg_balance REAL,
                status TEXT,
                confidence REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print(f"Database initialized successfully at {DATABASE_PATH}")
    except sqlite3.Error as e:
        print(f"Database error during initialization: {e}")
    finally:
        if conn:
            conn.close()

async def add_document_record(account_number: str | None, period: str | None, avg_balance: float | None, status: str | None, confidence: float | None):
    """Adds a new document record to the database."""
    def _add_record():
        conn = None
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO documents (account_number, period, avg_balance, status, confidence, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (account_number, period, avg_balance, status, confidence, datetime.now()))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Database error during add: {e}")
            return False
        finally:
            if conn:
                conn.close()
    await asyncio.to_thread(_add_record)

async def get_all_documents():
    """Retrieves all document records from the database."""
    def _get_records():
        conn = None
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row # Return rows as dict-like objects
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents ORDER BY timestamp DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Database error during retrieval: {e}")
            return []
        finally:
            if conn:
                conn.close()
    return await asyncio.to_thread(_get_records)

# Initialize DB when the module is imported if it doesn't exist
if not os.path.exists(DATABASE_PATH):
    init_db()