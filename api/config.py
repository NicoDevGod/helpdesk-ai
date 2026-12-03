"""Settings read from environment variables. Nothing secret has a default."""

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    guides_dir: Path = ROOT / "corpus" / "guides"
    # The multilingual L12 scores slightly higher but needs ~700 MB loaded: it does not
    # fit Render's 512 MB (docs/adr/ADR-002-embeddings.md).
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    # Small batches and one thread keep the embedding peak flat on Render's 512 MB
    # (lesson from the RAG chatbot, see docs/adr/ADR-001-stack-y-hosting.md).
    retrieval_mode: str = "hybrid"  # "hybrid" (default) or "vector"
    embed_batch_size: int = 2
    embed_threads: int = 1
    cache_dir: Path = ROOT / ".cache" / "fastembed"
    top_k: int = 4
    # Refuse without calling the LLM when the best match scores below this. Off by
    # default: the 3 unanswerable golden questions are too few to pick a threshold.
    min_score: float = 0.0
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"

    @classmethod
    def from_env(cls) -> "Settings":
        defaults = cls()
        return cls(
            embedding_model=os.environ.get("EMBEDDING_MODEL", defaults.embedding_model),
            retrieval_mode=os.environ.get("RETRIEVAL_MODE", defaults.retrieval_mode),
            top_k=int(os.environ.get("TOP_K", defaults.top_k)),
            min_score=float(os.environ.get("MIN_SCORE", defaults.min_score)),
            groq_api_key=os.environ.get("GROQ_API_KEY") or None,
            groq_model=os.environ.get("GROQ_MODEL", defaults.groq_model),
        )
