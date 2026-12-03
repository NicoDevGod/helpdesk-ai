# ADR-002: modelo de embeddings

- Estado: **propuesta provisional**; se confirma con preguntas reales y una medición en Render
- Fecha: 2026-12-03
- Ticket: HD-1.3

## Contexto

El asistente responde en español e inglés y corre en Render gratis (512 MB de RAM). El chatbot anterior usaba all-MiniLM-L6-v2, que está entrenado sobre todo con inglés. ADR-001 dejó este punto pendiente.

## Qué se midió

Sobre las 30 guías (160 fragmentos) y las 47 preguntas con respuesta del set dorado, ver [eval/README.md](../../eval/README.md):

| Modelo | Tamaño | hit@4 | Separación con/sin respuesta |
|---|---|---|---|
| all-MiniLM-L6-v2 | 0,09 GB | 0,94 | 0,05 |
| paraphrase-multilingual-MiniLM-L12-v2 | 0,22 GB | 0,98 | 0,14 |

## Decisión provisional

Usar **paraphrase-multilingual-MiniLM-L12-v2**.

- Es multilingüe, que es el requisito real del proyecto.
- Cabe con holgura en 512 MB según su tamaño en disco; **la memoria aún no está medida en Render**.
- Separa mejor las preguntas sin respuesta, lo que permite explorar un umbral de rechazo.

## Por qué solo provisional

- La ventaja en hit@4 son 2 preguntas de 47: no es significativa.
- Las preguntas del set las escribió Claude desde las guías, así que son más fáciles que las reales y comparten vocabulario con el corpus.
- No se probó ningún modelo de más de 0,22 GB: los de 0,64 GB o más no caben en Render y `bge-m3` no está en la versión de FastEmbed usada.

## Qué la confirmaría o la cambiaría

1. 10 a 15 preguntas reales de un técnico añadidas al set (HD-0.4).
2. La medición de memoria en Render con el modelo cargado y el lote pequeño de embeddings, como en el proyecto 1. Meta: menos de 450 MB.
3. El resultado de la búsqueda híbrida con reranker (HD-1.4), que puede cambiar cuánto pesa el modelo.
