# 09 — Resultados de simulación: marchas K1–K4 y pies P0–P3 en R1

> Fecha: 21-dic-2026. Ejecuta lo propuesto en los informes 06 (marchas K1–K3), 07 (marcha K4) y 08 (pies P0–P3).
> Simulador: MuJoCo 4.2, paso de 2 ms, control a 100 Hz, modelo de servo STS3215 con curva par-velocidad e i²t (`sim/servo.py`).
> Código: `sim/marcha.py` (controladores), `sim/cinematica.py` (cinemática inversa), `sim/optimizar_marcha.py` (CMA-ES), `sim/evaluar_marcha.py` (evaluación), `sim/resumen_marcha.py` (tabla). Resultados en `sim/resultados/marcha/`.

---

## 0. Resumen

1. **La mejor combinación es K4 (tronco activo) con el pie P2 (balancín + dedo pasivo), pero la ventaja del pie es moderada.** En 30 adoquines que el optimizador no vio, K4 + P2 dio **0 caídas, 0,19 m/s de media y 0,13 m/s en la peor corrida**. El pie plano P0, con el mismo presupuesto de optimización, dio 0 caídas y 0,18 m/s de media, pero se quedó casi atascado en una corrida (0,01 m/s). P2 gana sobre todo en **regularidad**, en plano (0,23 contra 0,21 m/s) y en **~16 % menos calentamiento de los servos**. El pie P3 (P2 con suela blanda) no mejoró a P2.
2. **Ninguna marcha llega a los 0,25 m/s pedidos en adoquín.** El robot se queda en 0,14–0,19 m/s: el límite en adoquín es el **equilibrio**, no la velocidad de la cadera que predecía el informe 06.
3. **La rodilla es el cuello de botella mecánico.** En todas las marchas rápidas llega al **par de bloqueo (2,94 N·m)** y pasa el 35–44 % del tiempo por encima del par nominal. El pie P2 es el que menos la carga (35 %).
4. **El trote (K3) no salió y K1 no sirve a velocidad.** K3 llega a 10 % de tiempo en el aire pero avanza solo 0,06 m/s en adoquín; K1 a 0,25 m/s se cae en 21 de 30 adoquines. Para trotar hará falta aprendizaje por refuerzo o un actuador más fuerte en rodilla y cadera.
5. **De los brazos y el tronco, lo que sirve es el braceo; el giro de pelvis no.** El optimizador siempre elige ±12–25° de braceo y casi nada de giro de pelvis (0–4,9°). Todas las versiones convergen a **pasos cortos y rápidos** (~0,15 s por paso).
6. **Corregir dónde se pisa (ajuste tipo Raibert) es lo que más sube la robustez:** al añadirlo (junto con fijar la velocidad pedida), K2 pasó de 6/30 a 1/30 caídas en adoquín.

---

## 1. Método

### 1.1 Robot y terreno
- **Robot:** R1 tal como está en `sim/modelos.py` (el que se levanta solo), sin alargar la pierna (decisión de Danna del 21-dic-2026). Brazos y torso iguales; solo cambia el pie.
- **Pies** (informe 08):
  - **P0**: placa plana actual, 12 × 7 cm.
  - **P1**: zona plana central (−1,5 a +3 cm del tobillo), talón curvo (radio 6 cm) y punta curva (radio 12 cm).
  - **P2**: P1 + dedo de 3 cm con bisagra pasiva y resorte (0,8 N·m/rad, 0–40°).
  - **P3**: P2 + contacto blando (simula suela de TPU; `solref 0.03 1`, `solimp 0.6 0.95 0.004`).
- **Suelos:** plano, y "adoquín": mapa de alturas de 4 m con adoquines de tamaño, altura y juntas aleatorias (los mismos del informe 03). El robot arranca en el punto más parejo de 60 candidatos para que no empiece ya inclinado sobre una junta.

### 1.2 Controladores (las 4 marchas)
| Marcha | Qué es | Cómo se genera |
|---|---|---|
| K1 | Caminata estática-dinámica, estilo ZMP | Plan de pasos → referencia de ZMP → control preventivo de Kajita (LIPM), cinemática inversa analítica de 6 GDL |
| K2 | Paso rápido cíclico, estilo IKWalk/rUNSWift | Trayectorias cíclicas de pie con perfiles de jerk mínimo, retroalimentación de giróscopo a tobillos y cadera |
| K3 | Trote con fase de vuelo | Como K2 pero con razón de vuelo > 0,5 y mayor altura de paso |
| K4 | Tronco activo (informe 07) | K2 + giro de pelvis, braceo opuesto, inclinación proporcional a la aceleración |

