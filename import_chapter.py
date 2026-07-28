from pathlib import Path

from database.db import create_tables, get_verse, save_verse
from services.parser import parse_chapter


HTML_FILE = Path("chapter.html")

BOOK_ID = 43
BOOK_NAME = "Հովհաննես"
CHAPTER = 3


def main():
    if not HTML_FILE.exists():
        print("chapter.html ֆայլը չի գտնվել։")
        return

    create_tables()

    html = HTML_FILE.read_text(encoding="utf-8")
    verses = parse_chapter(html)

    if not verses:
        print("Ոչ մի համար չգտնվեց։")
        return

    for verse_number, verse_text in verses.items():
        save_verse(
            book_id=BOOK_ID,
            book_name=BOOK_NAME,
            chapter=CHAPTER,
            verse=verse_number,
            text=verse_text,
        )

    print(f"Տվյալների բազայում պահպանվեց {len(verses)} համար։")

    result = get_verse(
        book_id=43,
        chapter=3,
        verse=16,
    )

    if result:
        print("\nՏվյալների բազայից ստացված Հովհաննես 3:16\n")
        print(result["text"])
    else:
        print("Հովհաննես 3:16-ը տվյալների բազայում չի գտնվել։")


if __name__ == "__main__":
    main()