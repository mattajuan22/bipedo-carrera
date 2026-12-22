# 08 — Pies para caminar rápido y trotar: hallazgos y propuesta para R1

> Fecha: 21-dic-2026. Complementa el informe 03 (pies para adoquín), sin repetirlo: aquí el foco es **qué cambia en el pie cuando el robot va rápido o trota**.
> Pie actual de R1 (`modelos.py`): placa plana de 12 × 7 cm con 4 almohadillas esféricas; el tobillo queda a 4,5 cm de la punta del talón y a 7,5 cm de la punta delantera; 40 g.
> Convenciones: **[F]** fuente abierta; **[E]** cálculo o criterio propio; **[V]** por verificar. Cálculos: `sim/brazos_pelvis_pie.py`.

---

## 0. Resumen

1. **Al trotar, el pie largo deja de servir como base de apoyo.** Con 2,2 veces el peso sobre un pie, el tobillo STS3215 solo puede mover el centro de presión ~2,4 cm de su eje (7 cm usando el par de bloqueo) [E]. Lo que importa entonces es **cómo rueda el pie, cómo amortigua y si agarra**, no su área.
2. **Pie curvo en talón y punta (balancín):** en un estudio de Disney, el pie plano no encontró ninguna marcha rápida, mientras que el pie de talón y punta curvos encontró 4, con 12–21 % menos esfuerzo de tobillo [F]. La curva actúa como una articulación pasiva.
3. **Dedo pasivo con resorte:** en HRP-2 alargó el paso de 230 a 360 mm y permitió caminar **1,5 veces más rápido** (simulación) [F]. En SURENA III bajó la energía del tobillo 15 % y la de la rodilla 9 % (simulación y experimento) [F]. A nuestra escala se puede imprimir como bisagra flexible de TPU, sin piezas extra.
4. **La suela blanda es el resorte del trote:** absorbe el impacto del aterrizaje que, si no, va directo a los engranajes. El núcleo de TPU de densidad variable del informe 03 sigue siendo la base.
5. **Masa:** el pie aporta ~25 % de la inercia de la pierna; 20 g más de TPU la suben ~12 % [E]. No es el límite de velocidad (informe 06), pero conviene **un presupuesto de ≤ 50 g por pie**.
6. **Propuesta:** el pie "P3" de R1, de 12 × 7 cm, con zona plana central para estar de pie, talón y punta curvos, dedo de TPU con bisagra flexible, suela de TPU de densidad variable con tacos de ≥ 20 mm y sensores mínimos de contacto. Se compara en simulación con el pie actual y con dos versiones intermedias.

---

## 1. Qué le pide la carrera al pie

| Necesidad | Caminando lento (K1) | Paso rápido (K2, K4) | Trote (K3) | Fuente |
|---|---|---|---|---|
| Base de apoyo (área) | Muy importante: ZMP dentro del pie | Importante | Poco: los apoyos duran ~0,2 s | [E] |
| Autoridad del tobillo sobre el CoP | Hasta 5,3 cm con par nominal | ~5 cm | **~2,4 cm** con nominal, 7 cm al bloqueo | [E] |
| Rodar de talón a punta | Opcional | Ayuda a alargar el paso | Importante para el empuje | Disney 2009, HRP-2 [F] |
| Amortiguar el impacto | Poco | Medio | **Mucho** (~2,2 veces el peso por pie) | informe 06 [E] |
| Agarre adelante-atrás | μ ≥ 0,04–0,08 al acelerar | ídem | μ ≥ 0,14 al acelerar en 0,5 s | informe 07 [E] |
| Agarre de giro | Basta un pie (~0,5 N·m) | ídem | **No hay pie en el suelo durante el vuelo** | informe 07 [E] |
| Masa baja | Poco | Medio | Medio | [E] |
| No engancharse en juntas | Siempre | Más (más pasos por segundo) | Más (aterrizajes) | informe 03 |

