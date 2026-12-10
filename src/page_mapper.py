from pathlib import Path
import re

import pymupdf


def build_page_map(pdf: Path) -> dict[int, int]:

    page_map = {}

    patterns = [
        re.compile(r"^(\d{1,3})\s+[A-ZÁÉÍÓÚÑ].+"),
        re.compile(r"^[A-ZÁÉÍÓÚÑ].+\s+(\d{1,3})$"),
    ]

    with pymupdf.open(pdf) as document:

        for page in document:

            physical_page = page.number + 1

            if physical_page < 11:
                continue

            text = page.get_text(
                "text",
                clip=pymupdf.Rect(0, 0, page.rect.width, page.rect.height * 0.12),
                sort=True,
            )

            for line in text.splitlines():

                line = line.strip()

                for pattern in patterns:

                    match = pattern.fullmatch(line)

                    if not match:
                        continue

                    printed_page = int(match.group(1))

                    offset = physical_page - printed_page

                    if not 0 <= offset <= 15:
                        continue

                    if printed_page in page_map:

                        if page_map[printed_page] != physical_page:
                            print(f"[CONFLICTO] Pagina impresa " f"{printed_page}")

                        continue

                    page_map[printed_page] = physical_page

                    break

    return dict(sorted(page_map.items()))


from bisect import bisect_left


def resolve_page(printed_page: int, page_map: dict[int, int]) -> int | None:

    if printed_page in page_map:
        return page_map[printed_page]

    numbers = sorted(page_map)

    position = bisect_left(numbers, printed_page)

    if position == 0 or position == len(numbers):
        return None

    previous = numbers[position - 1]
    following = numbers[position]

    previous_offset = page_map[previous] - previous
    following_offset = page_map[following] - following

    if previous_offset == following_offset:
        return printed_page + previous_offset

    return None
