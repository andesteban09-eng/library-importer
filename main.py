import argparse
from pathlib import Path

from src.importer import import_library


def main() -> None:
    parser = argparse.ArgumentParser(description="PDF Library Importer for Obsidian")

    parser.add_argument("vault", type=Path, help="Ruta de la boveda de Obsidian")

    parser.add_argument(
        "--apply", action="store_true", help="Generar archivos dentro de la boveda"
    )

    args = parser.parse_args()

    import_library(vault=args.vault.resolve(), apply=args.apply)


if __name__ == "__main__":
    main()
