import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.derekprincearmenia.com"

PROJECT_DIR = Path(__file__).resolve().parent.parent
BOOKS_FILE = PROJECT_DIR / "data" / "discovered_books.json"
OUTPUT_FILE = PROJECT_DIR / "data" / "books_with_chapters.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "Chrome/120.0 Safari/537.36"
    )
}

CHAPTER_LINK_PATTERN = re.compile(
    r"^/onlinebible/(?P<book_id>\d+)/(?P<chapter>\d+)/?$"
)


def download_page(url: str) -> str:
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()
    return response.text


def find_chapters(
    html: str,
    expected_book_id: int,
) -> list[int]:
    soup = BeautifulSoup(html, "html.parser")
    chapters = {1}

    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()

        absolute_url = urljoin(BASE_URL, href)
        path = urlparse(absolute_url).path

        match = CHAPTER_LINK_PATTERN.match(path)

        if match is None:
            continue

        book_id = int(match.group("book_id"))
        chapter = int(match.group("chapter"))

        if book_id == expected_book_id:
            chapters.add(chapter)

    return sorted(chapters)


def choose_book_name(possible_names: list[str]) -> str:
    if not possible_names:
        return ""

    return possible_names[0]


def main() -> None:
    if not BOOKS_FILE.exists():
        print("discovered_books.json ֆայլը չի գտնվել։")
        print("Սկզբում աշխատեցրու discover_books.py-ը։")
        return

    books = json.loads(
        BOOKS_FILE.read_text(encoding="utf-8")
    )

    completed_books = []
    failed_books = []

    total_books = len(books)

    for index, book in enumerate(books, start=1):
        book_id = int(book["book_id"])
        book_name = choose_book_name(book["possible_names"])

        url = f"{BASE_URL}/onlinebible/{book_id}/1/"

        print(
            f"[{index}/{total_books}] "
            f"Կարդում ենք՝ {book_name} "
            f"(ID={book_id})"
        )

        try:
            html = download_page(url)

            chapters_found = find_chapters(
                html=html,
                expected_book_id=book_id,
            )

        except requests.RequestException as error:
            print(f"  Սխալ՝ {error}")

            failed_books.append(
                {
                    "book_id": book_id,
                    "book_name": book_name,
                    "error": str(error),
                }
            )
            continue

        maximum_chapter = max(chapters_found)

        # Եթե գիրքը մեկ գլուխ ունի, կունենանք պարզապես [1]։
        # Եթե բազմաթիվ գլուխներ ունի, կազմում ենք ամբողջական շարքը։
        chapters = list(range(1, maximum_chapter + 1))

        completed_books.append(
            {
                "book_id": book_id,
                "book_name": book_name,
                "chapter_count": maximum_chapter,
                "chapters": chapters,
            }
        )

        print(
            f"  Գլուխների քանակը՝ {maximum_chapter}"
        )

        time.sleep(0.4)

    result = {
        "books": completed_books,
        "failed_books": failed_books,
    }

    OUTPUT_FILE.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    total_chapters = sum(
        book["chapter_count"]
        for book in completed_books
    )

    print("\nԱվարտվեց։")
    print(f"Հաջող մշակվեց՝ {len(completed_books)} գիրք")
    print(f"Սխալով՝ {len(failed_books)} գիրք")
    print(f"Ընդհանուր գլուխների քանակը՝ {total_chapters}")
    print(f"Արդյունքը պահպանվեց՝ {OUTPUT_FILE}")


if __name__ == "__main__":
    main()