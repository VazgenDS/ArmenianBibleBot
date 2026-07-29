from database.repository import BibleRepository
from services.book_names import get_book_id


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
    ) -> list[dict]:
        cleaned_query = query.strip()

        if not cleaned_query:
            return []

        rows = self.repository.search_verses(
            query=cleaned_query,
            limit=limit,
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