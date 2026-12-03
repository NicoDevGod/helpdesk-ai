# Evaluación

## Set dorado inicial (HD-0.4)

`golden_set.jsonl`: 50 preguntas, una por línea. Es la vara con la que se medirá el asistente desde la fase 1.

| Campo | Significado |
|---|---|
| `id` | `Q-01` a `Q-50` |
| `lang` | `es` o `en` (20 % en inglés: 10 de 50) |
| `kind` | `single` (una guía), `multi` (necesita 2 o más), `partial` (solo se puede responder en parte) o `no_answer` (el corpus no lo contiene) |
| `question` | La pregunta, escrita como la diría un técnico |
| `expected` | Respuesta de referencia, corta |
| `facts` | Hechos clave que la respuesta debe contener; sirven para calificar |
| `sources` | Guías del corpus que sustentan la respuesta (`[]` en `no_answer`) |
| `reviewed` | `false` hasta que una persona valide la fila |

## Composición

- 50 preguntas: 40 en español y 10 en inglés.
- 38 de una sola guía, 8 de varias guías, 1 parcial y 3 sin respuesta.
- Entre todas, citan las 30 guías actuales; el test exige al menos 25.
- Las de inglés incluyen casos con fuente en español para medir recuperación entre idiomas (MiniLM rinde peor en español).

## Qué mide cada tipo

- `single` y `multi`: **recuperación** (¿aparece la guía correcta entre las 4 primeras?) y **fidelidad** (¿la respuesta se apoya en lo recuperado y contiene los `facts`?).
- `partial`: que dé lo general y diga con claridad lo que no sabe.
- `no_answer`: que responda que no tiene la información y no invente. Es el control contra alucinaciones.

## Límites que conviene tener presentes

- **Las preguntas y las respuestas las escribió Claude a partir de las guías.** Eso las hace más fáciles de lo normal: comparten vocabulario con el corpus. Las cifras que salgan de este set serán un techo optimista.
- **Todas están sin revisar** (`reviewed: false`). Antes de fiarse de ellas, una persona debe confirmar que la respuesta de referencia es correcta en la práctica.
- Cuando se añadan manuales de fabricantes, las preguntas `partial` y las de modelos concretos pasarán a poder responderse y habrá que actualizarlas.
- Faltan casos adversos (intentos de inyección de instrucciones, datos personales); se añaden en la fase 3.

## Cómo se usa

```bash
py -m pip install -r requirements-eval.txt
.venv/Scripts/python -m eval.retrieval_eval --model sentence-transformers/all-MiniLM-L6-v2
```

Trocea las 30 guías (`ingest/chunker.py`), calcula embeddings con FastEmbed y mide, para las preguntas con respuesta, si la guía correcta aparece entre los `k` primeros resultados (`hit@k`), qué fracción de las guías esperadas aparece (`recall@k`) y la posición del primer acierto (`mrr`). Guarda el detalle en `eval/results/`. No necesita base de datos ni claves.

## Resultados de recuperación (fase 1, 160 fragmentos, 47 preguntas con respuesta)

| Modelo | En disco | Memoria al cargar | hit@4 | hit@6 | MRR | Puntaje top-1 con respuesta / sin respuesta |
|---|---|---|---|---|---|---|
| all-MiniLM-L6-v2 (el elegido) | 0,09 GB | 215 MB | 0,94 | 0,96 | 0,85 | 0,70 / 0,65 |
| paraphrase-multilingual-MiniLM-L12-v2 | 0,22 GB | **698 MB** | 0,98 | 0,98 | 0,84 | 0,69 / 0,54 |

La memoria es el proceso de Python completo en Windows (local), con los 160 fragmentos ya embebidos. El multilingüe **no cabe en los 512 MB de Render**, por eso no es el elegido aunque puntúe algo más; ver [ADR-002](../docs/adr/ADR-002-embeddings.md).

Esa tabla compara modelos y usa la vista **por guías distintas**, que es generosa. La vista fiel a lo que recibe el LLM es **por fragmentos**, y es la que se usa de aquí en adelante.

## Búsqueda híbrida (HD-1.4), vista por fragmentos

```bash
.venv/Scripts/python -m eval.retrieval_eval --mode hybrid   # o vector, keyword
```

| Modo | hit@4 | hit@6 | MRR | español hit@4 | ms por consulta |
|---|---|---|---|---|---|
| Vectores (MiniLM-L6) | 0,87 | 0,94 | 0,84 | 0,84 | 12 |
| Solo palabras clave (BM25) | 0,98 | 1,00 | 0,92 | 0,97 | 0,6 |
| **Híbrido** | **0,98** | 0,98 | 0,93 | 0,97 | 13 |

Decisión y salvedades en [ADR-003](../docs/adr/ADR-003-busqueda-hibrida.md). En resumen: el híbrido es la elección prudente, pero **no se puede probar que supere a BM25 solo con este set**, y BM25 está favorecido porque las preguntas comparten vocabulario con las guías.

Cómo leer la tabla de modelos de arriba, con cuidado:

- **La diferencia son 2 preguntas de 47.** Con tan pocas preguntas y un set tan fácil (ver límites arriba), no se puede afirmar que un modelo sea mejor en recuperación. Ambos superan la meta de 85 %, pero la meta se fijó antes de saber cuán fácil sería el set.
- **Sí hay una diferencia útil en las preguntas sin respuesta:** con el modelo multilingüe, el mejor resultado para una pregunta que no está en el corpus puntúa más bajo (0,54) que para una que sí está (0,69); con MiniLM-L6 casi no se separan (0,65 contra 0,70). Eso permite, en principio, un umbral para decir "no tengo esa información". Son 3 preguntas sin respuesta: es una pista, no una prueba.
- **Fallo común (Q-17, el router que se reinicia solo):** ninguno encuentra G-06. La pregunta usa palabras distintas a la guía ("se reinicia solo" contra "fuente de poder", "temperatura"); es justo el tipo de caso que la búsqueda híbrida (HD-1.4) debería ayudar.
- **No se probaron** los modelos de 0,64 GB o más: por tamaño en disco no caben en el plan gratuito de Render, y `bge-m3` no está disponible en la versión de FastEmbed usada. Aviso: el tamaño en disco no predice la memoria (el de 0,22 GB ocupa 698 MB), así que descartar por tamaño es una aproximación.