K2, K3 y K4 incluyen **ajuste del punto de apoyo** (k_sx, k_sy: el pie se adelanta o se abre según la velocidad del tronco al aterrizar).

### 1.3 Optimización y evaluación
- **CMA-ES**, población 16, 20–25 generaciones. Cada candidato se prueba en 1 plano y 6 adoquines (de 12 semillas de entrenamiento).
- **Costo:** −velocidad + castigo por caída + 0,3 × fracción de tiempo con la rodilla sobre su par nominal + 0,3 × deriva lateral por metro (+ castigo sin vuelo en K3).
- **Dos rondas:**
  - Ronda 1: velocidad libre, sin ajuste del punto de apoyo.
  - Ronda 2: velocidad pedida **fija en 0,25 m/s**, con ajuste del punto de apoyo. Los pies P1–P3 se reoptimizaron 20 generaciones partiendo de K4 + P0.
- **Evaluación (siempre en terrenos nuevos):** 10 corridas en plano y **30 adoquines con semillas 100–129, que no se usaron al optimizar**, de 7 s cada una. Velocidad medida desde t = 3 s.
- **Empujón:** en plano, 0,5–4 N durante 0,1 s, frontal y lateral; se informa el mayor que aguanta sin caer.

---

## 2. Resultados

### 2.1 Tabla completa

| Marcha | Pie | v pedida | Plano: caídas | Plano: v real | Adoquín: caídas | Adoquín: v real (mín) | Rodilla sobre nominal | Vuelo | Empujón máx. (frontal / lateral) | Archivo |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 | P0 | 0.11 | 0/10 | 0.07 | 3/30 | 0.01 (-0.03) | 14 % | 0 % | 4.0 / 4.0 N | `eval_K1_P0.json` |
| K1 | P0 | 0.25 | 0/10 | 0.13 | 21/30 | 0.11 (0.04) | 36 % | 1 % | 4.0 / 3.0 N | `eval_K1_P0_v25.json` |
| K2 | P0 | 0.25 | 0/10 | 0.16 | 1/30 | 0.14 (0.06) | 42 % | 2 % | 4.0 / 4.0 N | `eval_K2_P0_v25.json` |
| K3 | P0 | 0.20 | 0/10 | 0.00 | 3/30 | 0.03 (0.01) | 28 % | 3 % | 2.0 / 4.0 N | `eval_K3_P0.json` |
| K3 | P0 | 0.25 | 0/10 | 0.09 | 3/30 | 0.06 (0.00) | 25 % | 10 % | 2.0 / 2.5 N | `eval_K3_P0_v25.json` |
| K4 | P0 | 0.17 | 0/10 | 0.13 | 4/30 | 0.07 (-0.03) | 26 % | 1 % | 3.0 / 4.0 N | `eval_K4_P0.json` |
| K4 | P0 | 0.25 | 0/10 | 0.18 | 1/30 | 0.16 (0.12) | 44 % | 2 % | 4.0 / 4.0 N | `eval_K4_P0_v25.json` |
| K4 | P0 | 0.25 | 0/10 | 0.21 | 0/30 | 0.18 (0.01) | 37 % | 4 % | 4.0 / 3.0 N | `eval_K4_P0_v25_extra.json` |
| K4 | P1 | 0.25 | 0/10 | 0.16 | 0/30 | 0.14 (0.04) | 43 % | 1 % | 4.0 / 4.0 N | `eval_K4_P1_v25.json` |
| K4 | P2 | 0.25 | 0/10 | 0.23 | 0/30 | 0.19 (0.13) | 35 % | 0 % | 3.0 / 3.0 N | `eval_K4_P2_v25.json` |
| K4 | P3 | 0.25 | 0/10 | 0.23 | 2/30 | 0.18 (0.08) | 40 % | 0 % | 4.0 / 4.0 N | `eval_K4_P3_v25.json` |

`eval_K4_P0_v25_extra.json` es K4 + P0 con 20 generaciones más, el mismo presupuesto que recibieron P1–P3 (§3.2).

Notas de lectura:
- "v pedida" 0,11–0,20 son de la ronda 1, donde el optimizador eligió la velocidad. Las de 0,25 son de la ronda 2.
- Ronda 1 de K2 (sin ajuste del punto de apoyo; el archivo se sobrescribió, los números son los impresos en la corrida): 6/30 caídas, 0,12 m/s en adoquín, 0,16 m/s en plano, empujón 2 / 4 N.
- Las marchas por defecto, sin optimizar, caminan en plano (K1 0,20; K2 0,31; K3 0,43; K4 0,34 m/s) y **se caen todas en adoquín**.

