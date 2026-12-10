from pathlib import Path

from src.scanner import find_pdfs
from src.book_matcher import match_book

from src.toc_extractor import extract_printed_toc, extract_rust_toc, extract_r_toc


def main() -> None:

    vault = Path(r"C:\Obsidian\Engineering Learning Hub")

    for pdf in find_pdfs(vault / "16 Libros"):

        title = match_book(pdf)

        if title == "The C Programming Language":

            toc = extract_printed_toc(pdf=pdf, start_page=3, end_page=5, offset=10)

        elif title == "The Rust Programming Language":

            toc = extract_rust_toc(pdf)

        elif title == "R para Ciencia de Datos":

            toc = extract_r_toc(pdf)

        else:
            continue

        print(f"\nLIBRO: {title}")
        print("=" * 60)

        for level, heading, page in toc:

            indent = "    " * (level - 1)

            print(f"{indent}{heading} | PDF {page}")

        print(f"\nEntradas extraidas: {len(toc)}")

        print("Entradas de nivel principal:", sum(1 for entry in toc if entry[0] == 1))


if __name__ == "__main__":
    main()

