---
id: G-26
titulo: IPv4, IPv6 y sitios que fallan o cargan lento solo a veces
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# IPv4, IPv6 y sitios que fallan o cargan lento

## Contexto breve
Hoy conviven dos versiones del protocolo de internet: IPv4 y IPv6. Un equipo puede tener ambas. Cuando un sitio está disponible en las dos y la red del cliente maneja mal una de ellas, el síntoma es raro: **algunos sitios no cargan, o tardan varios segundos antes de abrir**, mientras otros funcionan normal.

## Cuándo sospechar
- Algunos sitios concretos fallan o son lentos, pero el resto va bien.
- `ping 8.8.8.8` funciona y la resolución de nombres también (descartado G-07).
- El problema es parecido en todos los dispositivos de esa red.

## Pruebas
1. Comprobar si el equipo tiene dirección IPv6 (`ipconfig /all` muestra "IPv6").
2. Probar el sitio problemático desde otra red, por ejemplo con datos móviles. Si allí funciona, el problema está en la red del cliente o en su acceso.
3. **Prueba de aislamiento:** desactivar temporalmente IPv6 en el adaptador de red del equipo y volver a probar. Si el sitio carga bien, la causa está en el manejo de IPv6.

## Qué hacer con el resultado
- Esa desactivación es **solo una prueba**. No la dejes como solución permanente sin entender por qué falla.
- Si IPv6 es la causa, anota qué equipo, qué sitios y qué cambió, y **escala**: suele ser configuración del router o de la red del proveedor.

## Qué anotar
Sitios afectados, si el equipo tenía IPv6, resultado desde otra red y resultado con IPv6 desactivado.
