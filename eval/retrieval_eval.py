"""Measure how well retrieval finds the right guide for each golden question.

Uses the same retrievers as the API. Two views of every metric:
- fragments: the top-k *fragments*, which is what the LLM actually receives;
- guides: the top-k *distinct guides*, a more generous view kept for comparison with
  the first baseline.

Usage: python -m eval.retrieval_eval --mode hybrid
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np

from api.retrieval import (
    FastEmbedEmbedder,
    HybridRetriever,
    KeywordRetriever,
    Retriever,
    VectorRetriever,
)
from eval.metrics import hit_at_k, ranked_guides, recall_at_k, reciprocal_rank, summarize
from ingest.chunker import chunk_directory

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "eval" / "golden_set.jsonl"
GUIDES = ROOT / "corpus" / "guides"
RESULTS = ROOT / "eval" / "results"
CACHE = ROOT / ".cache" / "fastembed"
MODES = ("vector", "keyword", "hybrid")


def load_questions() -> list[dict]:
    lines = GOLDEN.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def build(mode: str, model_name: str, chunks) -> Retriever:
    if mode == "keyword":
        return KeywordRetriever(chunks)
    embedder = FastEmbedEmbedder(model_name, batch_size=2, threads=1, cache_dir=CACHE)
    return (VectorRetriever if mode == "vector" else HybridRetriever)(chunks, embedder)


def score_ranking(ranked: list[str], sources: list[str], ks: list[int]) -> dict:
    return {
        "hits": {k: hit_at_k(ranked, sources, k) for k in ks},
        "recalls": {k: recall_at_k(ranked, sources, k) for k in ks},
        "rr": reciprocal_rank(ranked, sources),
    }


def evaluate(mode: str, model_name: str, ks: list[int]) -> dict:
    chunks = chunk_directory(GUIDES)
    questions = load_questions()
    guide_lang = {c.guide_id: c.lang for c in chunks}

    started = time.perf_counter()
    retriever = build(mode, model_name, chunks)
    build_seconds = time.perf_counter() - started

    rows, misses, best_answerable, best_unanswerable, latencies = [], [], [], [], []
    for question in questions:
        t0 = time.perf_counter()
        hits = retriever.search(question["question"], len(chunks))
        latencies.append((time.perf_counter() - t0) * 1000)
        by_fragment = [hit.chunk.guide_id for hit in hits]
        by_guide = ranked_guides(by_fragment, range(len(by_fragment)))
        best = max((hit.similarity for hit in hits), default=0.0)

        if question["kind"] == "no_answer":
            best_unanswerable.append(best)
            continue
        best_answerable.append(best)
        sources = question["sources"]
        row = {
            "id": question["id"],
            "lang": question["lang"],
            "kind": question["kind"],
            "cross_lingual": all(guide_lang[s] != question["lang"] for s in sources),
            **score_ranking(by_fragment, sources, ks),
            "g": score_ranking(by_guide, sources, ks),
        }
        rows.append(row)
        if not row["hits"][ks[0]]:
            misses.append(
                {
                    "id": question["id"],
                    "question": question["question"],
                    "expected": sources,
                    "got": by_fragment[: ks[0]],
                }
            )

    def where(predicate):
        return summarize([r for r in rows if predicate(r)], ks)

    return {
        "mode": mode,
        "model": model_name if mode != "keyword" else None,
        "chunks": len(chunks),
        "build_seconds": round(build_seconds, 1),
        "mean_search_ms": round(float(np.mean(latencies)), 1),
        "fragments": summarize(rows, ks),
        "guides": summarize([r["g"] for r in rows], ks),
        "es": where(lambda r: r["lang"] == "es"),
        "en": where(lambda r: r["lang"] == "en"),
        "en_to_es_only": where(lambda r: r["cross_lingual"]),
        "single": where(lambda r: r["kind"] == "single"),
        "multi": where(lambda r: r["kind"] == "multi"),
        "best_similarity_answerable": round(float(np.mean(best_answerable)), 3),
        "best_similarity_no_answer": round(float(np.mean(best_unanswerable)), 3),
        "misses": misses,
    }


def show(report: dict, ks: list[int]) -> None:
    title = f"{report['mode']} / {(report['model'] or 'sin modelo').split('/')[-1]}"
    print(
        f"\n=== {title} ({report['chunks']} fragmentos, {report['mean_search_ms']} ms/consulta) ==="
    )
    for name in ("fragments", "guides", "es", "en", "en_to_es_only", "single", "multi"):
        part = report[name]
        cells = "  ".join(f"hit@{k}={part.get(f'hit@{k}', 0):.2f}" for k in ks)
        print(f"{name:14} n={part['n']:<3} {cells}  mrr={part.get('mrr', 0):.2f}")
    print(f"fallos en hit@{ks[0]} (fragmentos): {len(report['misses'])}")
    for miss in report["misses"]:
        print(f"  {miss['id']}: esperaba {miss['expected']}, obtuvo {miss['got']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=MODES, default="hybrid")
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--k", type=int, nargs="+", default=[4, 6])
    args = parser.parse_args()

    report = evaluate(args.mode, args.model, args.k)
    show(report, args.k)
    RESULTS.mkdir(exist_ok=True)
    name = args.mode if args.mode == "keyword" else f"{args.mode}__{args.model.split('/')[-1]}"
    out = RESULTS / f"{name}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