### 2.2 Marchas (pie plano P0)
- **K1 (ZMP):** muy estable al empuje pero casi no avanza en adoquín (0,01 m/s). El plan de ZMP supone un suelo plano; cada junta lo desarma. No sirve para la carrera.
- **K2 (paso rápido):** pasar de ronda 1 a ronda 2 (ajuste del punto de apoyo + velocidad fija) bajó las caídas de 6/30 a 1/30 y subió la velocidad en adoquín de 0,12 a 0,14 m/s.
- **K3 (trote):** sin vuelo real. El optimizador "prefiere" no trotar porque cada aterrizaje sobre adoquín es una caída posible.
- **K4 (tronco activo):** el mejor con pie plano: 1/30 caídas, 0,16 m/s en adoquín, 0,18 en plano.

**K1 y K3 con las mismas condiciones que K2 y K4** (0,25 m/s fija, ronda 2):
- **K1 empeora mucho:** se cae en **21 de 30** adoquines (0,11 m/s los que llegan). El plan de ZMP con pasos más rápidos no tolera las juntas; con más velocidad el control preventivo queda sin margen. Se descarta para la carrera.
- **K3 vuela algo más, pero no avanza:** 10 % del tiempo en el aire (antes 3 %), 3/30 caídas y solo **0,06 m/s** en adoquín (0,09 en plano). El robot salta casi en el sitio: con STS3215 no hay par para empujar hacia adelante y además despegar. Aguanta menos empujón (2 / 2,5 N).

### 2.3 Pies (con K4 a 0,25 m/s)

| Pie | Adoquín: caídas | Adoquín: v media | Peor corrida | Plano: v | Rodilla sobre nominal | Calentamiento (índice) | Empujón (frontal / lateral) |
|---|---|---|---|---|---|---|---|
| P0 plano (mismo presupuesto) | 0/30 | 0,18 | 0,01 | 0,21 | 37 % | 1,15 | 4 / 3 N |
| P1 balancín | 0/30 | 0,14 | 0,04 | 0,16 | 43 % | 0,92 | 4 / 4 N |
| **P2 balancín + dedo** | **0/30** | **0,19** | **0,13** | **0,23** | **35 %** | **0,97** | 3 / 3 N |
| P3 = P2 + suela blanda | 2/30 | 0,18 | 0,08 | 0,23 | 40 % | 1,08 | 4 / 4 N |

Velocidades en m/s. "Calentamiento" es la suma, en todas las articulaciones, de (par / par de bloqueo)² promediada en el tiempo, en adoquín: sirve para comparar, no es un límite.

- **P2 sale mejor o igual en casi todo:** sin caídas, la mayor velocidad en adoquín (por poco: 0,19 contra 0,18 del plano) y en plano, la peor corrida mucho mejor (0,13 contra 0,01 m/s), la rodilla menos cargada y menos calentamiento que el pie plano.
- **P1 (balancín sin dedo) queda por debajo del pie plano** en velocidad: sin el dedo, el pie curvo rueda demasiado y el robot pierde empuje al despegar. El dedo es la parte que hace funcionar al balancín.
- Con más generaciones, **todos los pies convergen a pasos cortos y rápidos**: ~0,15 s por paso (unos 6,5 pasos/s) y ~2 cm de altura de paso. Es un hallazgo de la marcha, no del pie: en adoquín conviene pisar seguido y corto para corregir el equilibrio a menudo.
- P2 aguanta un empujón algo menor (3 N contra 4 N). Es una sola prueba en plano por fuerza, así que la diferencia es gruesa.

- **P3 (P2 + contacto blando) no mejora a P2 en simulación:** 2/30 caídas y 0,18 m/s en adoquín, la rodilla un poco más cargada (40 %). El contacto blando hace que el pie se hunda y ruede menos limpio. Esto **no descarta la suela de TPU**: su beneficio principal, proteger los engranajes del impacto, no aparece en esta métrica, y el modelo de contacto de MuJoCo es una aproximación pobre del TPU real. La recomendación es construir P2 con una suela de TPU fina y firme, no esponjosa.

### 2.4 Brazos, tronco e inclinación (K4)
| Parámetro | P0 (ronda 2) | P0 (mismo presupuesto) | P1 | P2 | P3 |
|---|---|---|---|---|---|
| Giro de pelvis (± °) | 4,9 | 0,0 | 4,3 | 0,6 | 0,9 |
| Braceo (± °) | 14,6 | 25,0 | 12,1 | 14,7 | 22,4 |
| Inclinación por aceleración (k_acc) | 0,23 | 0,01 | 0,26 | 0,48 | 0,18 |
| Ajuste del apoyo k_sx (s) | 0,12 | 0,15 | 0,15 | 0,14 | 0,14 |
| Duración del paso T (s) | 0,18 | 0,15 | 0,16 | 0,15 | 0,15 |

