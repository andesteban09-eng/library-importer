from pathlib import Path
import pymupdf
import re
import unicodedata
from src.page_mapper import build_page_map, resolve_page


def extract_c_toc(pdf: Path) -> list:

    page_map = build_page_map(pdf)

    raw_toc = extract_printed_toc(pdf=pdf, start_page=3, end_page=5, offset=0)

    verified_pages = {1: 11, 5: 15, 39: 49}

    page_map.update(verified_pages)

    toc = [[1, "Prefacio", 7], [1, "Prefacio a la primera edición", 9]]

    for level, title, printed_page in raw_toc:

        physical_page = resolve_page(printed_page, page_map)

        if physical_page is None:

            print(f"[PENDIENTE] {title} | " f"Impresa {printed_page}")

            toc.append([level, title, 0])

        else:

            toc.append([level, title, physical_page])

    missing_sections = [
        [2, "5.6 Arreglos de apuntadores; apuntadores a apuntadores", 125],
        [2, "5.7 Arreglos multidimensionales", 129],
        [2, "5.8 Inicialización de arreglos de apuntadores", 131],
        [2, "5.9 Apuntadores vs. arreglos multidimensionales", 132],
        [2, "5.10 Argumentos en la línea de órdenes", 133],
        [2, "5.11 Apuntadores a funciones", 137],
        [2, "5.12 Declaraciones complicadas", 141],
    ]

    position = next(
        index for index, entry in enumerate(toc) if entry[1].startswith("Capítulo 6.")
    )

    toc[position:position] = missing_sections

    return toc


def clean_heading(text: str) -> str:

    text = "".join(char for char in text if unicodedata.category(char) != "Co")

    return " ".join(text.split())


def iter_heading_lines(pdf: Path):

    with pymupdf.open(pdf) as document:

        for page in document:

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:

                for line in block.get("lines", []):

                    spans = line.get("spans", [])

                    if not spans:
                        continue

                    text = clean_heading(" ".join(span["text"] for span in spans))

                    if not text:
                        continue

                    yield {
                        "page": page.number + 1,
                        "size": max(span["size"] for span in spans),
                        "font": spans[0]["font"],
                        "text": text,
                        "bbox": line["bbox"],
                    }


def extract_printed_toc(pdf: Path, start_page: int, end_page: int, offset: int) -> list:

    toc = []

    chapter_pattern = re.compile(
        r"^\s*(Capítulo\s+\d+\..+?)\s{2,}(\d+)\s*$", re.IGNORECASE
    )

    section_pattern = re.compile(r"^\s*(\d+\.\d+\s+.+?)\s{2,}(\d+)\s*$")

    appendix_pattern = re.compile(
        r"^\s*(Apéndice\s+\.?[A-Z]\..+?)\s{2,}(\d+)\s*$", re.IGNORECASE
    )

    appendix_section_pattern = re.compile(r"^\s*([A-Z]\d+\s+.+?)\s{2,}(\d+)\s*$")

    special_pattern = re.compile(
        r"^\s*(Introducción|Índice|Indice)\s{2,}(\d+)\s*$", re.IGNORECASE
    )

    reversed_pattern = re.compile(r"^\s*(\d+)\s{2,}(\d+\.\d+\s+.+)$")

    patterns = [
        (1, chapter_pattern),
        (2, section_pattern),
        (1, appendix_pattern),
        (2, appendix_section_pattern),
        (1, special_pattern),
    ]

    with pymupdf.open(pdf) as document:

        for index in range(start_page - 1, end_page):

            page = document[index]

            text = page.get_text("text", sort=True)

            for line in text.splitlines():

                line = line.strip()

                # Correcciones específicas del ejemplar.
                line = re.sub(r"^£\.9\b", "2.9", line)

                line = re.sub(r"^Apéndice \.A\.", "Apéndice A.", line)

                line = re.sub(r"^Al\s+Introducción", "A1 Introducción", line)

                line = re.sub(r"^Al\s+Expresiones", "A7 Expresiones", line)

                line = re.sub(r"^Al 1\b", "A11", line)
                line = re.sub(r"^Bll\b", "B11", line)

                reversed_match = reversed_pattern.match(line)

                if reversed_match:

                    line = reversed_match.group(2) + "  " + reversed_match.group(1)

                for level, pattern in patterns:

                    match = pattern.match(line)

                    if not match:
                        continue

                    title = " ".join(match.group(1).split())

                    printed_page = int(match.group(2))

                    pdf_page = printed_page + offset

                    if 1 <= pdf_page <= document.page_count:

                        toc.append([level, title, pdf_page])

                    break

    return toc


