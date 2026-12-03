# HelpDesk AI

Asistente de soporte para técnicos de un ISP: responde con pasos de diagnóstico, **cita la fuente** y usa herramientas (tickets, estado de equipos) con confirmación. Proyecto de aprendizaje de Nicolas (NicoDevGod) que integra sus seis proyectos de IA del [portafolio](https://nicodevgod.github.io/ai-portfolio/) y suma evaluación, base de datos, autenticación y observabilidad.

Idioma de trabajo: español (documentación, commits, conversación). El código y los identificadores van en inglés.

## Reglas que no se negocian

- **Sin datos de la empresa donde trabaja Nicolas ni de clientes reales.** Solo documentos públicos o redactados desde cero; los tickets y equipos de las demos son inventados.
- **Sin secretos en el repo.** Claves (Groq, Neon) solo en variables de entorno; nunca ni de ejemplo con aspecto real.
- **Sin afirmar lo que no se sabe.** Lo que depende del modelo concreto de un equipo se marca como tal. No inventes cifras de planes gratuitos: se verifican en la página oficial.
- **El alcance manda** (`docs/scope.md`): si algo no está ahí, no se construye hasta cambiarlo ahí primero. Las decisiones técnicas van en `docs/adr/`, no en silencio.
- **Medir en el entorno real.** La memoria y la latencia se miden en Render, no en local (lección de los proyectos anteriores: 512 MB de RAM, arranque en frío de 70 a 100 s).
- **Confirma antes de acciones externas**: crear o borrar repos, desplegar, publicar, gastar cuota.

## Estructura

| Carpeta | Contenido |
|---|---|
| `api/` | Servicio FastAPI (desde la fase 1). Tests en `api/tests/` |
| `ingest/` | Carga y troceado de documentos |
| `eval/` | Set dorado y escenarios de evaluación |
| `web/` | Interfaz |
| `corpus/guides/` | Guías G-01 a G-30 (borradores sin revisar) |
| `corpus/manuals/` | Manuales públicos; cada uno registra URL de origen y licencia |
| `docs/` | `scope.md` y `adr/` |

Stack decidido en [ADR-001](docs/adr/ADR-001-stack-y-hosting.md): FastAPI, Postgres con pgvector en Neon, Groq (`openai/gpt-oss-20b`) detrás de una interfaz propia, API en Render, interfaz en GitHub Pages. Pendiente: modelo de embeddings (ADR-002, se decide en la fase 1 con el set dorado).

## Comandos (Windows)

El Python local es 3.10; el CI usa 3.12. No uses sintaxis o librerías que solo existan en 3.11 o superior sin comprobar el CI.

```bash
py -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/ruff check .
.venv/Scripts/ruff format --check .
.venv/Scripts/pytest -q
```

Para medir la recuperación (descarga modelos a `.cache/`, no necesita claves):

```bash
.venv/Scripts/python -m pip install -r requirements-eval.txt
.venv/Scripts/python -m eval.retrieval_eval --model sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

El CI (`.github/workflows/ci.yml`) corre exactamente los tres pasos de ruff y pytest en cada push. Debe quedar en verde antes de dar un ticket por cerrado.

## Convenciones

- Línea de 100 columnas, reglas `E F I B UP` de ruff (ver `pyproject.toml`).
- Cada guía del corpus lleva un encabezado YAML con `id`, `titulo`, `idioma` (`es` o `en`), `tipo`, `origen` y `estado`; `api/tests/test_corpus.py` lo valida. Una guía en estado "borrador" no se considera lista hasta que Nicolas la revise.
- Las guías citan otras guías por id (`G-07`); el test falla si el id no existe.
- Git muestra avisos de LF a CRLF: son inofensivos en este equipo.
- Cada commit va por ticket del plan (`HD-n.m`) cuando aplique.

## Estado del plan

Plan completo (7 fases, 37 tickets, unas 170 h; ruta mínima fases 0 a 3, 92 h): https://claude.ai/artifact/4uUVU5tArdJhwHDsCthf6K

Fase 0, cimientos:
- [x] HD-0.1 alcance (`docs/scope.md`)
- [x] HD-0.2 monorepo y CI
- [ ] HD-0.3 corpus: 30 guías redactadas (25 en español, 5 en inglés); faltan de 10 a 30 documentos más, sobre todo manuales públicos de fabricantes, y que Nicolas revise las guías
- [x] HD-0.4 set dorado inicial: 50 preguntas en `eval/golden_set.jsonl` (10 en inglés), todas sin revisar (`reviewed: false`); escritas por Claude desde las guías, así que son más fáciles de lo real. Reabrir cuando entren los manuales de fabricantes
- [x] HD-0.5 ADR-001

Fase 1, RAG con medición (en curso; orden cambiado respecto al plan: medir antes de elegir):
- [x] Troceo (`ingest/chunker.py`) y evaluador de recuperación (`eval/retrieval_eval.py`, `eval/metrics.py`): 160 fragmentos; MiniLM-L6 hit@4 0,94 y multilingüe L12 0,98, diferencia no significativa (47 preguntas, set fácil)
- [x] HD-1.3 parcial: [ADR-002](docs/adr/ADR-002-embeddings.md) elige all-MiniLM-L6-v2 (215 MB). El multilingüe L12 puntúa algo más pero ocupa 698 MB cargado y no cabe en Render: error de la primera versión del ADR, corregido al medir
- [x] HD-1.4 búsqueda híbrida (BM25 + vectores, RRF) por defecto, sin reranker (no cabe en Render), k = 4: [ADR-003](docs/adr/ADR-003-busqueda-hibrida.md). hit@4 por fragmentos 0,87 (vectores) → 0,98; la línea base honesta es la vista por fragmentos, no la de 4 guías distintas. Q-17 sigue fallando; no se ajustó contra ella
- [x] API offline (`api/`): `/health` y `/ask` con streaming SSE y citas, búsqueda en memoria, Groq si hay `GROQ_API_KEY` y modo extractivo si no. Probada con dobles de prueba y con el modelo real; Groq real y Render sin probar
- [ ] HD-1.2 Postgres con pgvector (Neon) e ingesta incremental por hash
- [ ] HD-1.1 API FastAPI con `/ask`, streaming y citas
- [ ] HD-1.5 reporte de calidad en CI y fidelidad con LLM como juez (necesita clave de Groq)

Metas medibles propuestas, a confirmar con la primera medición de la fase 1: hit@4 de 85 % o más, fidelidad de 0,8 o más, escenarios de agente de 80 % o más, 0 escrituras sin confirmar, p95 menor de 8 s, costo menor de US$ 0,01 por consulta, memoria menor de 450 MB.

## Cómo trabajar con Nicolas

Es técnico de TI que cambia de rumbo hacia IA, autodidacta. Explica el porqué de cada decisión, propón un valor por defecto y deja que ajuste, y no des por validado lo que no hayas ejecutado: di qué probaste y qué no.
