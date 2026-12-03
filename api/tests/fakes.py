"""Test doubles: a deterministic word-hashing embedder and a scripted LLM."""

import re
import zlib
from collections.abc import Iterator
from pathlib import Path

import numpy as np

from api.retrieval import HybridRetriever, VectorRetriever
from ingest.chunker import chunk_directory

GUIDES = Path(__file__).resolve().parents[2] / "corpus" / "guides"
DIM = 512


class HashingEmbedder:
    """Bag-of-words vectors: lexical overlap only, but stable and instant."""

    def _vector(self, text: str) -> np.ndarray:
        vector = np.zeros(DIM)
        for word in re.findall(r"\w+", text.lower()):
            vector[zlib.crc32(word.encode()) % DIM] += 1.0
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        return np.array([self._vector(text) for text in texts])

    def embed_query(self, text: str) -> np.ndarray:
        return self._vector(text)


class ScriptedLLM:
    """Streams a fixed answer in pieces and remembers the messages it received."""

    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.received: list[dict] = []

    def stream(self, messages: list[dict]) -> Iterator[str]:
        self.received = messages
        yield from self.tokens


class BrokenLLM:
    def stream(self, messages: list[dict]) -> Iterator[str]:
        yield "Empiezo"
        raise RuntimeError("clave inválida: secreto-que-no-debe-salir")


def real_retriever(mode: str = "hybrid"):
    retriever = HybridRetriever if mode == "hybrid" else VectorRetriever
    return retriever(chunk_directory(GUIDES), HashingEmbedder())
