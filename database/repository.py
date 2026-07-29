import sqlite3
from pathlib import Path


class BibleRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    def _get_connection(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_tables(self) -> None:
        with self._get_connection() as connection:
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

    def save_chapter(
        self,
        book_id: int,
        book_name: str,
        chapter: int,
        verses: dict[int, str],
    ) -> None:
        rows = [
            (
                book_id,
                book_name,
                chapter,
                verse_number,
                verse_text,
            )
            for verse_number, verse_text in verses.items()
        ]

        with self._get_connection() as connection:
            connection.executemany(
                """
                INSERT INTO verses (
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(book_id, chapter, verse)
                DO UPDATE SET
                    book_name = excluded.book_name,
                    text = excluded.text
                """,
                rows,
            )
            connection.commit()

    def get_verse(
        self,
        book_id: int,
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
                WHERE book_id = ?
                  AND chapter = ?
                  AND verse = ?
                LIMIT 1
                """,
                (
                    book_id,
                    chapter,
                    verse,
                ),
            ).fetchone()

        return result
    
    def get_chapter(
        self,
        book_id: int,
        chapter: int,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                FROM verses
                WHERE book_id = ?
                  AND chapter = ?
                ORDER BY verse
                """,
                (
                    book_id,
                    chapter,
                ),
            ).fetchall()

        return results

    def count_verses(self) -> int:
        with self._get_connection() as connection:
            result = connection.execute(
                "SELECT COUNT(*) AS total FROM verses"
            ).fetchone()

        return int(result["total"])
    def get_verse_range(
        self,
        book_id: int,
        chapter: int,
        start_verse: int,
        end_verse: int,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                FROM verses
                WHERE book_id = ?
                  AND chapter = ?
                  AND verse BETWEEN ? AND ?
                ORDER BY verse
                """,
                (
                    book_id,
                    chapter,
                    start_verse,
                    end_verse,
                ),
            ).fetchall()

        return results
    def get_last_verse_number(
        self,
        book_id: int,
        chapter: int,
    ) -> int | None:
        query = """
            SELECT MAX(verse)
            FROM verses
            WHERE book_id = ?
            AND chapter = ?
        """

        with self._get_connection() as connection:
            result = connection.execute(
                query,
                (book_id, chapter),
            ).fetchone()

        if result is None or result[0] is None:
            return None

        return int(result[0])

    def chapter_exists(
            self,
            book_id: int,
            chapter: int,
        ) -> bool:
            query = """
                SELECT 1
                FROM verses
                WHERE book_id = ?
                AND chapter = ?
                LIMIT 1
            """

            with self._get_connection() as connection:
                result = connection.execute(
                    query,
                    (book_id, chapter),
                ).fetchone()

            return result is not None
    def search_verses(
        self,
        query: str,
        limit: int = 20,
    ) -> list[sqlite3.Row]:
        search_pattern = f"%{query.strip()}%"

        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                FROM verses
                WHERE text LIKE ?
                ORDER BY book_id, chapter, verse
                LIMIT ?
                """,
                (
                    search_pattern,
                    limit,
                ),
            ).fetchall()

        return results