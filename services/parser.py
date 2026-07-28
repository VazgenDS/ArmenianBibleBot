from bs4 import BeautifulSoup


def parse_chapter(html: str) -> dict[int, str]:
    soup = BeautifulSoup(html, "html.parser")

    verses = {}

    verse_spans = soup.find_all("span", class_="verse_num")

    for verse_span in verse_spans:
        verse_number_text = verse_span.get_text(strip=True)

        if not verse_number_text.isdigit():
            continue

        verse_number = int(verse_number_text)

        verse_container = verse_span.find_parent("li")

        if verse_container is None:
            continue

        full_text = verse_container.get_text(" ", strip=True)

        if full_text.startswith(verse_number_text):
            verse_text = full_text[len(verse_number_text):].strip()
        else:
            verse_text = full_text

        if verse_text:
            verses[verse_number] = verse_text

    return verses