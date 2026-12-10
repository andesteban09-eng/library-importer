from pathlib import Path
import re
import yaml


def read_note(path: Path) -> tuple[dict, str]:

    content = path.read_text(encoding="utf-8-sig")

    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, flags=re.DOTALL)

    if not match:
        return {}, content

    metadata = yaml.safe_load(match.group(1)) or {}

    if not isinstance(metadata, dict):
        raise ValueError("Propiedades YAML invalidas")

    body = content[match.end() :]

    return metadata, body


def save_note(path: Path, metadata: dict, body: str) -> bool:

    properties = yaml.safe_dump(
        metadata, allow_unicode=True, sort_keys=False, default_flow_style=False
    )

    content = "---\n" + properties + "---\n" + body

    if path.exists():
        previous = path.read_text(encoding="utf-8-sig")

        if previous == content:
            return False

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(".md.tmp")

    temporary.write_text(content, encoding="utf-8")

    temporary.replace(path)

    return True
