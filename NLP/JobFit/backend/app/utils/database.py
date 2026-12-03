import sqlite3
from pathlib import Path
import os


BACKEND_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", str(BACKEND_DIR / "jobfit.db"))
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS candidate_profiles (
                id INTEGER PRIMARY KEY,
                profile_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)