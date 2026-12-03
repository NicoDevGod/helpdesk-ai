# ADR-003: búsqueda híbrida, sin reranker, k = 4

- Estado: aceptada, con la salvedad de que se mide sobre un set fácil
- Fecha: 2026-12-03
- Ticket: HD-1.4

## Contexto

ADR-002 dejó MiniLM-L6 (215 MB, el único que cabe en Render) y anticipó que su flojera en español obligaba a complementarlo. Al medir, la métrica original (4 guías distintas) resultó más generosa que lo que recibe el LLM (4 fragmentos, a menudo de la misma guía), así que la línea base se rehízo a nivel de fragmento.

## Qué se midió

Mismo set (47 preguntas con respuesta), mismos recuperadores que usa la API, hit@4 a nivel de fragmento:

| Modo | hit@4 | hit@6 | MRR | español hit@4 | ms por consulta |
|---|---|---|---|---|---|
| Vectores (MiniLM-L6) | 0,87 | 0,94 | 0,84 | 0,84 | 12 |
| Solo palabras clave (BM25) | 0,98 | 1,00 | 0,92 | 0,97 | 0,6 |
| **Híbrido (BM25 + vectores, RRF)** | **0,98** | 0,98 | 0,93 | 0,97 | 13 |

## Decisión

1. **Búsqueda híbrida por defecto**: BM25 sobre texto sin acentos y con raíces (Snowball, por idioma) más vectores, fusionados con *reciprocal rank fusion* (constante 60). Se elige por posiciones, así los puntajes de cada método no necesitan calibrarse entre sí.
2. **Sin reranker.** Los de menos de 0,2 GB son solo para inglés; los multilingües pesan más de 1 GB en disco y, como se vio con los embeddings (ADR-002), la memoria real es bastante mayor. No caben en 512 MB.
3. **k = 4.** Con la búsqueda híbrida hit@4 y hit@6 son iguales (0,98), así que subir k no aporta. Esto además mantiene coherente el "k = 4" que aparece en la documentación de los otros proyectos.
4. **Se rechaza por similitud coseno, no por el puntaje fusionado**, porque el puntaje RRF no está calibrado.

## Por qué híbrido y no solo BM25

Solo BM25 empata en hit@4, pero **ese resultado está inflado**: las preguntas las escribió Claude desde las guías y comparten vocabulario con ellas, que es justo donde BM25 brilla. Con preguntas reales de un técnico, que usan otras palabras, BM25 solo cae más que los vectores. El híbrido es la opción conservadora: nunca fue peor que el mejor de los dos en este set y cubre ambos fallos.

## Lo que no está resuelto

- **Q-17** ("el router se reinicia solo") sigue fallando en el híbrido: BM25 solo la acierta (posición 4), pero los vectores la ponen en la 18 y arrastran la fusión a la 14. Se podría ajustar el peso de BM25 para arreglarla, pero sería ajustar contra una pregunta de un set conocido. **No se hizo.**
- **Diferencia no demostrable:** de 0,87 a 0,98 son 5 preguntas de 47, y BM25 solo y el híbrido empatan. El set no puede separarlos.
- **Español con vectores:** MiniLM-L6 sigue siendo débil; la búsqueda por palabras es lo que lo compensa. Si las preguntas reales muestran que no basta, se reabren las alternativas de ADR-002.
- **Parámetros sin ajustar** (k1 = 1,5, b = 0,75, RRF 60): valores estándar, no afinados contra el set. Las palabras vacías son una lista estándar con unos pocos verbos conversacionales añadidos pensando en el estilo de las preguntas.

## Qué la confirmaría o la cambiaría

1. 10 a 15 preguntas reales de un técnico en el set (HD-0.4).
2. Si con ellas el híbrido cae por debajo de 0,85 en español, ajustar pesos o reabrir ADR-002.
