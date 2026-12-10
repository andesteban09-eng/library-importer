import re
import unicodedata
from html import unescape


def normalize_heading(text: str) -> str:
    text = unescape(text)
    text = unicodedata.normalize("NFC", text)

    text = "".join(char for char in text if unicodedata.category(char) != "Co")

    return re.sub(r"\s+", " ", text).strip()


def normalize_toc(toc: list, pages: int) -> list:

    normalized = []
    seen = set()

    for level, title, page in toc:

        title = normalize_heading(title)

        if not title:
            continue

        if not 0 <= page <= pages:
            continue

        if level < 1:
            continue

        key = (level, title.casefold(), page)

        if key in seen:
            continue

        seen.add(key)

        normalized.append([level, title, page])

    return normalized


def remove_duplicate_numbered_entries(toc: list) -> list:

    result = []
    seen = set()

    pattern = re.compile(r"^(\d+(?:\.\d+)*)\s+(.+)$")

    for level, title, page in toc:

        match = pattern.match(title)

        if match:

            key = (match.group(1), match.group(2).casefold())

            if key in seen:
                print(f"[DUPLICADO] {title} | PDF {page}")
                continue

            seen.add(key)

        result.append([level, title, page])

    return result
