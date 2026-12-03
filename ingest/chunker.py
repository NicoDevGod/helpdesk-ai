"""Split corpus guides into chunks that keep their source, so answers can cite them."""

import re
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 1200


@dataclass(frozen=True)
class Chunk:
    id: str
    guide_id: str
    title: str
    lang: str
    section: str
    text: str


def parse_guide(text: str) -> tuple[dict[str, str], str]:
    """Return the YAML-ish front matter as a dict and the markdown body."""
    text = text.replace("\r\n", "\n")
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        raise ValueError("falta el encabezado YAML")
    pairs = (line.split(":", 1) for line in match.group(1).splitlines())
    meta = {key.strip(): value.strip() for key, value in pairs}
    return meta, text[match.end() :]


def split_sections(body: str) -> list[tuple[str, str]]:
    """Split a body on level-2 headings. Text before the first one is the intro."""
    sections: list[tuple[str, list[str]]] = [("Introducción", [])]
    for line in body.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif not line.startswith("# "):
            sections[-1][1].append(line)
    cleaned = [(name, "\n".join(lines).strip()) for name, lines in sections]
    return [(name, content) for name, content in cleaned if content]


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split on blank lines so a list or table is never cut in half."""
    pieces: list[str] = []
    current = ""
    for paragraph in re.split(r"\n\s*\n", text):
        if current and len(current) + len(paragraph) + 2 > max_chars:
            pieces.append(current)
            current = paragraph
        else:
            current = f"{current}\n\n{paragraph}" if current else paragraph
    if current:
        pieces.append(current)
    return pieces


def chunk_guide(text: str) -> list[Chunk]:
    meta, body = parse_guide(text)
    chunks: list[Chunk] = []
    for section, content in split_sections(body):
        for piece in split_long(content):
            header = f"{meta['titulo']} / {section}"
            chunks.append(
                Chunk(
                    id=f"{meta['id']}#{len(chunks) + 1}",
                    guide_id=meta["id"],
                    title=meta["titulo"],
                    lang=meta["idioma"],
                    section=section,
                    text=f"{header}\n{piece}",
                )
            )
    return chunks


def chunk_directory(directory: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(directory.glob("*.md")):
        chunks.extend(chunk_guide(path.read_text(encoding="utf-8")))
    return chunks
