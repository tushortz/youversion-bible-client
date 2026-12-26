"""USFM passage reference helpers, e.g. "JHN.3", "JHN.3.16", "JHN.3.16-18", "GEN.INTRO"."""

from __future__ import annotations

import re
from typing import NamedTuple

_REFERENCE = re.compile(r"^([A-Z0-9]{1,3})\.(\d+|INTRO)(?:\.(\d+)(?:-(\d+))?)?$", re.I)
# Psalm 119 has 176 verses; anything longer is malformed.
_MAX_RANGE = 250


class UsfmReference(NamedTuple):
    book: str
    chapter: str
    verses: list[int]


def parse_usfm_reference(usfm: str) -> UsfmReference | None:
    """Split a reference into book, chapter and verse numbers. None if malformed."""
    match = _REFERENCE.match(usfm)
    if not match:
        return None
    book, chapter, start, end = match.groups()
    if chapter.upper() == "INTRO":
        return None if start else UsfmReference(book, "INTRO", [])
    if int(chapter) < 1:
        return None
    if start is None:
        return UsfmReference(book, chapter, [])
    first, last = int(start), int(end or start)
    if first < 1 or last < first or last - first >= _MAX_RANGE:
        return None
    return UsfmReference(book, chapter, list(range(first, last + 1)))


def get_adjacent_chapter(
    books: list[dict], book_id: str, chapter_id: str, direction: str = "next"
) -> tuple[str, str] | None:
    """The (book_id, chapter_id) before or after the current one, across books.

    `books` is `get_index(...)["books"]`. Reading order is each book's intro (if
    any) then its numbered chapters. Returns None at either end of the Bible.
    """
    order = []
    for book in books:
        if book.get("intro"):
            order.append((book["id"], book["intro"]["id"]))
        order += [
            (book["id"], ch["id"])
            for ch in book.get("chapters", [])
            if "intro" not in ch["id"].lower()
        ]
    try:
        i = order.index((book_id, chapter_id))
    except ValueError:
        return None
    j = i + (1 if direction == "next" else -1)
    return order[j] if 0 <= j < len(order) else None
