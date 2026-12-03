from pathlib import Path

import pytest

from ingest.chunker import MAX_CHARS, chunk_directory, chunk_guide, split_long

GUIDES = Path(__file__).resolve().parents[2] / "corpus" / "guides"

SAMPLE = """---
id: G-99
titulo: Guía de prueba
idioma: es
tipo: guia
origen: prueba
estado: borrador
---

# Guía de prueba

Introducción corta.

## Primera sección
Texto uno.

## Segunda sección
Texto dos.
"""


def test_chunks_keep_their_source_and_header():
    chunks = chunk_guide(SAMPLE)
    assert [c.id for c in chunks] == ["G-99#1", "G-99#2", "G-99#3"]
    assert {c.guide_id for c in chunks} == {"G-99"}
    assert chunks[1].section == "Primera sección"
    assert chunks[1].text.startswith("Guía de prueba / Primera sección\n")


def test_missing_front_matter_is_rejected():
    with pytest.raises(ValueError):
        chunk_guide("# Sin encabezado\n\nTexto.")


def test_long_text_splits_on_blank_lines_only():
    paragraphs = ["- paso " + "x" * 400 for _ in range(6)]
    pieces = split_long("\n\n".join(paragraphs))
    assert len(pieces) > 1
    assert all(len(piece) <= MAX_CHARS for piece in pieces)
    assert "\n\n".join(pieces) == "\n\n".join(paragraphs)


def test_all_real_guides_are_chunked():
    chunks = chunk_directory(GUIDES)
    assert {c.guide_id for c in chunks} == {f"G-{i:02d}" for i in range(1, 31)}
    assert all(c.text.strip() for c in chunks)
    assert len({c.id for c in chunks}) == len(chunks)
