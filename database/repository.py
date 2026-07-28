import sqlite3
from pathlib import Path


class BibleRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def _get_connection(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def get_verse(
        self,
        book_name: str,
        chapter: int,
        verse: int,
    ) -> sqlite3.Row | None:
        with self._get_connection() as connection:
            result = connection.execute(
                """
                SELECT
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                FROM verses
                WHERE LOWER(book_name) = LOWER(?)
                  AND chapter = ?
                  AND verse = ?
                LIMIT 1
                """,
                (
                    book_name,
                    chapter,
                    verse,
                ),
            ).fetchone()

        return result