def inspect_document(pdf: Path, max_pages: int = 30) -> None:

    with pymupdf.open(pdf) as document:

        print(f"\nDocumento: {pdf.name}")
        print(f"Paginas: {document.page_count}")

        limit = min(max_pages, document.page_count)

        for index in range(limit):

            page = document.load_page(index)

            text = page.get_text("text", sort=True)

            print("\n" + "=" * 60)
            print(f"PAGINA PDF: {index + 1}")
            print(f"ETIQUETA: {page.get_label()}")
            print(f"CARACTERES: {len(text.strip())}")
            print("=" * 60)

            if text.strip():
                print(text)
            else:
                print("[SIN TEXTO EXTRAIBLE]")


def inspect_headings(pdf: Path, min_font_size: float = 16) -> None:

    with pymupdf.open(pdf) as document:

        print(f"\nDOCUMENTO: {pdf.name}")

        for page in document:

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:

                for line in block.get("lines", []):

                    spans = line.get("spans", [])

                    if not spans:
                        continue

                    size = max(span["size"] for span in spans)

                    if size < min_font_size:
                        continue

                    text = " ".join(span["text"] for span in spans).strip()

                    if not text:
                        continue

                    font = spans[0]["font"]

                    print(
                        f"PDF {page.number + 1:03d} | "
                        f"SIZE {size:05.2f} | "
                        f"{font} | {text}"
                    )


def merge_heading(entries: list, heading: dict) -> None:

    if entries:

        previous = entries[-1]

        vertical_gap = heading["bbox"][1] - previous["bbox"][3]

        same_heading = (
            previous["page"] == heading["page"]
            and previous["level"] == heading["level"]
            and abs(previous["size"] - heading["size"]) < 0.2
            and -2 <= vertical_gap <= heading["size"] * 0.8
            and not heading.get("numbered", False)
        )

        if same_heading:

            previous["text"] += " " + heading["text"]

            previous["bbox"] = heading["bbox"]

            return

    entries.append(heading)


def extract_rust_toc(pdf: Path) -> list:

    entries = []

    for heading in iter_heading_lines(pdf):

        page = heading["page"]
        size = heading["size"]
        font = heading["font"]
        text = heading["text"]

        if page == 1:
            continue

        valid_font = font == "OpenSans-Bold" or font.startswith("Type3")

        if not valid_font:
            continue

        if abs(size - 24) < 0.2:

            level = 1

        elif abs(size - 18) < 0.2:

            level = 2

        else:
            continue

        # Excepción de esta edición del documento.
        if page == 496:
            level = 1

        heading["level"] = level

        merge_heading(entries, heading)

    return [[entry["level"], entry["text"], entry["page"]] for entry in entries]


def extract_r_toc(pdf: Path) -> list:

    entries = []

    sizes = {37.52: 1, 22.51: 2, 18.01: 3, 16.51: 4}

    pattern = re.compile(r"^(\d+(?:\.\d+)*)\s+(.+)$")

    for heading in iter_heading_lines(pdf):

        if not heading["font"].startswith("SegoeUI"):
            continue

        level = next(
            (
                level
                for size, level in sizes.items()
                if abs(heading["size"] - size) < 0.2
            ),
            None,
        )

        if level is None:
            continue

        text = heading["text"]

        match = pattern.match(text)

        heading["level"] = level
        heading["numbered"] = bool(match)

        if match:

            number = match.group(1)

            expected_level = number.count(".") + 1

            if expected_level != level:
                continue

        elif heading["page"] != 1:

            previous = entries[-1] if entries else None

            if not previous:
                continue

            if previous["page"] != heading["page"] or previous["level"] != level:
                continue

            count = len(entries)

            merge_heading(entries, heading)

            if len(entries) > count:
                entries.pop()

            continue

        merge_heading(entries, heading)

    return [[entry["level"], entry["text"], entry["page"]] for entry in entries]


def find_section_candidates(
    pdf: Path, section: str, start_page: int, end_page: int
) -> list:

    candidates = []

    pattern = re.compile(rf"^\s*{re.escape(section)}\s+(.+)$", re.IGNORECASE)

    with pymupdf.open(pdf) as document:

        start = max(1, start_page)
        end = min(end_page, document.page_count)

        for index in range(start - 1, end):

            page = document[index]

            text = page.get_text("text", sort=True)

            for line in text.splitlines():

                match = pattern.match(line)

                if match:

                    candidates.append([section, match.group(1).strip(), index + 1])

    return candidates
