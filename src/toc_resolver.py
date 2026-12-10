from pathlib import Path

from src.toc_extractor import extract_c_toc, extract_rust_toc, extract_r_toc

from src.toc_normalizer import normalize_toc, remove_duplicate_numbered_entries

EXTRACTORS = {
    "The C Programming Language": extract_c_toc,
    "The Rust Programming Language": extract_rust_toc,
    "R para Ciencia de Datos": extract_r_toc,
}


def resolve_toc(pdf: Path, title: str, book: dict) -> dict:

    toc = book["toc"]

    source = "embedded"

    if not toc:

        extractor = EXTRACTORS.get(title)

        if extractor is not None:

            toc = extractor(pdf)

            source = "extracted"

        else:

            source = "unavailable"

    toc = normalize_toc(toc, book["pages"])

    if title == "R para Ciencia de Datos":

        toc = remove_duplicate_numbered_entries(toc)

    return {
        **book,
        "toc": toc,
        "toc_source": source if toc else "unavailable",
        "toc_unresolved": sum(1 for entry in toc if entry[2] == 0),
    }
