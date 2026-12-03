"""Measure how well retrieval finds the right guide for each golden question.

Usage: python -m eval.retrieval_eval --model sentence-transformers/all-MiniLM-L6-v2
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np

from eval.metrics import hit_at_k, ranked_guides, recall_at_k, reciprocal_rank, summarize
from ingest.chunker import chunk_directory

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "eval" / "golden_set.jsonl"
GUIDES = ROOT / "corpus" / "guides"
RESULTS = ROOT / "eval" / "results"
CACHE = ROOT / ".cache" / "fastembed"


def load_questions() -> list[dict]:
    lines = GOLDEN.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def embed(model_name: str, chunks, questions, batch_size: int):
    from fastembed import TextEmbedding

    model = TextEmbedding(model_name=model_name, cache_dir=str(CACHE))
    started = time.perf_counter()
    passages = np.array(list(model.passage_embed([c.text for c in chunks], batch_size=batch_size)))
    queries = np.array(list(model.query_embed([q["question"] for q in questions])))
    seconds = time.perf_counter() - started
    passages /= np.linalg.norm(passages, axis=1, keepdims=True)
    queries /= np.linalg.norm(queries, axis=1, keepdims=True)
    return passages, queries, seconds


def evaluate(model_name: str, ks: list[int], batch_size: int) -> dict:
    chunks = chunk_directory(GUIDES)
    questions = load_questions()
    chunk_guides = [c.guide_id for c in chunks]
    guide_lang = {c.guide_id: c.lang for c in chunks}

    passages, queries, seconds = embed(model_name, chunks, questions, batch_size)
    scores = queries @ passages.T

    answerable, misses, top1_answerable, top1_unanswerable = [], [], [], []
    for question, row in zip(questions, scores, strict=True):
        order = np.argsort(-row)
        ranked = ranked_guides(chunk_guides, order)
        top1 = float(row[order[0]])
        if question["kind"] == "no_answer":
            top1_unanswerable.append(top1)
            continue
        top1_answerable.append(top1)
        sources = question["sources"]
        result = {
            "id": question["id"],
            "lang": question["lang"],
            "kind": question["kind"],
            "cross_lingual": all(guide_lang[s] != question["lang"] for s in sources),
            "hits": {k: hit_at_k(ranked, sources, k) for k in ks},
            "recalls": {k: recall_at_k(ranked, sources, k) for k in ks},
            "rr": reciprocal_rank(ranked, sources),
            "top": ranked[: max(ks)],
        }
        answerable.append(result)
        if not result["hits"][ks[0]]:
            misses.append(
                {
                    "id": question["id"],
                    "question": question["question"],
                    "expected": sources,
                    "got": ranked[: ks[0]],
                }
            )

    def where(predicate):
        return summarize([r for r in answerable if predicate(r)], ks)

    return {
        "model": model_name,
        "chunks": len(chunks),
        "embed_seconds": round(seconds, 1),
        "overall": summarize(answerable, ks),
        "es": where(lambda r: r["lang"] == "es"),
        "en": where(lambda r: r["lang"] == "en"),
        "en_to_es_only": where(lambda r: r["cross_lingual"]),
        "single": where(lambda r: r["kind"] == "single"),
        "multi": where(lambda r: r["kind"] == "multi"),
        "top1_score_answerable": round(float(np.mean(top1_answerable)), 3),
        "top1_score_no_answer": round(float(np.mean(top1_unanswerable)), 3),
        "misses": misses,
    }


def show(report: dict, ks: list[int]) -> None:
    print(
        f"\n=== {report['model']} ({report['chunks']} fragmentos, {report['embed_seconds']} s) ==="
    )
    for name in ("overall", "es", "en", "en_to_es_only", "single", "multi"):
        part = report[name]
        cells = "  ".join(f"hit@{k}={part.get(f'hit@{k}', 0):.2f}" for k in ks)
        print(f"{name:14} n={part['n']:<3} {cells}  mrr={part.get('mrr', 0):.2f}")
    print(
        f"top-1 medio: con respuesta={report['top1_score_answerable']}  "
        f"sin respuesta={report['top1_score_no_answer']}"
    )
    print(f"fallos en hit@{ks[0]}: {len(report['misses'])}")
    for miss in report["misses"]:
        print(f"  {miss['id']}: esperaba {miss['expected']}, obtuvo {miss['got']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--k", type=int, nargs="+", default=[4, 6])
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()

    report = evaluate(args.model, args.k, args.batch_size)
    show(report, args.k)
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / (args.model.split("/")[-1] + ".json")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
