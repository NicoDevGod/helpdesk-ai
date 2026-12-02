---
id: G-23
titulo: Latencia, jitter y pérdida de paquetes, qué son y cómo afectan
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# Latencia, jitter y pérdida de paquetes

## Definiciones
- **Latencia:** cuánto tarda un paquete en ir y volver. Se mide en milisegundos (ms) con `ping`.
- **Jitter:** cuánto varía esa latencia de un paquete a otro. Mucha variación hace que audio y video salgan entrecortados aunque el promedio sea bueno.
- **Pérdida de paquetes:** porcentaje de paquetes que nunca llegan. Es lo que más daña una videollamada, una partida o la TV (G-18).

## Qué usos son más sensibles
| Uso | Más sensible a |
|---|---|
| Videollamadas y telefonía (G-19) | Jitter y pérdida |
| Juegos en línea (G-20) | Latencia y pérdida |
| TV por internet (G-18) | Pérdida |
| Descargas y navegación | Velocidad, mucho menos a las otras |

## Valores orientativos
Son una referencia, no una norma: por debajo de unos 50 ms la latencia suele ser buena para la mayoría de usos; por encima de unos 100 ms se nota en juegos y videollamadas. Cualquier pérdida sostenida de paquetes ya es una señal de problema.

## Cómo medir
`ping -t 8.8.8.8` durante varios minutos y ver tiempos y pérdidas (G-12). Hacerlo **por cable** y luego por WiFi: si por cable es estable y por WiFi no, el problema es inalámbrico (G-04).

## Causas típicas
- WiFi con interferencia o poca señal.
- Red saturada por descargas (a veces se llama bufferbloat: la latencia sube mucho mientras algo sube o baja datos).
- Cable dañado (G-24).
- Problemas en el tramo del proveedor, cuando se repite en cable y con todos los destinos.

## Qué anotar
Latencia mínima, máxima y promedio, porcentaje de pérdida, método (cable o WiFi) y duración de la prueba.
