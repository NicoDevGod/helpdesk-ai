import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "eval" / "golden_set.jsonl"
GUIDES = ROOT / "corpus" / "guides"

KINDS = {"single", "multi", "partial", "no_answer"}
FIELDS = {"id", "lang", "kind", "question", "expected", "facts", "sources", "reviewed"}


def load() -> list[dict]:
    lines = GOLDEN.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def guide_ids() -> set[str]:
    return {path.name.split("-")[0] + "-" + path.name.split("-")[1] for path in GUIDES.glob("*.md")}


def test_has_fifty_questions():
    assert len(load()) == 50


def test_every_row_has_the_required_fields():
    for row in load():
        assert FIELDS == set(row), row["id"]
        assert row["kind"] in KINDS, row["id"]
        assert row["lang"] in {"es", "en"}, row["id"]
        assert row["question"].strip() and row["expected"].strip(), row["id"]


def test_ids_are_unique():
    ids = [row["id"] for row in load()]
    assert len(ids) == len(set(ids))


def test_at_least_twenty_percent_in_english():
    rows = load()
    english = sum(row["lang"] == "en" for row in rows)
    assert english / len(rows) >= 0.2


def test_sources_exist_in_the_corpus():
    known = guide_ids()
    for row in load():
        for source in row["sources"]:
            assert source in known, f"{row['id']} cita {source}, que no existe"


def test_answerable_questions_have_sources_and_facts():
    for row in load():
        if row["kind"] == "no_answer":
            assert row["sources"] == [], row["id"]
        else:
            assert row["sources"], row["id"]
        assert len(row["facts"]) >= 2, row["id"]


def test_multi_questions_cite_more_than_one_guide():
    for row in load():
        if row["kind"] == "multi":
            assert len(row["sources"]) >= 2, row["id"]


def test_set_covers_a_wide_range_of_guides():
    cited = {source for row in load() for source in row["sources"]}
    assert len(cited) >= 25
