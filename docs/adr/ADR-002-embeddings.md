# ADR-002: modelo de embeddings

- Estado: **propuesta provisional, corregida**; se confirma con preguntas reales y una medición en Render
- Fecha: 2026-12-03
- Ticket: HD-1.3

## Contexto

El asistente responde en español e inglés y corre en Render gratis (512 MB de RAM). El chatbot anterior usaba all-MiniLM-L6-v2, entrenado sobre todo con inglés. ADR-001 dejó este punto pendiente.

## Qué se midió

Sobre las 30 guías (160 fragmentos), 47 preguntas con respuesta del set dorado ([eval/README.md](../../eval/README.md)) y el proceso de Python con el modelo cargado (Windows, RSS):

| Modelo | Tamaño en disco | hit@4 | Separación con/sin respuesta | **Memoria medida** |
|---|---|---|---|---|
| all-MiniLM-L6-v2 | 0,09 GB | 0,94 | 0,05 | **215 MB** |
| paraphrase-multilingual-MiniLM-L12-v2 | 0,22 GB | 0,98 | 0,14 | **698 MB** |

## Corrección

La primera versión de este ADR proponía el modelo multilingüe L12 porque "cabía según su tamaño en disco". Era un error: **en memoria ocupa 698 MB nada más cargarse**, más que los 512 MB de Render. Se detectó al arrancar la API real y medir, no antes. El tamaño del archivo no predice la memoria; hay que medirla.

## Decisión provisional

Usar **all-MiniLM-L6-v2** (215 MB) y compensar su debilidad en español con **búsqueda híbrida** (texto más vectores, HD-1.4), que pasa a ser necesaria y no opcional.

- Es el único de los dos que cabe en Render con margen.
- Su ventaja en español del modelo multilingüe en el set (2 preguntas de 47) no es significativa y el set es fácil.

## Alternativas que quedan abiertas

- **Alojar el servicio fuera de Render:** otro servicio gratuito con más memoria (p. ej. Hugging Face Spaces; sus límites actuales no están verificados aquí) cambiaría ADR-001.
- **Embeddings por API de un tercero:** quita el modelo de la memoria, pero añade una dependencia, una clave y cuota.
- **Plan de pago de Render** con más memoria: fuera del presupuesto cero.
- **Recortar el vocabulario del modelo multilingüe:** posible pero es trabajo especializado; no para ahora.

## Qué la confirmaría o la cambiaría

1. 10 a 15 preguntas reales de un técnico en el set (HD-0.4): si MiniLM-L6 con búsqueda híbrida cae en español con preguntas reales, se reabre una de las alternativas.
2. La memoria del servicio completo medida **en Render** (ahora solo hay medición local; el chatbot anterior midió 283 MB en Render contra 240 local).
3. El resultado de la búsqueda híbrida (HD-1.4).
