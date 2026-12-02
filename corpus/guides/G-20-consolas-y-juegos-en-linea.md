---
id: G-20
titulo: Consolas y juegos en línea, lag, desconexiones y tipo de NAT
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# Consolas y juegos en línea

## Lo que importa para jugar
Para jugar no basta la velocidad. Pesan más la **latencia** (el tiempo de respuesta), el **jitter** (su variación) y la **pérdida de paquetes** (ver G-23). Una conexión rápida pero inestable se juega mal.

## Causas más comunes de lag
1. **WiFi:** la causa más frecuente. Lo mejor es conectar la consola o el PC **por cable**.
2. **Red ocupada:** videos, descargas o actualizaciones en otros equipos a la vez.
3. **Servidor del juego lejano o saturado:** el problema no está en la casa. Probar otro juego o región.
4. **Banda de 2,4 GHz saturada** (ver G-05).

## Pasos
1. Conectar por cable y repetir la prueba.
2. Con un ping continuo hacia 8.8.8.8 (G-12), mirar si hay picos de tiempo o pérdidas.
3. Pausar descargas y actualizaciones en la red durante la prueba.
4. Reiniciar el router (G-08).

## Tipo de NAT
Las consolas muestran un tipo de NAT (abierto, moderado o estricto). Uno **estricto** puede impedir conectarse con otros jugadores o unirse a partidas.
- Primero, darle a la consola una IP reservada en el router (G-10).
- Luego, abrir los puertos que indique el fabricante de la consola o el juego (G-09), o activar UPnP si el router lo ofrece. Los puertos exactos los publica cada fabricante: usa su documentación.
- Si el router recibe una IP de CGNAT (G-09), no se podrán abrir puertos desde el router del cliente.

## Qué anotar
Si juega por cable o WiFi, tipo de NAT, qué juego, y si el lag es constante o por picos.

## Cuándo escalar
Si por cable y con la red libre hay pérdida de paquetes o latencia alta hacia varios destinos.
