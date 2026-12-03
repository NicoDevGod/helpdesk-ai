"""Retrieval metrics. Pure functions: no model, no I/O, easy to test."""

from collections.abc import Sequence


def ranked_guides(chunk_guides: Sequence[str], order: Sequence[int]) -> list[str]:
    """Guide ids in rank order, keeping only the first (best) chunk of each guide."""
    seen: list[str] = []
    for index in order:
        guide = chunk_guides[index]
        if guide not in seen:
            seen.append(guide)
    return seen


def hit_at_k(ranked: Sequence[str], sources: Sequence[str], k: int) -> bool:
    """True if any expected guide is among the top-k distinct guides."""
    return any(guide in sources for guide in ranked[:k])


def recall_at_k(ranked: Sequence[str], sources: Sequence[str], k: int) -> float:
    """Fraction of the expected guides found in the top-k."""
    if not sources:
        return 0.0
    return sum(guide in ranked[:k] for guide in sources) / len(sources)


def reciprocal_rank(ranked: Sequence[str], sources: Sequence[str]) -> float:
    for position, guide in enumerate(ranked, start=1):
        if guide in sources:
            return 1.0 / position
    return 0.0


def summarize(rows: Sequence[dict], ks: Sequence[int]) -> dict:
    """Aggregate per-question results, which hold `hits`, `recalls` and `rr`."""
    count = len(rows)
    if count == 0:
        return {"n": 0}
    summary: dict = {"n": count, "mrr": sum(r["rr"] for r in rows) / count}
    for k in ks:
        summary[f"hit@{k}"] = sum(r["hits"][k] for r in rows) / count
        summary[f"recall@{k}"] = sum(r["recalls"][k] for r in rows) / count
    return summary
