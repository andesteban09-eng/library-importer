from pathlib import Path
import argparse

from src.scanner import find_pdfs
from src.pdf_reader import read_pdf
from src.toc_extractor import inspect_document


def main() -> None:

    parser = argparse.ArgumentParser()

    parser.add_argument("vault", type=Path)

    parser.add_argument("--pages", type=int, default=25)

    args = parser.parse_args()

    library = args.vault / "16 Libros"

    for pdf in find_pdfs(library):

        book = read_pdf(pdf)

        if not book["toc"]:

            inspect_document(pdf, max_pages=args.pages)


if __name__ == "__main__":
    main()
