"""Find the guide fragments that best match a question."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from api.bm25 import BM25
from api.text import detect_language, tokenize
from ingest.chunker import Chunk

RRF_K = 60  # the usual constant from the original reciprocal rank fusion paper


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float  # what the ranking used: cosine, BM25 or fused rank score
    similarity: float  # cosine to the question (0.0 when no embeddings are involved)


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


def reciprocal_rank_fusion(rankings: list[list[int]], k: int = RRF_K) -> dict[int, float]:
    """Merge ranked lists of chunk indexes. Only positions count, so scores of different
    kinds (cosine, BM25) never need to be calibrated against each other."""
    fused: dict[int, float] = {}
    for ranking in rankings:
        for position, index in enumerate(ranking, start=1):
            fused[index] = fused.get(index, 0.0) + 1.0 / (k + position)
    return fused


class VectorRetriever:
    """Cosine search over a matrix held in RAM. Fine for a few hundred fragments; the
    pgvector retriever replaces it behind the same interface (HD-1.2)."""

    def __init__(self, chunks: list[Chunk], embedder: Embedder):
        self._chunks = chunks
        self._embedder = embedder
        self._matrix = embedder.embed_passages([chunk.text for chunk in chunks])
        self.size = len(chunks)

    def similarities(self, query: str) -> np.ndarray:
        return self._matrix @ self._embedder.embed_query(query)

    def search(self, query: str, k: int) -> list[Hit]:
        scores = self.similarities(query)
        order = np.argsort(-scores)[:k]
        return [Hit(self._chunks[i], float(scores[i]), float(scores[i])) for i in order]


class KeywordRetriever:
    """BM25 over stemmed, accent-folded tokens. Each fragment is tokenized in its own
    language and the question in its detected language."""

    def __init__(self, chunks: list[Chunk]):
        self._chunks = chunks
        self._bm25 = BM25([tokenize(chunk.text, chunk.lang) for chunk in chunks])
        self.size = len(chunks)

    def keyword_scores(self, query: str) -> np.ndarray:
        return self._bm25.scores(tokenize(query, detect_language(query)))

    def search(self, query: str, k: int) -> list[Hit]:
        scores = self.keyword_scores(query)
        order = [i for i in np.argsort(-scores)[:k] if scores[i] > 0]
        return [Hit(self._chunks[i], float(scores[i]), 0.0) for i in order]


class HybridRetriever:
    """Vector and keyword rankings merged with reciprocal rank fusion."""

    def __init__(self, chunks: list[Chunk], embedder: Embedder):
        self._chunks = chunks
        self._vector = VectorRetriever(chunks, embedder)
        self._keyword = KeywordRetriever(chunks)
        self.size = len(chunks)

    def search(self, query: str, k: int) -> list[Hit]:
        similarities = self._vector.similarities(query)
        keywords = self._keyword.keyword_scores(query)
        by_vector = list(np.argsort(-similarities))
        by_keyword = [int(i) for i in np.argsort(-keywords) if keywords[i] > 0]
        fused = reciprocal_rank_fusion([[int(i) for i in by_vector], by_keyword])
        order = sorted(fused, key=lambda i: -fused[i])[:k]
        return [Hit(self._chunks[i], fused[i], float(similarities[i])) for i in order]
