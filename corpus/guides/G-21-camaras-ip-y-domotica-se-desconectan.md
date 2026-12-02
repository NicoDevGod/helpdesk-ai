---
id: G-21
titulo: Cámaras IP y dispositivos de domótica que se desconectan del WiFi
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# Cámaras IP y domótica que se desconectan

## Particularidades de estos dispositivos
Suelen tener antenas pequeñas y radios básicos. Muchos **solo funcionan en 2,4 GHz** (ver G-05) y algunos no se llevan bien con ciertos modos de seguridad nuevos o con nombres de red que mezclan las dos bandas.

## Causas más comunes
1. **Señal débil:** están lejos del router o con paredes de por medio.
2. **El dispositivo no soporta 5 GHz** y el cliente lo intentó conectar ahí, o la red usa un solo nombre para ambas bandas y el aparato no logra elegir.
3. **Cambio de IP:** el dispositivo recibe otra dirección del DHCP y la aplicación o el grabador dejan de encontrarlo. Solución: reserva de IP en el router (G-10).
4. **Compatibilidad de seguridad:** algunos equipos antiguos no conectan con redes configuradas solo en el modo más reciente de seguridad (G-22).
5. **Energía:** la fuente de poder del dispositivo es débil o está defectuosa y se reinicia.
6. **Router saturado** con muchos dispositivos conectados.

## Pasos
1. Medir la señal en el lugar de la cámara: con un celular, comprobar la velocidad ahí mismo (G-11).
2. Confirmar que está en la banda de 2,4 GHz.
3. Reservar una IP para el dispositivo.
4. Si es posible, acercarle el router o añadir un punto de acceso (G-14). Mejor aún: **conectar la cámara por cable** si el modelo lo permite.
5. Revisar la alimentación y probar con otra fuente del mismo voltaje indicado por el fabricante.

## Qué anotar
Modelo del dispositivo, banda, distancia al router, si la IP cambia, y cada cuánto se desconecta.

## Aviso de seguridad
Las cámaras exponen imágenes del hogar. No abras puertos hacia ellas (G-09) si no es imprescindible, y cambia siempre la clave por defecto.