El último punto se agrava con la velocidad: a 2,5 pasos/s, en 100 m R1 da ~650 pasos [E], así que una probabilidad de tropiezo del 0,1 % por paso ya es casi una caída por carrera.

---

## 2. Hallazgos por tipo de pie

### 2.1 Pie plano (el actual)

- Es el más estable quieto y el más fácil de controlar con ZMP.
- **Al caminar rápido, el robot tiene que elegir** entre levantar el talón (y el pie plano se apoya en una arista) o mantener el pie plano y dejar la rodilla casi recta al final del apoyo, lo que acorta el paso. En HRP-2, eso limitaba el paso a 230 mm [F].
- En el estudio de Disney, el pie plano no encontró ninguna marcha rápida; solo una normal y varias lentas [F].

### 2.2 Pie con talón y punta curvos (balancín)

- **Yamane y Trutoiu (Disney, 2009):** simulación de un bípedo plano de 60 kg con el mismo largo de pie. Con talón y punta curvos, de radios 0,10 / 0,20 m y 0,15 / 0,30 m, encontraron 1 y 4 marchas rápidas, frente a ninguna con pie plano. El esfuerzo de tobillo (par al cuadrado) bajó 12–21 % [F]. Los autores explican que **la parte curva funciona como una articulación pasiva**: el par contra el suelo crece con el ángulo del pie [F]. Advierten que el apoyo en un solo punto y la menor zona plana dificultan el equilibrio [F].
- **Disney BDX** usa suelas redondeadas de espuma en lugar de roll de tobillo (informes 01 y 03).
- **Escala para R1 [E]:** esos radios corresponden a un pie humano de ~25 cm. Escalados al pie de 12 cm de R1 quedan en **talón de 5–7 cm y punta de 10–14 cm de radio**, con 4–5 cm planos en el centro para poder estar de pie.

### 2.3 Dedo pasivo con resorte

- **HRP-2 con dedo pasivo (simulación):** el dedo es un resorte-amortiguador que solo gira cuando el par en la punta es positivo. Al final del apoyo simple se agrega una fase en que el talón se levanta. Eso aleja la rodilla de quedar recta y **alarga el paso de 230 a 360 mm (+57 %), caminando 1,5 veces más rápido** [F]. La velocidad de rodilla quedó por debajo de 300°/s [F].
- **SURENA III (simulación y experimento):** un dedo pasivo barato de resorte y amortiguador bajó la energía del tobillo un **15,3 %** y la de la rodilla un **9,0 %**. Con rigidez alta, el par de rodilla y cadera bajó y el del tobillo subió [F].
- **A nuestra escala [E]:** el pie mide 12 cm. Un dedo de ~3 cm (25 % del largo) con bisagra flexible de TPU impresa ya hace de resorte, sin rodamientos. La rigidez se ajusta con el grosor de la bisagra. No es probable que en R1 dé +50 % de velocidad, porque el límite está en la cadera y no en la rodilla recta, pero sí debería alargar el paso y repartir el trabajo hacia el tobillo, que tiene par de sobra al caminar.

### 2.4 Pie puntual o muy pequeño (Cassie, Bolt, ATRIAS)

- Los bípedos más rápidos de investigación usan pies pequeños o puntuales y controlan el equilibrio con **dónde ponen el pie**, no con el tobillo [F; informe 01].
- **No lo recomiendo para R1:** no puede estar quieto (nuestro reglamento pide estabilidad), complica levantarse (la "V invertida" necesita pies planos, informe 05) y en adoquín pisaría juntas con mucha más frecuencia.

### 2.5 Suela blanda y amortiguación

- Ya cubierto en el informe 03: pared rígida con núcleo de TPU blando (cabra, casco de caballo) y celosía de densidad variable.
- **Lo nuevo para trotar [E]:** con 2,2 veces el peso por pie, la suela debe comprimirse lo suficiente (3–4 mm) para alargar el impacto, pero sin "rebotar" fuera de fase. Hay que darle a MuJoCo la rigidez y el amortiguamiento medidos en el banco del informe 03 §6. Si no, la política aprende con un pie que no existe.

