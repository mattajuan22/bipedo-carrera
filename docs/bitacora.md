# Bitácora de decisiones y retos

La más reciente primero. "Hipótesis" significa que se confirma o descarta con simulación o pruebas.

| Fecha | Decisión o hito | Razón |
| --- | --- | --- |
| 2026-12-22 | Con las piezas reales R1 camina a 0,22 m/s (2 caídas de 30) y se levanta 37/40 en adoquín suave, sin cambiar la pierna del CAD | Informe 13; la rutina de levantarse anterior fallaba con el pie curvo |
| 2026-12-22 | Rodilla con STS3215 directo; el STS3250 no se compra por ahora | En simulación no redujo las caídas |
| 2026-12-22 | Corregido: los choques entre partes del robot no estaban activos en ninguna simulación anterior | Máscaras por cuerpo de MuJoCo; los resultados anteriores casi no cambian |
| 2026-12-22 | Primera pierna imprimible de R1 en `cad/`: 9 piezas, 6 servos STS3215 y unos 465 g sin la base | Mismos ejes y largos que la simulación; ver `cad/README.md` |
| 2026-12-22 | Los servos de roll de cadera y tobillo van 45 mm detrás del eje de pitch | En la simulación se solapaban; así los ejes se siguen cruzando y vale la misma cinemática |
| 2026-12-22 | Hipótesis: PETG con 4 paredes y 40 % de relleno aguanta el par máximo del servo con margen de 2 | Estimado por elementos finitos; falta imprimir y probar, y no cubre caídas |
| 2026-12-18 | R1 se levanta en simulación: 40/40 en plano y 34/40 en adoquín, desde caídas reales, con hasta 3 intentos | Ruta mesa → V invertida → desplegar; boca arriba rueda a boca abajo |
| 2026-12-18 | Requisito de diseño: flexión de cadera de 140° | Con 120° el éxito boca abajo cae de 25/30 a 11/30 |
| 2026-12-18 | R3 (sin brazos) descartado | Queda de lado en el 45 % de las caídas; Danna coincidió en que sin brazos es más difícil |
| 2026-12-18 | El torso redondeado no evita caer de lado; lo deciden los brazos recogidos | Prueba de 2.400 caídas |
| 2026-12-18 | Repositorio creado con investigación, reglamento y estructura | Danna creó el repositorio y lo conectó |
| 2026-12-17 | Antes de fijar la arquitectura se comparan 3 candidatos en simulación: R1 clásico reforzado, R2 tipo ave, R3 con patas de apoyo | Danna pidió explorar soluciones a fondo antes de delimitar componentes |
| 2026-12-17 | Investigación en 4 frentes: bípedos similares, levantarse y caídas, terreno y pies, actuadores y estructura | Ver `docs/investigacion/` |
| 2026-12-17 | Presupuesto: ~1.000 USD (TRM 3.507 COP) con IVA del 19 % sobre casi todo lo importado | TRM real y Oficio DIAN 0407 de 2026 |
| 2026-12-17 | Entrenamiento en el Lenovo Legion de Danna, Google Colab de respaldo | El consumo eléctrico es de pocos miles de pesos por sesión larga |
| 2026-12-17 | Ladrillo estándar: 20–25 × 10–12 cm, juntas de 5–15 mm, desniveles hasta 10 mm | No hay pista física todavía |
| 2026-12-17 | Levantarse se resuelve en simulación antes de diseñar piezas | Es lo que más condiciona rangos articulares, largo de brazos y torque |
| 2026-12-17 | Toda caída de lado se convierte en boca abajo o boca arriba antes de levantarse | Dos rutinas bien afinadas son más fiables que cinco |
| 2026-12-17 | Hipótesis: marcha por aprendizaje por refuerzo en MuJoCo, con marcha clásica de respaldo | El adoquín es difícil de modelar a mano |
| 2026-12-17 | Hipótesis: servos de bus serial tipo STS3215 | Encoder y realimentación por 17–22 USD |
| 2026-12-17 | Teleoperado con mando Bluetooth | Danna lo prefiere; elimina seguir el carril |
| 2026-12-17 | Carrera v0.1 de 50 m en plano; 100 m y pendiente después | Demostrar primero, endurecer luego |
| 2026-12-17 | Estabilidad antes que velocidad | Pedido de Danna: si no se cae, no pierde tiempo levantándose |

## Retos abiertos

- Levantarse desde cualquier posición con servos baratos (la rodilla es el punto crítico).
- Caminar sobre juntas y desniveles sin que el pie se trabe o pivote.
- Sobrevivir a decenas de caídas sin romper engranajes.
- Que lo aprendido en simulación funcione en el robot real.
