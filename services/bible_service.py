from database.repository import BibleRepository


class BibleService:
    def __init__(self, repository: BibleRepository) -> None:
        self.repository = repository

    def get_verse_text(
        self,
        book_name: str,
        chapter: int,
        verse: int,
    ) -> str | None:
        result = self.repository.get_verse(
            book_name=book_name,
            chapter=chapter,
            verse=verse,
        )

        if result is None:
            return None

        return result["text"]