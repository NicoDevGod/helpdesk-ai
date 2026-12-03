"""Find the guide fragments that best match a question."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from ingest.chunker import Chunk


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class Embedder(Protocol):
    def embed_passages(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


class Retriever(Protocol):
    size: int

    def search(self, query: str, k: int) -> list[Hit]: ...


def _normalize(vectors: np.ndarray) -> np.ndarray:
    return vectors / np.linalg.norm(vectors, axis=-1, keepdims=True)


class FastEmbedEmbedder:
    """ONNX embeddings through FastEmbed. The import is lazy so tests stay light."""

    def __init__(self, model_name: str, batch_size: int, threads: int, cache_dir: Path):
        from fastembed import TextEmbedding

        self._model = TextEmbedding(
            model_name=model_name, threads=threads, cache_dir=str(cache_dir)
        )
        self._batch_size = batch_size

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        vectors = self._model.passage_embed(texts, batch_size=self._batch_size)
        return _normalize(np.array(list(vectors)))

    def embed_query(self, text: str) -> np.ndarray:
        return _normalize(np.array(next(iter(self._model.query_embed([text])))))


class InMemoryRetriever:
    """Cosine search over a matrix held in RAM. Fine for a few hundred fragments;
    the pgvector retriever replaces it behind the same interface (HD-1.2)."""

    def __init__(self, chunks: list[Chunk], embedder: Embedder):
        self._chunks = chunks
        self._embedder = embedder
        self._matrix = embedder.embed_passages([chunk.text for chunk in chunks])
        self.size = len(chunks)

    def search(self, query: str, k: int) -> list[Hit]:
        scores = self._matrix @ self._embedder.embed_query(query)
        order = np.argsort(-scores)[:k]
        return [Hit(chunk=self._chunks[i], score=float(scores[i])) for i in order]
