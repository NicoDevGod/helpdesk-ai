from api.tests.fakes import real_retriever


def test_search_returns_k_hits_sorted_by_score():
    hits = real_retriever().search("luz LOS encendida en el ONT", 4)
    assert len(hits) == 4
    scores = [hit.score for hit in hits]
    assert scores == sorted(scores, reverse=True)


def test_best_hit_is_the_expected_guide():
    hits = real_retriever().search("el ONT tiene la luz LOS encendida sin señal óptica", 4)
    assert hits[0].chunk.guide_id in {"G-02", "G-03"}


def test_hits_keep_the_chunk_source():
    hit = real_retriever().search("ping continuo 8.8.8.8", 1)[0]
    assert hit.chunk.id.startswith(hit.chunk.guide_id + "#")
    assert hit.chunk.title and hit.chunk.section
