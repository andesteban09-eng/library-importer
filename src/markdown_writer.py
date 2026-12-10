from pathlib import Path
from html import unescape
import re


def normalize_text(text: str) -> str:
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def generate_index(
    title: str, pdf_path: Path, toc: list, pages: int, vault: Path
) -> str:

    relative_pdf = pdf_path.relative_to(vault).as_posix()

    lines = [
        f"# Índice - {title}",
        "",
        f"Libro: [[02 Biblioteca/{title}]]",
        "",
        f"Páginas totales: {pages}",
        "",
        f"[[{relative_pdf}|Abrir documento PDF]]",
        "",
        "## Contenido",
        "",
    ]

    if not toc:
        lines.append("> Índice interno no disponible. " "Requiere revisión manual.")

    for level, entry, page in toc:
        entry = normalize_text(entry)
        entry = entry.replace("|", " - ")
        entry = entry.replace("[", "(").replace("]", ")")

        indent = "    " * max(0, level - 1)

        if 1 <= page <= pages:
            link = f"[[{relative_pdf}#page={page}" f"|{entry}]]"

            lines.append(f"{indent}- {link} (p. {page})")
        else:
            lines.append(f"{indent}- {entry} (página pendiente de verificar)")

    return "\n".join(lines) + "\n"


def write_note(destination: Path, content: str) -> bool:

    destination.parent.mkdir(parents=True, exist_ok=True)

    try:
        with destination.open("x", encoding="utf-8") as file:
            file.write(content)

        return True

    except FileExistsError:
        return False
