from pathlib import Path
import pymupdf


def extract_cover(pdf: Path, destination: Path) -> Path:

    if destination.exists():
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)

    with pymupdf.open(pdf) as document:
        page = document.load_page(0)

        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5), alpha=False)

        pixmap.save(str(destination))

    return destination
