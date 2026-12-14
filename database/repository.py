import json
import sqlite3
from contextlib import closing
from pathlib import Path
import re
import simplemma
from functools import lru_cache
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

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

def build_search_text(text: str) -> str:
    words = tokenize(text)

    lemmas = [
        get_lemma(word)
        for word in words
    ]

    return " ".join(lemmas)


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

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    book_id INTEGER NOT NULL,
                    chapter INTEGER NOT NULL,
                    verse INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, book_id, chapter, verse)
                )
                """
            )

            connection.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS verse_search
                USING fts5(
                    lemma_text,
                    tokenize='unicode61'
                )
                """
            )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    book_id INTEGER NOT NULL,
                    chapter INTEGER NOT NULL,
                    verse INTEGER NOT NULL,
                    note TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, book_id, chapter, verse)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS daily_subscriptions (
                    user_id INTEGER PRIMARY KEY,
                    hour INTEGER NOT NULL DEFAULT 9,
                    minute INTEGER NOT NULL DEFAULT 0,
                    enabled INTEGER NOT NULL DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Եթե table-ը ստեղծվել է հին տարբերակով,
            # ավտոմատ ավելացնում ենք նոր column-ները։
            columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(daily_subscriptions)"
                ).fetchall()
            }

            if "hour" not in columns:
                connection.execute(
                    """
                    ALTER TABLE daily_subscriptions
                    ADD COLUMN hour INTEGER NOT NULL DEFAULT 9
                    """
                )

            if "minute" not in columns:
                connection.execute(
                    """
                    ALTER TABLE daily_subscriptions
                    ADD COLUMN minute INTEGER NOT NULL DEFAULT 0
                    """
                )

            if "enabled" not in columns:
                connection.execute(
                    """
                    ALTER TABLE daily_subscriptions
                    ADD COLUMN enabled INTEGER NOT NULL DEFAULT 1
                    """
                )

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS reading_plan_progress (
                    user_id INTEGER NOT NULL,
                    plan_id TEXT NOT NULL,
                    current_day INTEGER NOT NULL DEFAULT 1,
                    completed_days INTEGER NOT NULL DEFAULT 0,
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, plan_id)
                )
                """
            ) 

            columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(reading_plan_progress)"
                ).fetchall()
            }

            if "reminder_enabled" not in columns:
                connection.execute(
                    """
                    ALTER TABLE reading_plan_progress
                    ADD COLUMN reminder_enabled INTEGER NOT NULL DEFAULT 0
                    """
                )

            if "reminder_hour" not in columns:
                connection.execute(
                    """
                    ALTER TABLE reading_plan_progress
                    ADD COLUMN reminder_hour INTEGER
                    """
                )

            if "reminder_minute" not in columns:
                connection.execute(
                    """
                    ALTER TABLE reading_plan_progress
                    ADD COLUMN reminder_minute INTEGER
                    """
                )

            if "last_reminder_date" not in columns:
                connection.execute(
                    """
                    ALTER TABLE reading_plan_progress
                    ADD COLUMN last_reminder_date TEXT
                    """
                )

            columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(reading_plan_progress)"
                ).fetchall()
            }

            if "is_active" not in columns:
                connection.execute(
                    """
                    ALTER TABLE reading_plan_progress
                    ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
                    """
                )  

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS reading_streaks (
                    user_id INTEGER PRIMARY KEY,
                    current_streak INTEGER NOT NULL DEFAULT 0,
                    best_streak INTEGER NOT NULL DEFAULT 0,
                    last_read_date TEXT
                )
                """
            ) 
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chapter_views (
                    chat_id INTEGER NOT NULL,
                    message_id INTEGER NOT NULL,
                    view TEXT NOT NULL,
                    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (chat_id, message_id)
                )
                """
            )
            connection.commit()

    def get_chapter_view(self, chat_id: int, message_id: int) -> dict | None:
        with closing(self._get_connection()) as connection:
            row = connection.execute(
                "SELECT view FROM chapter_views WHERE chat_id = ? AND message_id = ?",
                (chat_id, message_id),
            ).fetchone()
        return json.loads(row["view"]) if row else None

    def save_chapter_view(
        self,
        chat_id: int,
        message_id: int,
        view: dict,
        previous_message_id: int | None = None,
    ) -> None:
        with closing(self._get_connection()) as connection, connection:
            connection.execute(
                "DELETE FROM chapter_views WHERE updated_at < datetime('now', '-7 days')"
            )
            if previous_message_id is not None and previous_message_id != message_id:
                connection.execute(
                    "DELETE FROM chapter_views WHERE chat_id = ? AND message_id = ?",
                    (chat_id, previous_message_id),
                )
            connection.execute(
                """
                INSERT INTO chapter_views (chat_id, message_id, view)
                VALUES (?, ?, ?)
                ON CONFLICT(chat_id, message_id) DO UPDATE SET
                    view = excluded.view,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (chat_id, message_id, json.dumps(view)),
            )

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

        query_lemmas = list(
            dict.fromkeys(
                get_lemma(word)
                for word in query_words
            )
        )

        match_query = " AND ".join(
            f'"{lemma}"'
            for lemma in query_lemmas
        )

        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    verses.book_id,
                    verses.book_name,
                    verses.chapter,
                    verses.verse,
                    verses.text
                FROM verse_search
                JOIN verses
                    ON verses.id = verse_search.rowid
                WHERE verse_search MATCH ?
                ORDER BY
                    verses.book_id,
                    verses.chapter,
                    verses.verse
                LIMIT ?
                OFFSET ?
                """,
                (
                    match_query,
                    limit,
                    offset,
                ),
            ).fetchall()

        return results
    
    def add_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO favorites (
                    user_id,
                    book_id,
                    chapter,
                    verse
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0


    def remove_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM favorites
                WHERE user_id = ?
                AND book_id = ?
                AND chapter = ?
                AND verse = ?
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0


    def is_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        with self._get_connection() as connection:
            result = connection.execute(
                """
                SELECT 1
                FROM favorites
                WHERE user_id = ?
                AND book_id = ?
                AND chapter = ?
                AND verse = ?
                LIMIT 1
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                ),
            ).fetchone()

        return result is not None


    def get_favorites(
        self,
        user_id: int,
        limit: int = 10,
        offset: int = 0,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    verses.book_id,
                    verses.book_name,
                    verses.chapter,
                    verses.verse,
                    verses.text
                FROM favorites
                JOIN verses
                    ON verses.book_id = favorites.book_id
                AND verses.chapter = favorites.chapter
                AND verses.verse = favorites.verse
                WHERE favorites.user_id = ?
                ORDER BY favorites.id DESC
                LIMIT ?
                OFFSET ?
                """,
                (
                    user_id,
                    limit,
                    offset,
                ),
            ).fetchall()

        return results

    def rebuild_search_index(self) -> None:
        with self._get_connection() as connection:
            verses = connection.execute(
                """
                SELECT
                    id,
                    text
                FROM verses
                ORDER BY id
                """
            ).fetchall()

            connection.execute(
                "DELETE FROM verse_search"
            )

            search_rows = [
                (
                    row["id"],
                    build_search_text(row["text"]),
                )
                for row in verses
            ]

            connection.executemany(
                """
                INSERT INTO verse_search (
                    rowid,
                    lemma_text
                )
                VALUES (?, ?)
                """,
                search_rows,
            )

        connection.commit()   

    def ensure_search_index(self) -> None:
        with self._get_connection() as connection:
            verses_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM verses
                """
            ).fetchone()[0]

            index_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM verse_search
                """
            ).fetchone()[0]

        if verses_count != index_count:
            print("🔎 Search index-ը կառուցվում է...")

            self.rebuild_search_index()

            print(
                f"✅ Search index-ը պատրաստ է։ "
                f"{verses_count} համար ինդեքսավորվեց։"
            )         
    def save_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
        note: str,
    ) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                INSERT INTO notes (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                    note
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(
                    user_id,
                    book_id,
                    chapter,
                    verse
                )
                DO UPDATE SET
                    note = excluded.note,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                    note,
                ),
            )

        connection.commit()

    def get_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> str | None:
        with self._get_connection() as connection:
            result = connection.execute(
                """
                SELECT note
                FROM notes
                WHERE user_id = ?
                AND book_id = ?
                AND chapter = ?
                AND verse = ?
                LIMIT 1
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                ),
            ).fetchone()

        if result is None:
            return None

        return result["note"]
    
    def delete_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM notes
                WHERE user_id = ?
                  AND book_id = ?
                  AND chapter = ?
                  AND verse = ?
                """,
                (
                    user_id,
                    book_id,
                    chapter,
                    verse,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0

    def get_notes(
        self,
        user_id: int,
        limit: int = 10,
        offset: int = 0,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            results = connection.execute(
                """
                SELECT
                    notes.book_id,
                    verses.book_name,
                    notes.chapter,
                    notes.verse,
                    notes.note,
                    notes.updated_at
                FROM notes
                JOIN verses
                    ON verses.book_id = notes.book_id
                AND verses.chapter = notes.chapter
                AND verses.verse = notes.verse
                WHERE notes.user_id = ?
                ORDER BY notes.updated_at DESC
                LIMIT ?
                OFFSET ?
                """,
                (
                    user_id,
                    limit,
                    offset,
                ),
            ).fetchall()

        return results

    def get_verse_by_offset(
        self,
        offset: int,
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
                ORDER BY book_id, chapter, verse
                LIMIT 1
                OFFSET ?
                """,
                (offset,),
            ).fetchone()

        return result  

    def subscribe_daily(
        self,
        user_id: int,
    ) -> bool:
        with self._get_connection() as connection:
            existing = connection.execute(
                """
                SELECT enabled
                FROM daily_subscriptions
                WHERE user_id = ?
                LIMIT 1
                """,
                (user_id,),
            ).fetchone()

            if existing is None:
                connection.execute(
                    """
                    INSERT INTO daily_subscriptions (
                        user_id,
                        hour,
                        minute,
                        enabled
                    )
                    VALUES (?, 9, 0, 1)
                    """,
                    (user_id,),
                )

                connection.commit()
                return True

            if existing["enabled"] == 1:
                return False

            connection.execute(
                """
                UPDATE daily_subscriptions
                SET enabled = 1
                WHERE user_id = ?
                """,
                (user_id,),
            )

            connection.commit()

        return True


    def unsubscribe_daily(
        self,
        user_id: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE daily_subscriptions
                SET enabled = 0
                WHERE user_id = ?
                AND enabled = 1
                """,
                (user_id,),
            )

            connection.commit()

        return cursor.rowcount > 0


    def set_daily_time(
        self,
        user_id: int,
        hour: int,
        minute: int,
    ) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                INSERT INTO daily_subscriptions (
                    user_id,
                    hour,
                    minute,
                    enabled
                )
                VALUES (?, ?, ?, 1)

                ON CONFLICT(user_id)
                DO UPDATE SET
                    hour = excluded.hour,
                    minute = excluded.minute,
                    enabled = 1
                """,
                (
                    user_id,
                    hour,
                    minute,
                ),
            )

            connection.commit()

    def get_daily_time(
        self,
        user_id: int,
    ) -> tuple[int, int] | None:
        with self._get_connection() as connection:
            result = connection.execute(
                """
                SELECT
                    hour,
                    minute
                FROM daily_subscriptions
                WHERE user_id = ?
                LIMIT 1
                """,
                (user_id,),
            ).fetchone()

        if result is None:
            return None

        return (
            int(result["hour"]),
            int(result["minute"]),
        )


    def get_daily_subscribers_for_time(
        self,
        hour: int,
        minute: int,
    ) -> list[int]:
        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT user_id
                FROM daily_subscriptions
                WHERE enabled = 1
                AND hour = ?
                AND minute = ?
                """,
                (
                    hour,
                    minute,
                ),
            ).fetchall()

        return [
            int(row["user_id"])
            for row in rows
        ]
    def ensure_daily_subscription(
        self,
        user_id: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO daily_subscriptions (
                    user_id,
                    hour,
                    minute,
                    enabled
                )
                VALUES (?, 9, 0, 1)
                """,
                (user_id,),
            )

            connection.commit()

        return cursor.rowcount > 0
    def start_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO reading_plan_progress (
                    user_id,
                    plan_id,
                    current_day,
                    completed_days
                )
                VALUES (?, ?, 1, 0)
                """,
                (
                    user_id,
                    plan_id,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0


    def get_reading_plan_progress(
        self,
        user_id: int,
        plan_id: str,
    ) -> sqlite3.Row | None:
        with self._get_connection() as connection:
            result = connection.execute(
                """
                SELECT
                    current_day,
                    completed_days,
                    is_active,
                    reminder_enabled,
                    reminder_hour,
                    reminder_minute,
                    last_reminder_date,
                    started_at,
                    updated_at
                FROM reading_plan_progress
                WHERE user_id = ?
                AND plan_id = ?
                LIMIT 1
                """,
                (
                    user_id,
                    plan_id,
                ),
            ).fetchone()

        return result


    def complete_reading_plan_day(
        self,
        user_id: int,
        plan_id: str,
        expected_day: int,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    current_day = current_day + 1,
                    completed_days = completed_days + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                AND current_day = ?
                """,
                (
                    user_id,
                    plan_id,
                    expected_day,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0

    def pause_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    is_active = 0,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                AND is_active = 1
                """,
                (user_id, plan_id),
            )

            connection.commit()

        return cursor.rowcount > 0


    def resume_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    is_active = 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                AND is_active = 0
                """,
                (user_id, plan_id),
            )

            connection.commit()

        return cursor.rowcount > 0


    def restart_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    current_day = 1,
                    completed_days = 0,
                    is_active = 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                """,
                (user_id, plan_id),
            )

            connection.commit()

        return cursor.rowcount > 0

    def set_reading_plan_reminder(
        self,
        user_id: int,
        plan_id: str,
        hour: int,
        minute: int,
    ) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    reminder_enabled = 1,
                    reminder_hour = ?,
                    reminder_minute = ?,
                    last_reminder_date = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                """,
                (
                    hour,
                    minute,
                    user_id,
                    plan_id,
                ),
            )

            connection.commit()


    def disable_reading_plan_reminder(
        self,
        user_id: int,
        plan_id: str,
    ) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                UPDATE reading_plan_progress
                SET
                    reminder_enabled = 0,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                AND plan_id = ?
                """,
                (
                    user_id,
                    plan_id,
                ),
            )

            connection.commit()


    def get_reading_plan_reminders_for_time(
        self,
        hour: int,
        minute: int,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    user_id,
                    plan_id,
                    current_day,
                    last_reminder_date
                FROM reading_plan_progress
                WHERE reminder_enabled = 1
                AND is_active = 1
                AND reminder_hour = ?
                AND reminder_minute = ?
                """,
                (
                    hour,
                    minute,
                ),
            ).fetchall()

        return rows


    def mark_reading_plan_reminder_sent(
        self,
        user_id: int,
        plan_id: str,
        reminder_date: str,
    ) -> None:
        with self._get_connection() as connection:
            connection.execute(
                """
                UPDATE reading_plan_progress
                SET last_reminder_date = ?
                WHERE user_id = ?
                AND plan_id = ?
                """,
                (
                    reminder_date,
                    user_id,
                    plan_id,
                ),
            )

            connection.commit()

    def get_started_reading_plans(
        self,
        user_id: int,
    ) -> list[sqlite3.Row]:
        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    plan_id,
                    current_day,
                    completed_days,
                    is_active,
                    reminder_enabled,
                    reminder_hour,
                    reminder_minute,
                    started_at,
                    updated_at
                FROM reading_plan_progress
                WHERE user_id = ?
                ORDER BY updated_at DESC
                """,
                (user_id,),
            ).fetchall()

        return rows        

    def record_reading_streak(
        self,
        user_id: int,
    ) -> None:
        today = datetime.now(
            ZoneInfo("Asia/Yerevan")
        ).date()

        yesterday = today - timedelta(days=1)

        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT
                    current_streak,
                    best_streak,
                    last_read_date
                FROM reading_streaks
                WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()

            if row is None:
                connection.execute(
                    """
                    INSERT INTO reading_streaks (
                        user_id,
                        current_streak,
                        best_streak,
                        last_read_date
                    )
                    VALUES (?, 1, 1, ?)
                    """,
                    (
                        user_id,
                        today.isoformat(),
                    ),
                )

                connection.commit()
                return

            current_streak = row["current_streak"]
            best_streak = row["best_streak"]
            last_read_date = row["last_read_date"]

            if last_read_date == today.isoformat():
                return

            if last_read_date == yesterday.isoformat():
                current_streak += 1
            else:
                current_streak = 1

            best_streak = max(
                best_streak,
                current_streak,
            )

            connection.execute(
                """
                UPDATE reading_streaks
                SET
                    current_streak = ?,
                    best_streak = ?,
                    last_read_date = ?
                WHERE user_id = ?
                """,
                (
                    current_streak,
                    best_streak,
                    today.isoformat(),
                    user_id,
                ),
            )

            connection.commit()


    def get_reading_streak(
        self,
        user_id: int,
    ) -> dict:
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT
                    current_streak,
                    best_streak,
                    last_read_date
                FROM reading_streaks
                WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()

        if row is None:
            return {
                "current_streak": 0,
                "best_streak": 0,
                "last_read_date": None,
            }

        return {
            "current_streak": row["current_streak"],
            "best_streak": row["best_streak"],
            "last_read_date": row["last_read_date"],
        }
            
        