El informe 07 calculaba +11–13 % de paso con ±10–15° de pelvis. **No se confirmó:** el optimizador la deja casi en cero, porque a esta velocidad el límite es el equilibrio en adoquín y no el largo del paso. El braceo sí lo mantiene en todos los casos, entre ±12 y ±25° (anula parte del giro del tronco). La inclinación al acelerar varía mucho entre corridas del optimizador (0,01 a 0,48), así que no es un parámetro decisivo a esta velocidad.

---

## 3. Cuánto confiar en estos números

1. **0/30 contra 1/30 caídas no es una diferencia estadísticamente clara.** Con 30 corridas, una caída más o menos está dentro del azar. Lo que sí separa a P2 es la **velocidad** (0,19 contra 0,14–0,16 m/s) y la carga de rodilla, que se miden en todas las corridas.
2. **Igual presupuesto de optimización.** P1–P3 se reoptimizaron 20 generaciones partiendo de K4 + P0; para que P0 no quede en desventaja, se le dieron también 20 generaciones más desde el mismo punto. **Con eso, la ventaja de P2 en velocidad media casi desaparece** (0,19 contra 0,18 m/s). Las diferencias que se sostienen son la peor corrida, la velocidad en plano y el calentamiento. Las velocidades por corrida no se guardaron, así que no hay prueba estadística de la diferencia de medias; tómese como "P2 igual o algo mejor, y más regular".
3. **El servo puede estar algo optimista:** `servo.py` usa una velocidad sin carga de 5,2 rad/s y la hoja de datos dice 4,72 rad/s. Las velocidades reales serían algo menores.
4. **El deslizamiento está sobrestimado:** se mide en el origen del tobillo, que se mueve aunque la suela no resbale (sobre todo con P1–P3, que ruedan). No lo uso para comparar pies.
5. **Es simulación:** el contacto de MuJoCo con TPU, la holgura de los engranajes y el retardo del bus serial no están modelados en detalle. La regla práctica es esperar 20–40 % menos en el robot real.

---

## 4. Recomendaciones

1. **Construir el pie P2** (balancín de talón y punta + dedo de TPU con bisagra flexible). Es barato, no empeora nada importante y da una marcha más regular, con menos carga en rodilla y servos. No esperar un salto grande de velocidad: en simulación es del orden de +9 % en adoquín y +10 % en plano, sin prueba estadística.
2. **Usar K4 como marcha base** (con pie plano ya llega a 0/30 caídas y 0,18 m/s en adoquín), con braceo de ±15–25° y pasos cortos de ~0,15 s; dejar el giro de pelvis desactivado.
3. **Reforzar la rodilla.** Llega al par de bloqueo en todas las marchas rápidas. Opciones, de menor a mayor costo: un STS3250 solo en rodilla (4,9 N·m), un resorte paralelo de rodilla que cargue el peso en el apoyo, o bajar 10–20 g de cada pie y tibia.
4. **Para pasar de ~0,2 m/s en adoquín** hace falta un controlador de equilibrio más fuerte que el ajuste lineal de Raibert: pasos de captura (capture-step) o una política entrenada con aprendizaje por refuerzo sobre estos mismos terrenos. Es el siguiente paso natural en simulación.
5. **Dejar el trote (K3) para después** de reforzar rodilla y cadera; con STS3215 no aparece.
6. **Validar en el robot real** con la prueba más simple: K4 + P0 y K4 + P2 en 5 m de adoquín real, 10 corridas cada uno, cronometradas.

---

## 5. Archivos

| Archivo | Qué es |
|---|---|
| `sim/marcha.py` | Controladores K1–K4, terreno de adoquín, función `correr` |
| `sim/cinematica.py` | Cinemática inversa analítica de la pierna (error < 1e-12 m contra MuJoCo) |
| `sim/optimizar_marcha.py` | Optimización CMA-ES |
| `sim/evaluar_marcha.py` | Evaluación en 30 adoquines nuevos y prueba de empujón |
| `sim/resumen_marcha.py` | Genera la tabla del §2.1 |
| `sim/grabar_marcha.py` | Videos MP4 |
| `sim/resultados/marcha/opt_*.json` | Parámetros óptimos de cada marcha y pie |
| `sim/resultados/marcha/eval_*.json` | Resultados de evaluación |
| `simulacion/marcha/*.mp4` (archivos del proyecto) | Videos de K2 y K4 en plano y adoquín |
