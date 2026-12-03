import json
import logging
from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse

from api.config import Settings
from api.llm import LLM, GroqLLM
from api.rag import answer_events
from api.retrieval import FastEmbedEmbedder, HybridRetriever, Retriever, VectorRetriever
from api.schemas import AskRequest
from ingest.chunker import chunk_directory

log = logging.getLogger("helpdesk")


def build_defaults(settings: Settings) -> tuple[Retriever, LLM | None]:
    embedder = FastEmbedEmbedder(
        settings.embedding_model,
        settings.embed_batch_size,
        settings.embed_threads,
        settings.cache_dir,
    )
    kind = HybridRetriever if settings.retrieval_mode == "hybrid" else VectorRetriever
    retriever = kind(chunk_directory(settings.guides_dir), embedder)
    llm = GroqLLM(settings.groq_api_key, settings.groq_model) if settings.groq_api_key else None
    return retriever, llm


def sse(event: str, data: object) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def create_app(
    retriever: Retriever | None = None,
    llm: LLM | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    """Pass a retriever (and optionally an llm) to skip loading the real models, as tests do."""
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if retriever is not None:
            app.state.retriever, app.state.llm = retriever, llm
        else:
            app.state.retriever, app.state.llm = build_defaults(settings)
        log.info("Listo: %d fragmentos, modo %s", app.state.retriever.size, mode(app))
        yield

    def mode(app: FastAPI) -> str:
        return "llm" if app.state.llm is not None else "extractive"

    app = FastAPI(title="HelpDesk AI", lifespan=lifespan)

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "chunks": app.state.retriever.size,
            "mode": mode(app),
            "retrieval": settings.retrieval_mode,
            "embedding_model": settings.embedding_model,
        }

    @app.post("/ask")
    def ask(request: AskRequest):
        events = answer_events(
            request.question,
            [message.model_dump() for message in request.history],
            app.state.retriever,
            app.state.llm,
            request.k or settings.top_k,
            settings.min_score,
        )
        if request.stream:
            return StreamingResponse(
                (sse(event, data) for event, data in events), media_type="text/event-stream"
            )
        return collect(events)

    return app


def collect(events: Iterator[tuple[str, object]]) -> dict:
    """Non-streaming reply: the same events folded into one JSON body."""
    body: dict = {}
    for event, data in events:
        if event == "citations":
            body["citations"] = data
        elif event == "done":
            body.update(data)
        elif event == "error":
            raise HTTPException(status_code=502, detail=data)
    return body


app = create_app()
