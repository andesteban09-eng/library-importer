import html
import re


def normalize_text(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalize_toc(toc: list, pages: int) -> list[dict]:
    entries = []

    for level, title, page in toc:
        entries.append({
            "level": level,
            "title": normalize_text(title),
            "page": page,
            "valid_page": 1 <= page <= pages,
        })

    return entries