### 2.6 Sensado

- Para K2 y K4, el cambio de pie lo dispara el contacto: basta con **IMU en el pie** (EVAL-03, informe 01) y **2 interruptores, uno en el talón y otro en el dedo**, para saber en qué fase del rodado va [E].

---

## 3. Propuesta: pie P3 para R1

| Rasgo | Valor | Por qué |
|---|---|---|
| Tamaño | 12 × 7 cm (igual que hoy) | No cambia el levantarse ni la "V invertida" |
| Posición del tobillo | A 4,5 cm del talón (igual) | Más pie delante = más palanca para empujar |
| Zona central plana | 4–5 cm | Estar de pie y levantarse |
| Talón curvo | Radio 5–7 cm | Aterrizaje que rueda en vez de golpear (Disney 2009) |
| Dedo | Último ~3 cm del pie, con bisagra flexible de TPU y tope de 30–40° | Despegue con talón levantado y paso más largo (HRP-2, SURENA III) |
| Curva lateral | Muy suave (radio grande) | R1 ya tiene roll activo de tobillo; solo para no apoyarse en una arista entre ladrillos |
| Suela | TPU 95A en gyroid, más blanda en el centro y firme en el borde, 3–4 mm de compresión | Amortiguar y agarrar (informe 03, opción A) |
| Tacos | 4–6, de ≥ 20 mm de ancho, sin puntas finas | No meterse en juntas de 15 mm |
| Sensores | IMU en el pie, interruptor en talón y en dedo | Disparar el cambio de pie en K2/K4 |
| Masa | ≤ 50 g | ~+12 % de inercia de pierna como máximo |

### 3.1 Comparación en simulación

| Pie | Descripción |
|---|---|
| P0 | Actual: plano con 4 almohadillas |
| P1 | Talón y punta curvos, rígido |
| P2 | P1 con dedo pasivo (resorte) |
| P3 | P2 con suela compliant (rigidez del banco) |

Cada pie se prueba con K1, K2, K4 y K3 (en ese orden de prioridad), sobre plano y adoquín, con las métricas del informe 06 §4.1. Además: **tropiezos por cada 100 pasos**, **pico de corriente de los servos de tobillo y rodilla al aterrizar** y **éxito al levantarse**, para confirmar que el pie nuevo no rompe lo que ya funciona.

**Mi apuesta [E]:** P3 gana en adoquín y en trote; P1 da casi todo el beneficio en plano con menos piezas. Si el dedo pasivo complica la simulación del contacto, P1 + suela compliant es la alternativa simple.

---

## 4. Incertidumbres

- Disney 2009 y HRP-2 son simulaciones de robots de 54–60 kg; el efecto a 2 kg está por verificar.
- La fricción del TPU sobre ladrillo de arcilla no está medida [V].
- La simulación del contacto de suelas blandas en MuJoCo es aproximada; hay que calibrarla con el banco.

## Fuentes (páginas que abrí)

- Yamane y Trutoiu (2009), "Effect of Foot Shape on Locomotion of Active Biped Robots" (Disney Research): https://la.disneyresearch.com/wp-content/uploads/Effect-of-Foot-Shape-on-Locomotion-of-Active-Biped-Robots-Paper.pdf
- Sellaouti et al. (2006), "Faster and smoother walking of humanoid HRP-2 with passive toe joints": https://scispace.com/pdf/faster-and-smoother-walking-of-humanoid-hrp-2-with-passive-vscj0c6cxa.pdf
- Sadedel et al. (2017), "Adding low-cost passive toe joints to the feet structure of SURENA III humanoid robot", Robotica: https://www.cambridge.org/core/journals/robotica/article/abs/adding-lowcost-passive-toe-joints-to-the-feet-structure-of-surena-iii-humanoid-robot/624C50AB85916FAF506D11687705EA59
- Informes 01, 03, 05, 06 y 07 de este proyecto.
