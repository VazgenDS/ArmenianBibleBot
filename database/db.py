import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "bible.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def create_tables():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS verses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                book_name TEXT NOT NULL,
                chapter INTEGER NOT NULL,
                verse INTEGER NOT NULL,
                text TEXT NOT NULL,
                UNIQUE(book_id, chapter, verse)
            )
            """
        )

        connection.commit()


def save_verse(
    book_id: int,
    book_name: str,
    chapter: int,
    verse: int,
    text: str,
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO verses (
                book_id,
                book_name,
                chapter,
                verse,
                text
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                book_id,
                book_name,
                chapter,
                verse,
                text,
            ),
        )

        connection.commit()


def get_verse(
    book_id: int,
    chapter: int,
    verse: int,
):
    with get_connection() as connection:
        result = connection.execute(
            """
            SELECT *
            FROM verses
            WHERE book_id = ?
              AND chapter = ?
              AND verse = ?
            """,
            (
                book_id,
                chapter,
                verse,
            ),
        ).fetchone()

    return result