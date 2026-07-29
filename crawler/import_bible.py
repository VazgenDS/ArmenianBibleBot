import json
import time
from pathlib import Path

from config import load_config
from crawler.http_client import BibleHttpClient
from database.repository import BibleRepository
from services.parser import parse_chapter


PROJECT_DIR = Path(__file__).resolve().parent.parent

BOOKS_FILE = PROJECT_DIR / "data" / "books_with_chapters.json"
PROGRESS_FILE = PROJECT_DIR / "data" / "import_progress.json"

BASE_URL = "https://www.derekprincearmenia.com"


def load_books() -> list[dict]:
    if not BOOKS_FILE.exists():
        raise FileNotFoundError(
            "books_with_chapters.json ֆայլը չի գտնվել։"
        )

    data = json.loads(
        BOOKS_FILE.read_text(encoding="utf-8")
    )

    return data["books"]


def load_progress() -> set[str]:
    if not PROGRESS_FILE.exists():
        return set()

    data = json.loads(
        PROGRESS_FILE.read_text(encoding="utf-8")
    )

    return set(data.get("completed_chapters", []))


def save_progress(completed_chapters: set[str]) -> None:
    progress_data = {
        "completed_chapters": sorted(completed_chapters)
    }

    PROGRESS_FILE.write_text(
        json.dumps(
            progress_data,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def make_chapter_key(
    book_id: int,
    chapter: int,
) -> str:
    return f"{book_id}:{chapter}"


def main() -> None:
    config = load_config()
    books = load_books()
    completed_chapters = load_progress()

    repository = BibleRepository(
        database_path=config.database_path
    )
    repository.create_tables()

    client = BibleHttpClient(
        base_url=BASE_URL,
        timeout=30,
        max_retries=3,
    )

    total_chapters = sum(
        len(book["chapters"])
        for book in books
    )

    already_completed = len(completed_chapters)

    print("Ամբողջ Աստվածաշնչի ներմուծումը սկսվեց։")
    print(f"Ընդհանուր գլուխներ՝ {total_chapters}")
    print(f"Արդեն ավարտված՝ {already_completed}\n")

    started_at = time.time()

    try:
        for book_index, book in enumerate(books, start=1):
            book_id = int(book["book_id"])
            book_name = book["book_name"]
            chapters = book["chapters"]

            print(
                f"\n📖 [{book_index}/{len(books)}] "
                f"{book_name}"
            )

            for chapter in chapters:
                chapter = int(chapter)

                chapter_key = make_chapter_key(
                    book_id=book_id,
                    chapter=chapter,
                )

                if chapter_key in completed_chapters:
                    continue

                print(
                    f"  Ներբեռնում ենք գլուխ "
                    f"{chapter}/{len(chapters)}..."
                )

                html = client.get_chapter(
                    book_id=book_id,
                    chapter=chapter,
                )

                verses = parse_chapter(html)

                if not verses:
                    raise RuntimeError(
                        f"Համարներ չգտնվեցին՝ "
                        f"{book_name} {chapter}"
                    )

                repository.save_chapter(
                    book_id=book_id,
                    book_name=book_name,
                    chapter=chapter,
                    verses=verses,
                )

                completed_chapters.add(chapter_key)
                save_progress(completed_chapters)

                completed_count = len(completed_chapters)
                verse_count = repository.count_verses()

                print(
                    f"  ✅ Պահպանվեց {len(verses)} համար | "
                    f"գլուխներ՝ {completed_count}/{total_chapters} | "
                    f"ընդհանուր համարներ՝ {verse_count}"
                )

                # Կայքը չծանրաբեռնելու համար
                time.sleep(0.4)

    except KeyboardInterrupt:
        print(
            "\nՆերմուծումը կանգնեցվեց։ "
            "Progress-ը պահպանված է։"
        )

    except Exception as error:
        print("\nՆերմուծման սխալ՝")
        print(error)
        print(
            "Progress-ը պահպանված է։ "
            "Նույն հրամանով կարող ես շարունակել։"
        )

    finally:
        client.close()

    elapsed_seconds = int(time.time() - started_at)
    minutes, seconds = divmod(elapsed_seconds, 60)

    print("\nՆերմուծման ընթացիկ վիճակը")
    print(
        f"Ավարտված գլուխներ՝ "
        f"{len(completed_chapters)}/{total_chapters}"
    )
    print(
        f"Տվյալների բազայի համարներ՝ "
        f"{repository.count_verses()}"
    )
    print(f"Ժամանակ՝ {minutes:02}:{seconds:02}")


if __name__ == "__main__":
    main()