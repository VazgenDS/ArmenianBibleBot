import sqlite3
from pathlib import Path
import re
import simplemma
from functools import lru_cache

STOP_WORDS = {
    "է",
    "եմ",
    "ես",
    "ենք",
    "եք",
    "են",
    "էի",
    "էիր",
    "էր",
    "էինք",
    "էիք",
    "էին",
    "և",
    "ու",
    "որ",
    "թե",
    "եթե",
    "բայց",
    "իսկ",
    "էլ",
}


def tokenize(text: str) -> list[str]:
    return re.findall(
        r"[^\W\d_]+",
        text.lower(),
        flags=re.UNICODE,
    )


def normalize_for_search(word: str) -> str:
    word = word.lower()

    # եւ → և
    word = word.replace("եւ", "և")

    # Դասական երկհնչյուններ → նոր ուղղագրություն
    word = word.replace("ոյ", "ույ")
    word = word.replace("եա", "յա")
    word = word.replace("իւ", "յու")
    word = word.replace("եօ", "յո")

    # Յիսուս → Հիսուս, Յովհաննէս → Հովհաննես
    if word.startswith("յ") and len(word) > 1:
        word = "հ" + word[1:]

    # Աստուած → Աստված
    # նուէր → նվեր
    word = re.sub(
        r"ու(?=[աեէիոօ])",
        "վ",
        word,
    )

    # հաւատ → հավատ
    # աւետարան → ավետարան
    word = re.sub(
        r"(?<=[աեի])ւ",
        "վ",
        word,
    )

    # սէր → սեր
    # մէջ → մեջ
    if len(word) > 1:
        word = word[0] + word[1:].replace("է", "ե")

    # աղօթք → աղոթք
    # մօտ → մոտ
    if len(word) > 1:
        word = word[0] + word[1:].replace("օ", "ո")

    return word


@lru_cache(maxsize=50000)
def get_lemma(word: str) -> str:
    normalized_word = normalize_for_search(word)

    return simplemma.lemmatize(
        normalized_word,
        lang="hy",
    )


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
        offset: int = 0,
    ) -> list[sqlite3.Row]:

        query_words = [
            word
            for word in tokenize(query)
            if normalize_for_search(word) not in STOP_WORDS
        ]
        
        if not query_words:
            return []

        query_lemmas = {
            get_lemma(word)
            for word in query_words
        }

        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    book_id,
                    book_name,
                    chapter,
                    verse,
                    text
                FROM verses
                ORDER BY book_id, chapter, verse
                """
            ).fetchall()

        results = []
        matched_count = 0

        for row in rows:
            verse_words = tokenize(row["text"])

            verse_lemmas = {
                get_lemma(word)
                for word in verse_words
            }

            # Բոլոր որոնված բառերը պետք է լինեն նույն համարում
            if not query_lemmas.issubset(verse_lemmas):
                continue

            if matched_count >= offset:
                results.append(row)

                if len(results) >= limit:
                    break

            matched_count += 1

        return results
        
        