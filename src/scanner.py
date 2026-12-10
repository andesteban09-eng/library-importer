from pathlib import Path


def find_pdfs(directory: Path) -> list[Path]:
    if not directory.is_dir():
        raise NotADirectoryError(directory)

    return sorted(
        file
        for file in directory.rglob("*")
        if file.is_file() and file.suffix.lower() == ".pdf"
    )
