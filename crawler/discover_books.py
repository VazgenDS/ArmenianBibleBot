import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.derekprincearmenia.com"
START_URLS = [
    f"{BASE_URL}/onlinebible/",
    f"{BASE_URL}/onlinebible/43/3/",
]

OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "discovered_books.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "Chrome/120.0 Safari/537.36"
    )
}

# Օրինակ՝ /onlinebible/43/3/ կամ /onlinebible/43/3/16/
BIBLE_LINK_PATTERN = re.compile(
    r"/onlinebible/(?P<book_id>\d+)/(?P<chapter>\d+)(?:/(?P<verse>\d+))?/?$"
)


def download_page(url: str) -> str:
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()
    return response.text


def clean_text(value: str) -> str:
    return " ".join(value.split())


def discover_links(html: str) -> dict[int, dict]:
    soup = BeautifulSoup(html, "html.parser")

    discovered = defaultdict(
        lambda: {
            "book_id": 0,
            "possible_names": set(),
            "chapters": set(),
        }
    )

    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()

        absolute_url = urljoin(BASE_URL, href)
        path = absolute_url.replace(BASE_URL, "")

        match = BIBLE_LINK_PATTERN.match(path)

        if match is None:
            continue

        book_id = int(match.group("book_id"))
        chapter = int(match.group("chapter"))
        verse = match.group("verse")

        # Համարների հղումները չենք օգտագործում գրքերի ցանկի համար
        if verse is not None:
            continue

        anchor_text = clean_text(anchor.get_text(" ", strip=True))

        discovered[book_id]["book_id"] = book_id
        discovered[book_id]["chapters"].add(chapter)

        if anchor_text and not anchor_text.isdigit():
            discovered[book_id]["possible_names"].add(anchor_text)

    return discovered


def merge_results(target: dict, source: dict) -> None:
    for book_id, book_data in source.items():
        if book_id not in target:
            target[book_id] = {
                "book_id": book_id,
                "possible_names": set(),
                "chapters": set(),
            }

        target[book_id]["possible_names"].update(
            book_data["possible_names"]
        )
        target[book_id]["chapters"].update(
            book_data["chapters"]
        )


def prepare_for_json(discovered: dict) -> list[dict]:
    books = []

    for book_id in sorted(discovered):
        data = discovered[book_id]

        chapters = sorted(data["chapters"])
        possible_names = sorted(data["possible_names"])

        books.append(
            {
                "book_id": book_id,
                "possible_names": possible_names,
                "chapters_found": chapters,
                "maximum_chapter_found": max(chapters) if chapters else 0,
            }
        )

    return books


def main() -> None:
    all_discovered = {}

    for url in START_URLS:
        print(f"Կարդում ենք՝ {url}")

        try:
            html = download_page(url)
        except requests.RequestException as error:
            print(f"Էջը ներբեռնելու սխալ՝ {error}")
            continue

        page_results = discover_links(html)
        merge_results(all_discovered, page_results)

        print(f"Այս էջում գտնվեց {len(page_results)} գրքի ID։")

    books = prepare_for_json(all_discovered)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(
            books,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print()
    print(f"Ընդհանուր գտնվեց {len(books)} գրքի ID։")
    print(f"Արդյունքը պահպանվեց՝ {OUTPUT_FILE}")

    print("\nԱռաջին արդյունքները՝")

    for book in books[:10]:
        print(
            f"ID={book['book_id']}, "
            f"անուններ={book['possible_names']}, "
            f"առավելագույն գլուխ={book['maximum_chapter_found']}"
        )


if __name__ == "__main__":
    main()