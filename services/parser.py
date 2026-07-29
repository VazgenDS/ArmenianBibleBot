import re
from dataclasses import dataclass


@dataclass
class SingleVerseRequest:
    book_name: str
    chapter: int
    verse: int


@dataclass
class VerseRangeRequest:
    book_name: str
    chapter: int
    start_verse: int
    end_verse: int


@dataclass
class ChapterRequest:
    book_name: str
    chapter: int


VERSE_RANGE_PATTERN = re.compile(
    r"^\s*(?P<book_name>[^\d:։]+?)\s+"
    r"(?P<chapter>\d+)\s*[:։]\s*"
    r"(?P<start_verse>\d+)\s*[-–—]\s*"
    r"(?P<end_verse>\d+)\s*$"
)

SINGLE_VERSE_PATTERN = re.compile(
    r"^\s*(?P<book_name>[^\d:։]+?)\s+"
    r"(?P<chapter>\d+)\s*[:։]\s*"
    r"(?P<verse>\d+)\s*$"
)

CHAPTER_PATTERN = re.compile(
    r"^\s*(?P<book_name>[^\d:։]+?)\s+"
    r"(?P<chapter>\d+)\s*$"
)


def parse_verse_range(text: str) -> VerseRangeRequest | None:
    match = VERSE_RANGE_PATTERN.match(text)

    if match is None:
        return None

    return VerseRangeRequest(
        book_name=match.group("book_name").strip(),
        chapter=int(match.group("chapter")),
        start_verse=int(match.group("start_verse")),
        end_verse=int(match.group("end_verse")),
    )


def parse_single_verse(text: str) -> SingleVerseRequest | None:
    match = SINGLE_VERSE_PATTERN.match(text)

    if match is None:
        return None

    return SingleVerseRequest(
        book_name=match.group("book_name").strip(),
        chapter=int(match.group("chapter")),
        verse=int(match.group("verse")),
    )


def parse_chapter(text: str) -> ChapterRequest | None:
    match = CHAPTER_PATTERN.match(text)

    if match is None:
        return None

    return ChapterRequest(
        book_name=match.group("book_name").strip(),
        chapter=int(match.group("chapter")),
    )