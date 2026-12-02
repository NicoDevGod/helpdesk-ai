---
id: G-24
titulo: Cable de red, categorías, longitud y fallas comunes
idioma: es
tipo: guia
origen: redactado para este proyecto, sin datos de empresa
estado: borrador, pendiente de revisión
---

# Cable de red: categorías y fallas

## Categorías
| Categoría | Velocidad habitual |
|---|---|
| Cat5 | Hasta 100 Mbps |
| Cat5e | Hasta 1 Gbps |
| Cat6 | 1 Gbps, y más en distancias cortas |

Para gigabit, Cat5e o Cat6 son suficientes. Un tramo de cable de red de cobre no debería superar **100 metros** entre equipos.

## Un síntoma clásico
El cliente contrató más de 100 Mbps y por cable nunca pasa de unos 94 (G-11). La causa más común es que el enlace se negoció a 100 Mbps. Posibles razones:
- Cable de categoría baja (Cat5) o muy viejo.
- Cable dañado o mal armado: para gigabit se usan los **cuatro pares** de hilos; con solo dos pares funcionan 100 Mbps.
- Conector o puerto sucio, doblado o flojo.
- Equipo (tarjeta de red o puerto) que no soporta gigabit.

## Fallas comunes
- **Conector (RJ45) flojo o roto:** el cable se desconecta con el movimiento.
- **Cable pinzado o aplastado** por puertas o muebles.
- **Cable demasiado largo** o con empalmes.
- **Cable armado a mano** con orden de colores incorrecto.
- **Cable pasado cerca de cables eléctricos** de alta potencia.

## Pruebas rápidas
1. Cambiar el cable por otro conocido bueno. Es la prueba más fiable.
2. Cambiar de puerto en el router.
3. Mirar las luces del puerto: muchas veces indican si el enlace es de 100 Mbps o de 1 Gbps. **Los colores varían por modelo.**
4. En Windows, el estado del adaptador de red muestra la velocidad del enlace.

## Qué anotar
Categoría y largo aproximado del cable, velocidad del enlace que muestra el equipo y qué cambió al sustituir el cable.
