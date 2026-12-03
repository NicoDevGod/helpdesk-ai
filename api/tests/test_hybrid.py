import numpy as np
import pytest

from api.bm25 import BM25
from api.retrieval import KeywordRetriever, reciprocal_rank_fusion
from api.tests.fakes import GUIDES, real_retriever
from ingest.chunker import chunk_directory


def test_bm25_scores_the_document_with_the_term_higher():
    bm25 = BM25([["router", "luz"], ["cable", "red"], ["otro"]])
    scores = bm25.scores(["luz"])
    assert scores[0] > 0 and scores[1] == 0 and scores[2] == 0


def test_bm25_unknown_terms_score_zero():
    assert BM25([["a"], ["b"]]).scores(["zzz"]).sum() == 0


def test_bm25_rarer_terms_weigh_more():
    bm25 = BM25([["comun", "raro"], ["comun"], ["comun"]])
    assert bm25.scores(["raro"])[0] > bm25.scores(["comun"])[0]


def test_bm25_prefers_the_shorter_document_for_equal_counts():
    bm25 = BM25([["luz"], ["luz", "x", "y", "z", "w", "v"]])
    scores = bm25.scores(["luz"])
    assert scores[0] > scores[1]


def test_rrf_favours_items_ranked_by_both_lists():
    fused = reciprocal_rank_fusion([[1, 2, 3], [3, 4, 1]])
    assert max(fused, key=fused.get) in {1, 3}
    assert fused[1] > fused[2] and fused[3] > fused[4]


def test_rrf_scores_depend_on_position_only():
    fused = reciprocal_rank_fusion([[7, 8, 9]])
    assert fused[7] > fused[8] > fused[9]
    assert fused[7] == pytest.approx(1 / 61)


def test_keyword_retriever_drops_fragments_with_no_match():
    retriever = KeywordRetriever(chunk_directory(GUIDES))
    hits = retriever.search("zzzzqqqq", 4)
    assert hits == []


def test_keyword_retriever_finds_the_exact_ip_token():
    retriever = KeywordRetriever(chunk_directory(GUIDES))
    guides = {hit.chunk.guide_id for hit in retriever.search("IP 169.254 sin dirección", 4)}
    assert "G-10" in guides or "G-15" in guides


def test_keyword_retriever_finds_the_los_acronym():
    retriever = KeywordRetriever(chunk_directory(GUIDES))
    top = retriever.search("luz LOS", 3)
    assert {hit.chunk.guide_id for hit in top} & {"G-02", "G-03"}


def test_hybrid_returns_k_hits_sorted_by_fused_score_with_similarity():
    hits = real_retriever("hybrid").search("ping continuo para ver cortes", 5)
    assert len(hits) == 5
    scores = [hit.score for hit in hits]
    assert scores == sorted(scores, reverse=True)
    assert all(-1.0 <= hit.similarity <= 1.0 for hit in hits)


def test_hybrid_finds_a_rare_exact_term():
    hits = real_retriever("hybrid").search("IPv6", 4)
    assert any(hit.chunk.guide_id == "G-26" for hit in hits)


@pytest.mark.parametrize("mode", ["hybrid", "vector"])
def test_both_modes_return_distinct_fragments(mode):
    hits = real_retriever(mode).search("router sin internet", 6)
    ids = [hit.chunk.id for hit in hits]
    assert len(ids) == len(set(ids))
    assert isinstance(hits[0].score, float) and not np.isnan(hits[0].score)
