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

Aún no hay evaluador: llega en la fase 1 (HD-1.x). Por ahora `api/tests/test_golden.py` solo valida el formato y que las fuentes existan.
