from pathlib import Path
import pymupdf


def read_pdf(file: Path) -> dict:
    with pymupdf.open(file) as document:
        metadata = document.metadata or {}

        return {
            "filename": file.name,
            "path": str(file),
            "title": metadata.get("title") or file.stem,
            "author": metadata.get("author") or "Desconocido",
            "pages": document.page_count,
            "toc": document.get_toc(),
        }
