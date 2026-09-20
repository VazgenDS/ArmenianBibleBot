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

    def ensure_daily_subscription(
        self,
        user_id: int,
    ) -> bool:
        return self.repository.ensure_daily_subscription(
            user_id=user_id,
        )

    def start_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        return self.repository.start_reading_plan(
            user_id=user_id,
            plan_id=plan_id,
        )


    def get_reading_plan_progress(
        self,
        user_id: int,
        plan_id: str,
    ) -> dict | None:
        row = (
            self.repository
            .get_reading_plan_progress(
                user_id=user_id,
                plan_id=plan_id,
            )
        )

        if row is None:
            return None

        return {
            "current_day": int(
                row["current_day"]
            ),
            "completed_days": int(
                row["completed_days"]
            ),
            "is_active": bool(row["is_active"]),
            "reminder_enabled": bool(
                row["reminder_enabled"]
            ),
            "reminder_hour": row["reminder_hour"],
            "reminder_minute": row["reminder_minute"],
            "last_reminder_date": row["last_reminder_date"],
            "started_at": row["started_at"],
            "updated_at": row["updated_at"],
        }


    def complete_reading_plan_day(
        self,
        user_id: int,
        plan_id: str,
        expected_day: int,
    ) -> bool:
        completed = (
            self.repository.complete_reading_plan_day(
                user_id=user_id,
                plan_id=plan_id,
                expected_day=expected_day,
            )
        )

        if completed:
            self.repository.record_reading_streak(
                user_id=user_id,
            )

        return completed

    def pause_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        return self.repository.pause_reading_plan(
            user_id=user_id,
            plan_id=plan_id,
        )


    def resume_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        return self.repository.resume_reading_plan(
            user_id=user_id,
            plan_id=plan_id,
        )


    def restart_reading_plan(
        self,
        user_id: int,
        plan_id: str,
    ) -> bool:
        return self.repository.restart_reading_plan(
            user_id=user_id,
            plan_id=plan_id,
        )

    def set_reading_plan_reminder(
        self,
        user_id: int,
        plan_id: str,
        hour: int,
        minute: int,
    ) -> None:
        self.repository.set_reading_plan_reminder(
            user_id=user_id,
            plan_id=plan_id,
            hour=hour,
            minute=minute,
        )


    def disable_reading_plan_reminder(
        self,
        user_id: int,
        plan_id: str,
    ) -> None:
        self.repository.disable_reading_plan_reminder(
            user_id=user_id,
            plan_id=plan_id,
        )


    def get_reading_plan_reminders_for_time(
        self,
        hour: int,
        minute: int,
    ) -> list:
        return (
            self.repository
            .get_reading_plan_reminders_for_time(
                hour=hour,
                minute=minute,
            )
        )


    def mark_reading_plan_reminder_sent(
        self,
        user_id: int,
        plan_id: str,
        reminder_date: str,
    ) -> None:
        self.repository.mark_reading_plan_reminder_sent(
            user_id=user_id,
            plan_id=plan_id,
            reminder_date=reminder_date,
        )

    def get_started_reading_plans(
        self,
        user_id: int,
    ) -> list[dict]:
        rows = (
            self.repository.get_started_reading_plans(
                user_id=user_id,
            )
        )

        return [
            {
                "plan_id": row["plan_id"],
                "current_day": int(
                    row["current_day"]
                ),
                "completed_days": int(
                    row["completed_days"]
                ),
                "is_active": bool(
                    row["is_active"]
                ),
                "reminder_enabled": bool(
                    row["reminder_enabled"]
                ),
                "reminder_hour": (
                    row["reminder_hour"]
                ),
                "reminder_minute": (
                    row["reminder_minute"]
                ),
                "started_at": row["started_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ]    

    def record_reading_streak(
        self,
        user_id: int,
    ) -> None:
        self.repository.record_reading_streak(
            user_id=user_id,
        )


    def get_reading_streak(
        self,
        user_id: int,
    ) -> dict:
        return self.repository.get_reading_streak(
            user_id=user_id,
        )