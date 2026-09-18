from database.repository import BibleRepository
from services.book_names import get_book_id
from datetime import datetime
from zoneinfo import ZoneInfo


class BibleService:
    def __init__(self, repository: BibleRepository) -> None:
        self.repository = repository

    def get_verse_text(
        self,
        book_name: str,
        chapter: int,
        verse: int,
    ) -> str | None:
        book_id = get_book_id(book_name)

        if book_id is None:
            return None

        result = self.repository.get_verse(
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

        if result is None:
            return None

        return result["text"]

    def get_chapter(
        self,
        book_name: str,
        chapter: int,
    ) -> list[dict]:
        book_id = get_book_id(book_name)

        if book_id is None:
            return []

        rows = self.repository.get_chapter(
            book_id=book_id,
            chapter=chapter,
        )

        return [
            {
                "verse": row["verse"],
                "text": row["text"],
            }
            for row in rows
        ]
    def get_verse_range(
        self,
        book_name: str,
        chapter: int,
        start_verse: int,
        end_verse: int,
    ) -> list[dict]:
        book_id = get_book_id(book_name)

        if book_id is None:
            return []

        if start_verse > end_verse:
            return []

        rows = self.repository.get_verse_range(
            book_id=book_id,
            chapter=chapter,
            start_verse=start_verse,
            end_verse=end_verse,
        )

        return [
            {
                "verse": row["verse"],
                "text": row["text"],
            }
            for row in rows
        ]
    def get_last_verse_number(
        self,
        book_id: int,
        chapter: int,
    ) -> int | None:
        return self.repository.get_last_verse_number(
            book_id=book_id,
            chapter=chapter,
        )


    def chapter_exists(
        self,
        book_id: int,
        chapter: int,
    ) -> bool:
        return self.repository.chapter_exists(
            book_id=book_id,
            chapter=chapter,
        )
    
    def search_verses(
        self,
        query: str,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict]:
        return self.repository.search_verses(
            query=query,
            limit=limit,
            offset=offset,
        )
    
    def add_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        return self.repository.add_favorite(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

    def remove_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        return self.repository.remove_favorite(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

    def is_favorite(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        return self.repository.is_favorite(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

    def get_favorites(
        self,
        user_id: int,
        limit: int = 10,
        offset: int = 0,
    ) -> list[dict]:
        rows = self.repository.get_favorites(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

        return [
            {
                "book_id": row["book_id"],
                "book_name": row["book_name"],
                "chapter": row["chapter"],
                "verse": row["verse"],
                "text": row["text"],
            }
            for row in rows
        ]

    def save_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
        note: str,
    ) -> None:
        self.repository.save_note(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
            note=note,
        )


    def get_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> str | None:
        return self.repository.get_note(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

    def delete_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        return self.repository.delete_note(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )


    def has_note(
        self,
        user_id: int,
        book_id: int,
        chapter: int,
        verse: int,
    ) -> bool:
        return (
            self.repository.get_note(
                user_id=user_id,
                book_id=book_id,
                chapter=chapter,
                verse=verse,
            )
            is not None
        )

    def get_notes(
        self,
        user_id: int,
        limit: int = 10,
        offset: int = 0,
    ) -> list[dict]:
        rows = self.repository.get_notes(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

        return [
            {
                "book_id": row["book_id"],
                "book_name": row["book_name"],
                "chapter": row["chapter"],
                "verse": row["verse"],
                "note": row["note"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ]

    def get_daily_verse(self) -> dict | None:
        total_verses = self.repository.count_verses()

        if total_verses == 0:
            return None

        today = datetime.now(
            ZoneInfo("Asia/Yerevan")
        ).date()

        verse_offset = (
            today.toordinal() % total_verses
        )

        row = self.repository.get_verse_by_offset(
            offset=verse_offset,
        )

        if row is None:
            return None

        return {
            "book_id": row["book_id"],
            "book_name": row["book_name"],
            "chapter": row["chapter"],
            "verse": row["verse"],
            "text": row["text"],
        }

    def subscribe_daily(
        self,
        user_id: int,
    ) -> bool:
        return self.repository.subscribe_daily(
            user_id=user_id,
        )


    def unsubscribe_daily(
        self,
        user_id: int,
    ) -> bool:
        return self.repository.unsubscribe_daily(
            user_id=user_id,
        )


    def set_daily_time(
        self,
        user_id: int,
        hour: int,
        minute: int,
    ) -> None:
        self.repository.set_daily_time(
            user_id=user_id,
            hour=hour,
            minute=minute,
        )


    def get_daily_time(
        self,
        user_id: int,
    ) -> tuple[int, int] | None:
        return self.repository.get_daily_time(
            user_id=user_id,
        )


    def get_daily_subscribers_for_time(
        self,
        hour: int,
        minute: int,
    ) -> list[int]:
        return (
            self.repository
            .get_daily_subscribers_for_time(
                hour=hour,
                minute=minute,
            )
        )