from pathlib import Path

from bs4 import BeautifulSoup


HTML_FILE = Path("chapter.html")


def main():
    if not HTML_FILE.exists():
        print("chapter.html ֆայլը չի գտնվել։")
        return

    html = HTML_FILE.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    verse_spans = soup.find_all("span", class_="verse_num")

    if not verse_spans:
        print("Ոչ մի համար չգտնվեց։")
        return

    verses = {}

    for verse_span in verse_spans:
        verse_number = verse_span.get_text(strip=True)

        # Գտնում ենք տվյալ համարն ընդգրկող li տարրը
        verse_container = verse_span.find_parent("li")

        if verse_container is None:
            continue

        full_text = verse_container.get_text(" ", strip=True)

        # Հեռացնում ենք սկզբի համարը, որպեսզի մնա միայն տեքստը
        if full_text.startswith(verse_number):
            verse_text = full_text[len(verse_number):].strip()
        else:
            verse_text = full_text

        verses[int(verse_number)] = verse_text

    print(f"Գտնվեց {len(verses)} համար։\n")

    for number, text in verses.items():
        print(f"{number}. {text}")

    print("\nՀովհաննես 3:16\n")
    print(verses.get(16, "16-րդ համարը չի գտնվել։"))


if __name__ == "__main__":
    main()