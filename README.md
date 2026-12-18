# Bípedo de carrera

Mini robot bípedo de bajo costo, impreso en 3D y teleoperado, diseñado para correr de 50 a 100 m sobre adoquín de ladrillo sin caerse y para levantarse solo desde cualquier posición.

El proyecto también es un experimento: ver hasta dónde llega una IA como ingeniera principal del robot. Cada decisión y cada reto quedan registrados en la [bitácora](docs/bitacora.md).

## Objetivos

1. No caerse sobre adoquín (juntas de 5 a 15 mm, desniveles de hasta 10 mm).
2. Levantarse solo: boca abajo, boca arriba o de lado.
3. Correr lo más rápido posible sin sacrificar 1 y 2 (meta: 0,25 m/s estable).
4. Costo total menor a 2 salarios mínimos de Colombia 2026 (3.501.810 COP), con envío e impuestos.
5. Demostración funcional antes de mayo de 2027.

## Estado

Fase de exploración. Se comparan tres robots candidatos en simulación durante enero de 2027 antes de fijar la arquitectura.

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `docs/` | Bitácora, reglamento e investigación |
| `cad/` | CAD paramétrico (CadQuery) que exporta STEP, STL y MJCF |
| `sim/` | Modelos y pruebas en MuJoCo |
| `control/` | Supervisor, marcha, levantarse y teleoperación |
| `firmware/` | Código que corre en el robot |
| `hardware/` | Lista de materiales, pedidos y conexiones |
| `pruebas/` | Registro de pruebas físicas |

## Documentos de trabajo

- Plan maestro (documento compartido en Claude)
- Exploración de soluciones (documento compartido en Claude)
- [Investigación detallada](docs/investigacion/)
