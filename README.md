# LibraryImporter

A modular Python tool for extracting, normalizing, and organizing PDF document structures, with initial integration for Obsidian.

## Features

- Recursive PDF discovery.
- Document metadata extraction.
- SHA-256 document identification.
- Cover image extraction.
- Embedded table of contents extraction.
- Alternative table of contents reconstruction.
- Printed-to-physical page mapping.
- Heading normalization and deduplication.
- Markdown and YAML generation.
- Safe document updates.
- Dry-run execution mode.

## Architecture

The project separates document discovery, extraction, transformation, validation, and persistence into independent modules.

## Installation

```bash
python -m venv .venv
pip install -r requirements.txt
```

## Usage

Diagnostic mode:

```bash
python main.py "path/to/obsidian/vault"
```

Import mode:

```bash
python main.py "path/to/obsidian/vault" --apply
```

## Roadmap

- [x] PDF discovery and metadata extraction.
- [x] Table of contents reconstruction.
- [x] Page mapping and normalization.
- [x] Obsidian integration.
- [x] Safe index updates.
- [ ] Chapter classification.
- [ ] Automatic chapter note generation.
- [ ] Configurable extraction strategies.
- [ ] Automated testing.
- [ ] Independent document processing API.
- [ ] Python package distribution.

## Project status

Under active development.

The current implementation includes extraction strategies tailored to specific PDF editions.

## Author

Anderson Esteban Peña Romero

## License

Pending license review.