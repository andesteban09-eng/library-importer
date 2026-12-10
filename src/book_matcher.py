import unicodedata
from pathlib import Path

BOOK_MAPPING = {
    "algebralineal": "Álgebra Lineal",
    "clean architecture": "Clean Architecture",
    "diseno de aplicaciones mediante": "Designing Data-Intensive Applications",
    "effective java": "Effective Java",
    "el lenguaje de programacion rust": "The Rust Programming Language",
    "eloquent javascript": "Eloquent JavaScript",
    "go programming languaje": "The Go Programming Language",
    "learning go": "Learning Go",
    "lenguaje programacion c": "The C Programming Language",
    "metodologia de la programacion": "Metodología de la programación",
    "php 6 and mysql 5": "PHP 6 and MySQL 5 for Dynamic Web Sites",
    "progit": "Pro Git",
    "python crash course": "Python Crash Course",
    "r para ciencia de datos": "R para Ciencia de Datos",
    "software engineering": "Software Engineering - Pressman",
    "the phoenix project": "The Phoenix Project",
    "the pragmatic programmer": "The Pragmatic Programmer",
    "the robert c martin clean code": "Clean Code Collection",
}


def normalize_filename(filename: str) -> str:
    filename = unicodedata.normalize("NFKD", filename)

    filename = "".join(char for char in filename if not unicodedata.combining(char))

    return " ".join(filename.lower().replace("_", " ").split())


def match_book(file: Path) -> str | None:
    filename = normalize_filename(file.stem)

    for prefix, title in BOOK_MAPPING.items():
        if filename.startswith(prefix):
            return title

    return None
