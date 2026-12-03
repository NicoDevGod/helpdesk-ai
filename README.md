# HelpDesk AI

Asistente de soporte para técnicos de un ISP: responde con pasos de diagnóstico y **cita la fuente**, y usa herramientas (tickets, estado de equipos) con confirmación. Proyecto de aprendizaje que integra los seis proyectos del [portafolio de IA](https://nicodevgod.github.io/ai-portfolio/) y suma evaluación, base de datos, autenticación y observabilidad.

Estado: **Fase 0, cimientos** (en curso).

| Carpeta | Contenido |
|---|---|
| `api/` | Servicio FastAPI (fase 1 en adelante) |
| `ingest/` | Carga y troceado de documentos |
| `eval/` | Set dorado y escenarios de evaluación |
| `web/` | Interfaz |
| `docs/` | Alcance y decisiones (`docs/adr/`) |

Empieza por [`docs/scope.md`](docs/scope.md). Decisiones: [ADR-001, stack y hosting](docs/adr/ADR-001-stack-y-hosting.md).

## Probar la API en tu equipo

No necesita base de datos. Sin `GROQ_API_KEY` responde en modo **extractivo** (muestra el fragmento más relevante con su cita); con la clave, genera la respuesta con Groq.

```bash
py -m pip install -r requirements.txt
.venv/Scripts/python -m uvicorn api.main:app --port 8010
```

`GET /health` informa del modo y `POST /ask` recibe `{"question": "...", "history": [], "stream": true, "k": 4}`. Con `stream: true` responde eventos SSE (`citations`, `token`, `done`); con `false`, un JSON. La primera vez descarga el modelo de embeddings a `.cache/`.

## Desarrollo

```bash
py -m pip install -r requirements-dev.txt
ruff check . && ruff format --check . && pytest
```

CI ejecuta lo mismo en cada push (`.github/workflows/ci.yml`).
