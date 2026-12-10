from pathlib import Path

import pymupdf

from src.toc_extractor import extract_printed_toc, find_section_candidates

from src.toc_normalizer import normalize_toc


def main() -> None:

    pdf = (
        Path(r"C:\Obsidian\Engineering Learning Hub")
        / "16 Libros"
        / "Lenguaje_Programacion_C.pdf"
    )

    with pymupdf.open(pdf) as document:

        pages = document.page_count

        print("VALIDACION DE PAGINAS")
        print("=" * 60)

        for number in [
            7,
            9,
            11,
            15,
            49,
            63,
            71,
            85,
            107,
            113,
            151,
            177,
            197,
            221,
            265,
            268,
            293,
            297,
        ]:

            page = document[number - 1]

            text = page.get_text("text", sort=True)

            lines = [line.strip() for line in text.splitlines() if line.strip()]

            print(f"\nPDF {number}")

            for line in lines[:12]:
                print(line)

    print("\nBUSQUEDA DE SECCIONES FALTANTES")
    print("=" * 60)

    for number in range(6, 13):

        section = f"5.{number}"

        candidates = find_section_candidates(
            pdf=pdf, section=section, start_page=125, end_page=150
        )

        print(f"\nSECCION {section}")

        if not candidates:
            print("[SIN RESULTADOS]")

        for entry in candidates:
            print(entry)

    print("\nINDICE RECUPERADO")
    print("=" * 60)

    toc = extract_printed_toc(pdf=pdf, start_page=3, end_page=5, offset=10)

    toc = normalize_toc(toc, pages)

    for level, title, page in toc:

        indent = "    " * (level - 1)

        print(f"{indent}{title} | PDF {page}")

    print(f"\nEntradas recuperadas: {len(toc)}")


if __name__ == "__main__":
    main()
