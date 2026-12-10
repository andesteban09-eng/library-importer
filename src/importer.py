from pathlib import Path
from src.book_updater import update_book
from src.scanner import find_pdfs
from src.pdf_reader import read_pdf
from src.book_matcher import match_book
from src.cover_extractor import extract_cover
from src.markdown_writer import generate_index, write_note
from src.toc_resolver import resolve_toc


def import_library(vault: Path, apply: bool = False) -> None:

    library = vault / "16 Libros"
    books = find_pdfs(library)

    imported = 0
    skipped = 0
    errors = 0
    matched = set()

    print(f"Documentos encontrados: {len(books)}")
    print(f"Modo: {'IMPORTACION' if apply else 'DIAGNOSTICO'}")

    for pdf in books:
        try:
            title = match_book(pdf)

            if title is None:
                print(f"[SIN RELACION] {pdf.name}")
                skipped += 1
                continue

            if title in matched:
                print(f"[DUPLICADO] {pdf.name}")
                skipped += 1
                continue

            matched.add(title)

            book = read_pdf(pdf)
            book = resolve_toc(pdf, title, book)

            ficha = vault / "02 Biblioteca" / f"{title}.md"

            folder = vault / "14 Capítulos" / title
            index = folder / "Índice.md"

            cover = vault / "17 Portadas" / f"{title}.png"

            print(f"\n[LIBRO] {title}")
            print(f"  Paginas: {book['pages']}")
            print(f"  Entradas: {len(book['toc'])}")
            print(f"  Ficha existente: {ficha.exists()}")
            print(f"  Indice existente: {index.exists()}")
            print(f"  Origen indice: {book['toc_source']}")
            print(f"  Paginas pendientes: {book['toc_unresolved']}")

            if not book["toc"]:
                print("  ADVERTENCIA: Sin indice interno")

            if not apply:
                continue

            content = generate_index(
                title=title,
                pdf_path=pdf,
                toc=book["toc"],
                pages=book["pages"],
                vault=vault,
            )

            created = write_note(index, content)

            extract_cover(pdf, cover)
            updated = update_book(vault=vault, title=title, pdf=pdf, book=book)

            if updated:
                print("  [OK] Ficha bibliografica actualizada")
            else:
                print("  [OK] Ficha bibliografica sin cambios")
            if created:
                imported += 1
                print("  [OK] Indice generado")
            else:
                skipped += 1
                print("  [OMITIDO] Indice existente")

            print("  [OK] Portada disponible")

        except Exception as error:
            errors += 1
            print(f"[ERROR] {pdf.name}: {error}")

    print("\n" + "=" * 50)
    print(f"Libros relacionados: {len(matched)}")
    print(f"Indices nuevos: {imported}")
    print(f"Omitidos: {skipped}")
    print(f"Errores: {errors}")
