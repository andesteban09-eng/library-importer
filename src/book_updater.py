from pathlib import Path
import hashlib
import re

from src.metadata_writer import read_note, save_note

START_MARKER = "<!-- library-importer:start -->"
END_MARKER = "<!-- library-importer:end -->"


def calculate_hash(pdf: Path) -> str:

    digest = hashlib.sha256()

    with pdf.open("rb") as file:

        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def update_book(vault: Path, title: str, pdf: Path, book: dict) -> bool:

    note = vault / "02 Biblioteca" / f"{title}.md"

    relative_pdf = pdf.relative_to(vault).as_posix()

    cover = f"17 Portadas/{title}.png"

    index = f"14 Capítulos/{title}/Índice"

    if note.exists():

        metadata, body = read_note(note)

    else:

        metadata = {
            "tipo": "libro",
            "autor": book["author"],
            "edicion": "Por confirmar",
            "estado": "pendiente",
            "ciclos": [],
            "pagina_actual": 0,
        }

        body = f"# {title}\n\n" "## Capítulos\n\n" "## Apuntes\n\n" "## Ejercicios\n"

        if title == "Software Engineering - Pressman":

            metadata["autor"] = "Roger S. Pressman"
            metadata["edicion"] = "7th Edition"

    # Propiedades administradas por el importador

    metadata["paginas_totales"] = book["pages"]

    metadata["archivo_pdf"] = f"[[{relative_pdf}]]"

    metadata["portada"] = f"[[{cover}]]"

    metadata["indice"] = f"[[{index}]]"

    metadata["pdf_sha256"] = calculate_hash(pdf)

    metadata["entradas_indice"] = len(book["toc"])

    metadata["indice_disponible"] = bool(book["toc"])

    # Propiedades administradas por el estudiante

    metadata.setdefault("estado", "pendiente")

    metadata.setdefault("pagina_actual", 0)

    metadata.setdefault("capitulos_totales", None)

    metadata.setdefault("capitulos_completados", 0)

    # Seccion administrada por el importador

    block = "\n".join(
        [
            START_MARKER,
            "",
            f"![[{cover}|220]]",
            "",
            "## Recursos de lectura",
            "",
            f"- [[{relative_pdf}|Abrir libro PDF]]",
            f"- [[{index}|Consultar indice completo]]",
            f"- Paginas totales: {book['pages']}",
            "",
            END_MARKER,
        ]
    )

    pattern = re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER)

    if re.search(pattern, body, flags=re.DOTALL):

        body = re.sub(pattern, lambda _: block, body, flags=re.DOTALL)

    else:

        lines = body.splitlines()

        position = next(
            (i + 1 for i, line in enumerate(lines) if line.startswith("# ")), 0
        )

        lines.insert(position, "\n" + block + "\n")

        body = "\n".join(lines) + "\n"

    if book["toc"]:

        body = body.replace(
            "Índice pendiente de verificar con el ejemplar.",
            f"[[{index}|Consultar índice completo]]",
        )

    return save_note(note, metadata, body)
