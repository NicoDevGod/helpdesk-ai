import pytest

from eval.metrics import hit_at_k, ranked_guides, recall_at_k, reciprocal_rank, summarize


def test_ranked_guides_keeps_first_chunk_of_each_guide():
    chunk_guides = ["G-01", "G-01", "G-02", "G-03"]
    assert ranked_guides(chunk_guides, [1, 0, 3, 2]) == ["G-01", "G-03", "G-02"]


def test_hit_at_k_counts_distinct_guides_not_chunks():
    ranked = ["G-01", "G-02", "G-03"]
    assert hit_at_k(ranked, ["G-03"], 3)
    assert not hit_at_k(ranked, ["G-03"], 2)


def test_recall_at_k_for_multi_source_questions():
    ranked = ["G-01", "G-02", "G-03"]
    assert recall_at_k(ranked, ["G-01", "G-03"], 2) == 0.5
    assert recall_at_k(ranked, ["G-01", "G-03"], 3) == 1.0
    assert recall_at_k(ranked, [], 3) == 0.0


def test_reciprocal_rank():
    assert reciprocal_rank(["G-05", "G-01"], ["G-01"]) == 0.5
    assert reciprocal_rank(["G-05"], ["G-01"]) == 0.0


def test_summarize_averages_rows():
    rows = [
        {"hits": {4: True}, "recalls": {4: 1.0}, "rr": 1.0},
        {"hits": {4: False}, "recalls": {4: 0.0}, "rr": 0.0},
    ]
    summary = summarize(rows, [4])
    assert summary["n"] == 2
    assert summary["hit@4"] == 0.5
    assert summary["mrr"] == pytest.approx(0.5)
    assert summarize([], [4]) == {"n": 0}
