---
id: G-19
titulo: Telefonía por internet, sin tono o con mal audio
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# Telefonía por internet (VoIP): sin tono o con mal audio

## Aviso
El teléfono suele conectarse a un puerto de voz del ONT o del router. **El nombre del puerto, las luces y la configuración dependen del modelo y del proveedor.** Consulta el manual del equipo.

## Caso 1: sin tono
1. **Energía:** el equipo debe estar encendido. Sin energía no hay tono.
2. **Cable del teléfono:** que esté en el puerto de voz y no en uno de datos. Probar con otro cable y con otro teléfono.
3. **Luz de teléfono o de voz** del equipo, si existe. Apagada o parpadeando suele indicar que el servicio de voz no está registrado.
4. **Internet:** si no hay internet, tampoco habrá voz por internet. Resuelve primero eso (G-01).
5. Reiniciar el equipo y esperar unos minutos a que registre el servicio.

## Caso 2: se escucha mal
- **Audio entrecortado o robótico:** suele ser pérdida de paquetes o jitter (ver G-23). Revisa si hay descargas pesadas en la red.
- **Eco:** probar con otro aparato telefónico y revisar el cable. Pregunta si ocurre con un solo teléfono.
- **Solo se oye en un sentido:** puede ser un problema de configuración de red del equipo; escalar.
- **Ruido de fondo o estática:** cable o conector dañado entre el teléfono y el equipo.

## Qué no asumir
Que el problema sea de la línea telefónica "de cobre": en telefonía por internet la señal viaja por la misma conexión de datos.

## Qué anotar
Si hay tono, qué luces muestra el equipo, si el problema es con un teléfono o con todos, y si coincide con uso intenso de internet.

## Cuándo escalar
Si el equipo no registra el servicio de voz con internet funcionando, o si el audio falla a pesar de que la red está limpia.
