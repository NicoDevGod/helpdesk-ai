from api.rag import (
    NO_INFO,
    answer_events,
    build_messages,
    cited_guides,
)
from api.tests.fakes import BrokenLLM, ScriptedLLM, real_retriever
from api.text import detect_language

QUESTION = "El ONT tiene la luz LOS encendida, ¿qué hago?"


def run(llm, question=QUESTION, history=None, min_score=0.0):
    return list(answer_events(question, history or [], real_retriever(), llm, 4, min_score))


def names(events):
    return [name for name, _ in events]


def test_llm_flow_sends_citations_then_tokens_then_done():
    events = run(ScriptedLLM(["Revisa la fibra ", "[G-03]."]))
    assert names(events) == ["citations", "token", "token", "done"]
    done = events[-1][1]
    assert done["answer"] == "Revisa la fibra [G-03]."
    assert done["mode"] == "llm"


def test_only_guides_present_in_the_context_count_as_cited():
    hits = real_retriever().search(QUESTION, 4)
    in_context = hits[0].chunk.guide_id
    present = {hit.chunk.guide_id for hit in hits}
    outside = next(f"G-{i:02d}" for i in range(1, 31) if f"G-{i:02d}" not in present)
    answer = f"Mira [{in_context}] y también [{outside}], que no estaba en el contexto."
    assert cited_guides(answer, hits) == [in_context]


def test_prompt_has_context_history_and_question_in_order():
    hits = real_retriever().search(QUESTION, 4)
    history = [{"role": "user", "content": "hola"}, {"role": "assistant", "content": "buenas"}]
    messages = build_messages(QUESTION, history, hits)
    assert [m["role"] for m in messages] == ["system", "user", "assistant", "user"]
    assert hits[0].chunk.id in messages[0]["content"]
    assert messages[-1]["content"] == QUESTION


def test_below_min_score_refuses_without_calling_the_llm():
    llm = ScriptedLLM(["no debería llamarse"])
    events = run(llm, min_score=0.99)
    assert names(events) == ["citations", "token", "done"]
    assert events[-1][1]["mode"] == "refused"
    assert events[-1][1]["answer"] == NO_INFO["es"]
    assert llm.received == []


def test_refusal_follows_the_language_of_the_question():
    events = run(ScriptedLLM([]), question="How do I reboot a router?", min_score=0.99)
    assert events[-1][1]["answer"] == NO_INFO["en"]


def test_without_llm_it_answers_extractively_from_the_best_fragment():
    events = run(None)
    done = events[-1][1]
    assert done["mode"] == "extractive"
    assert done["cited"]


def test_llm_failure_becomes_a_generic_error_event():
    events = run(BrokenLLM())
    assert names(events)[-1] == "error"
    assert "secreto" not in str(events[-1][1])


def test_detect_language():
    assert detect_language("¿Cómo reinicio el router?") == "es"
    assert detect_language("How do I reboot the router?") == "en"
