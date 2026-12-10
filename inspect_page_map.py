from pathlib import Path

from src.page_mapper import build_page_map


def main() -> None:

    pdf = (
        Path(r"C:\Obsidian\Engineering Learning Hub")
        / "16 Libros"
        / "Lenguaje_Programacion_C.pdf"
    )

    page_map = build_page_map(pdf)

    print("MAPA DE PAGINAS")
    print("=" * 60)

    previous_offset = None

    for printed, physical in page_map.items():

        offset = physical - printed

        if offset != previous_offset:

            print(f"\n[CAMBIO DE OFFSET: {offset}]")

            previous_offset = offset

        print(
            f"IMPRESA {printed:03d} | " f"PDF {physical:03d} | " f"OFFSET {offset:+d}"
        )

    missing = [number for number in range(1, 288) if number not in page_map]

    print("\nRESUMEN")
    print("=" * 60)

    print(f"Paginas identificadas: {len(page_map)}")

    print(f"Paginas sin correspondencia: {len(missing)}")

    print(missing)


if __name__ == "__main__":
    main()
