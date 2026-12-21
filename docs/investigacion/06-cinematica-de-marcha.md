# 06 — Cinemática de marcha: qué hace rápidos a los bípedos y qué adaptar a R1

> Fecha: 21-dic-2026. Base: **R1** (el candidato que ya se levanta solo en simulación; 1,88 kg, muslo y tibia de 10 cm, 6 ejes por pierna, servos STS3215 a 12 V).
> Meta del reglamento: **0,25 m/s estable sobre adoquín**, y estabilidad antes que velocidad.
>
> Convenciones (las mismas de los informes 01 a 05): **[F]** dato de una fuente abierta (lista al final); **[E]** estimación o cálculo propio; **[V]** por verificar.

---

## 0. Resumen

1. **Velocidad = largo de paso × pasos por segundo.** Los robots y atletas más rápidos ganan velocidad sobre todo con **pasos más largos y más fuerza contra el suelo**, no moviendo la pierna más rápido. Lo muestran los velocistas humanos (el tiempo de vuelo de la pierna casi no cambia entre corredores lentos y rápidos [F]) y Cassie (a más velocidad, pasos más largos y menos frecuentes, con fase aérea [F]).
2. **Para comparar robots de distinto tamaño hay que usar el número de Froude** (v²/gL). La meta de 0,25 m/s equivale a un Froude de **0,028** para R1 [E]. Es una caminata tranquila, sin necesidad de correr. NAO, con piernas casi iguales a las de R1, caminó a **0,34 m/s en el robot real** [F].
3. **El cuello de botella de R1 es la velocidad angular de la cadera, no el par.** Con STS3215 la cadera tiene unos 3,3 rad/s útiles. Eso pone un techo cinemático de **0,25 m/s (marcha ZMP clásica), 0,38 m/s (paso rápido sin doble apoyo) y 0,70 m/s (trote con fase de vuelo)** [E]. Son cotas superiores: la simulación dinámica dará menos.
4. **El servo de cadera vale más que el de rodilla para la velocidad.** Un STS3250 en el pitch de cadera sube los techos a **0,40 / 0,61 / 1,14 m/s**. En la rodilla solo permite más pasos por segundo, no más velocidad [E]. La rodilla sigue necesitando refuerzo, pero por par (levantarse y trotar), no por velocidad.
5. **Trotar exige ~1,4 N·m en la rodilla durante el apoyo**, por encima del nominal del STS3215 (0,98 N·m) [E]. Si se quiere probar el trote en serio, el resorte en paralelo de la rodilla (ya sugerido para levantarse) se vuelve casi obligatorio.
6. **Propuesta:** comparar en simulación tres cinemáticas sobre R1. **K1** ZMP/LIPM clásica (la referencia segura), **K2** paso rápido sin doble apoyo estilo NAO y **K3** trote con resorte aprendido por RL estilo Cassie. Mi apuesta es que **K2 gana en adoquín** y K3 gana en plano (sección 4).

---

## 1. Física básica de la velocidad

### 1.1 Descomposición

- **v = s · f**, con *s* el largo de paso y *f* los pasos por segundo.
- **Fracción de vuelo *r*** (*swing ratio*): parte del ciclo en que cada pie está en el aire. Con r < 0,5 hay doble apoyo (caminata lenta y estable). Con r = 0,5 no hay doble apoyo (caminata dinámica). Con r > 0,5 hay instantes con los dos pies en el aire (correr o trotar). Cassie y casi todas las políticas de RL modernas describen su marcha con solo dos números: *r* y la frecuencia [F].
- **Desfase entre pies:** 0,5 de ciclo para caminar y correr, 0 para saltar con los dos pies [F].

### 1.2 Escalar con el número de Froude

Fr = v²/(g·L), con L el largo de pierna. Animales y robots de formas parecidas cambian de marcha a Froude parecidos: la transición de caminar a correr ocurre cerca de Fr ≈ 0,5 [V].

| Robot | v (m/s) | L (m) | Froude | Fuente de v |
|---|---|---|---|---|
| Lightning (Honor), pico | 14,5 | 1,05 | 20,4 | [F] |
| Lightning, media en 100 m | 10,73 | 1,05 | 11,2 | [F] (9,32 s) |
| Usain Bolt, pico | ~12,4 [V] | ~1,0 [E] | 15,7 | — |
| Cassie, media en 100 m | 4,04 | ~0,9 [E] | 1,85 | [F] (24,73 s) |
| NAO, rUNSWift Walk2014 (real) | 0,34 | ~0,21 [E] | 0,056 | [F] |
| NAO, simulado y optimizado con GA | 0,805 | ~0,21 [E] | 0,31 | [F] |
| QRIO corriendo | 0,23 | ~0,25 [E] | 0,022 | [F] |
| **R1, meta** | **0,25** | **0,23** | **0,028** | reglamento |

Lectura: la meta de R1 está en el mismo Froude que QRIO "corriendo" y por debajo del NAO real. **No necesitamos correr para cumplir la meta; necesitamos caminar bien sobre adoquín.** Correr tendría sentido si se quiere ir 2 o 3 veces más rápido que la meta.

---

## 2. Robots analizados

### 2.1 Honor "Lightning" y Tiangong Ultra — los que superaron a Usain Bolt

- **Lightning (Honor):** 100 m en **9,32 s** en una prueba previa a los II Juegos Mundiales de Robots Humanoides (Pekín, ago-2026), con pico de **14,5 m/s** [F]. Mide 169 cm; tenía **piernas de 95 cm** en la media maratón de abril y luego **las alargaron 10 cm, a 1,05 m**, para los Juegos [F]. Par pico de piernas de **400 N·m** y **refrigeración líquida de más de 4 L/min**, adaptada de los teléfonos de Honor [F]. Ganó la media maratón de Pekín (21 km) en 50:26 [F]. Honor no publicó grados de libertad, actuadores, cadencia ni el método de control [F].
- **Tiangong Ultra (Beijing Humanoid Robot Innovation Center):** ganó la final de 100 m de los Juegos en **8,64 s**, después de marcas de 9,39 s y 8,86 s [F]. Pesa ~75 kg [F]. Usa **tres estrategias de carrera entrenadas en simulación**: dos más rápidas pero menos probadas y una más confiable, que fue la que usaron [F]. Mantiene la línea con GNSS y dos lidar [F]. **No frenó bien y chocó contra la pared acolchada al final** [F]. El ingeniero principal dijo que las siguientes versiones deberían ser más livianas, frenar mejor y usar una postura de carrera más segura [F].

- **MirrorMe "Bolt"** (feb-2026), antes de los Juegos: 10 m/s de pico, 175 cm y 75 kg; solo se atribuye a "control de locomoción, equilibrio dinámico y accionamientos de alto desempeño" [F].

**Patrones:**
- **Pierna larga = paso largo.** Alargar la pierna 10 cm fue una de las pocas mejoras que Honor hizo pública. A igual Froude, v crece con √L.
- **Potencia sostenida, no solo pico:** la refrigeración líquida existe porque a esa potencia el límite es térmico.
- **Varias políticas de RL, y se usa la más confiable.** Tiangong eligió la estrategia probada por encima de la más rápida, igual que nuestra regla de estabilidad antes que velocidad.
- **Arrancar y frenar son parte de la carrera.** El récord terminó contra una pared. Cassie reportó lo mismo: lo más difícil fue arrancar desde quieto y detenerse sin caer [F].
- **Braceo** para equilibrar el giro (descrito en general, sin datos [F]).

**Qué adaptar:** (a) pierna tan larga como lo permitan el levantarse y el par de rodilla; (b) varias políticas o parámetros, eligiendo la más robusta; (c) incluir arranque y frenado en las pruebas; (d) medir temperatura de servos en recorridos de 100 m.

### 2.2 Cassie (Oregon State / Agility Robotics) — récord de 100 m de 2022

- 100 m en **24,73 s** (Guinness) desde parado, teleoperado, sin sensores externos [F]. El paper de 2025 que describe la optimización reporta corridas reales de 24,37 a 27,38 s y **más de 4 m/s**; en simulación llega a 5 m/s [F].
- **Pierna tipo avestruz con resortes** (marcha "elástica, de ave") [F]. Los motores van cerca de la pelvis y la pierna es liviana [V].
- **Control:** política LSTM a 40 Hz que da posiciones objetivo a 10 motores, con PD a 2 kHz [F]. La marcha se fija con dos parámetros: **fracción de vuelo 0,4–0,8 y frecuencia de zancada 1,25–1,875 Hz** [F]. Recompensa periódica con relojes de fase por pie: en vuelo se penaliza la fuerza en el pie, en apoyo se penaliza la velocidad del pie [F].
- **Cómo gana velocidad:** entre 2 y 4 m/s la optimización **bajó la frecuencia y subió la fracción de vuelo** hasta saturarla cerca de 4 m/s: pasos largos, poco frecuentes y con fase aérea notable. Solo a la velocidad máxima vuelve a subir la frecuencia [F].
- **Qué lo limitó:** el **motor de roll de cadera se saturó por encima de ~3 m/s**, lo que topó la fuerza contra el suelo [F].
- Comparado con humanos: el largo de zancada sube con la velocidad y se aplana al final, igual que en personas [F].

**Qué adaptar:** (a) describir la marcha con *r* y frecuencia, y dejar que la optimización elija; (b) recompensa periódica con relojes de fase, que es fácil de implementar en MuJoCo; (c) revisar el par de **roll de cadera**: en marcha rápida es el que balancea el cuerpo de lado a lado, y en Cassie fue el primero en saturar.

### 2.3 Velocistas humanos (Weyand et al., 2000) — el patrón de fondo

- 33 personas en caminadora, con velocidades máximas de 6,2 a 11,1 m/s: el más rápido aplicaba **1,26 veces más fuerza por kg** que el más lento, y **el tiempo de vuelo de la pierna no variaba de forma significativa** (P = 0,18) [F].
- Conclusión del paper: se corre más rápido empujando más fuerte el suelo, no moviendo más rápido las piernas [F].

**Qué adaptar:** para R1, "empujar más fuerte" significa pasos más largos con un buen empuje del tobillo al final del apoyo. Así se reparte el trabajo entre tobillo, rodilla y cadera, en vez de pedirle todo a la velocidad de la cadera (que, como se ve en la sección 3, es nuestro límite).

### 2.4 NAO con la marcha rUNSWift Walk2014 (RoboCup) — el más parecido en escala

- NAO mide 58 cm, con muslo y tibia de ~10 cm, casi como R1 [V]. **0,34 m/s en pruebas reales** (frente a 0,22 m/s en 2010), limitado a 0,30 m/s en competencia [F].
- **Cada paso dura 0,23 s (~4,3 pasos/s) y no hay doble apoyo** [F].
- **El pie se levanta solo 10–20 mm** [F].
- **Péndulo invertido separado en plano frontal y sagital** [F]. En el plano frontal **el pie de apoyo cambia cuando el centro de presión medido cruza el cero** (sensores de presión en los pies), con un respaldo por tiempo [F]. En el plano sagital **el pitch del tobillo es proporcional al giróscopo Y filtrado** [F].
- El pie de apoyo se mueve a velocidad constante y el de vuelo sigue una parábola. Los cambios de comando valen desde el paso siguiente [F].
- En simulación, otro grupo llegó a **0,805 m/s** con un LIPM extendido, **dejando oscilar la altura del CdM y moviendo el torso**, y optimizando 8 parámetros con algoritmo genético (frente a 0,53 m/s ajustado a mano) [F].

**Qué adaptar:** casi todo. Es la evidencia de que **un robot del tamaño de R1, con servos de posición, llega a la meta caminando**. Lo más valioso: (a) pasos muy rápidos sin doble apoyo; (b) cambio de pie disparado por un sensor (presión o IMU del pie) en vez de un reloj fijo, que en adoquín es clave; (c) realimentación del giróscopo al tobillo, que es barata; (d) optimizar unos pocos parámetros en simulación (CMA-ES, que ya usamos para levantarse).

### 2.5 Disney BDX, Open Duck Mini y ToddlerBot — RL que imita una referencia

- Los tres caminan con **una política de RL que imita un movimiento de referencia** y recibe una señal de fase. ToddlerBot genera esa referencia con una **solución cerrada de ZMP** [F]. Open Duck Mini usa un generador propio de movimientos de referencia y corre en una Raspberry Pi Zero 2W [F]. BDX mezcla varias políticas (pararse, caminar, animaciones) [F; informe 01].
- ToddlerBot usa una **rodilla por paralelogramo** que sube el motor y baja la inercia de la pierna [F].
- BDX usa **suela redondeada de espuma** en lugar de roll de tobillo [F; informe 01].
- Ninguno publica velocidades altas: estos robots priorizan robustez y apariencia, no velocidad [F/V].

**Qué adaptar:** (a) usar la marcha clásica (K1 o K2) **como referencia** para una política de RL, en vez de entrenar desde cero; (b) mi cálculo indica que bajar la inercia de la pierna ayuda poco a la velocidad de R1 (la cadera usa ~0,35 N·m al balancear la pierna, lejos del límite de par [E]), así que el paralelogramo no es prioridad por velocidad, aunque sí por choque de piernas y por alto de paso.

### 2.6 Sony QRIO — el primer humanoide pequeño que "corrió"

- ~0,6 m y 7,3 kg; Guinness lo reconoció en 2005 como el primer bípedo en correr, con los dos pies en el aire a la vez, a **0,23 m/s** [F].
- **Patrón:** a esta escala, correr se logró como demostración técnica, sin ganar velocidad frente a caminar rápido (NAO caminando va más rápido). Correr con robots chicos se justifica solo con actuadores que den mucha potencia de pico.

---

## 3. Límite cinemático de R1 con sus servos

Script: `sim/limite_marcha.py` (reproduce todos los números de esta sección). Es un modelo simple: perfiles de mínimo jerk, curva par-velocidad lineal del servo y 80 % de margen. **No modela el equilibrio**, así que da cotas superiores, no predicciones.

Supuestos [E]: altura de cadera de 0,218 m con la rodilla a 40°; pierna de 0,265 kg con inercia de 0,0079 kg·m² respecto a la cadera (masas de `modelos.py`); STS3215 a 4,72 rad/s sin carga y 2,94 N·m de bloqueo; despeje del pie de 20 mm en K1 y 15 mm en K2 y K3 (juntas de 5–15 mm en el adoquín).

### 3.1 Resultados (velocidad máxima en m/s)

| Configuración de servos | K1 ZMP (r = 0,40) | K2 paso rápido (r = 0,50) | K3 trote (r = 0,65) |
|---|---|---|---|
| **Base: STS3215 en todo** | **0,25** a 1,75 pasos/s | **0,38** a ~2,5–2,75 pasos/s | **0,70** a ~3,25–3,5 pasos/s |
| Cadera STS3215 con correa 1,5:1 (más rápida, menos par) | 0,32 | 0,49 | 0,91 |
| Cadera STS3250 | 0,40 | 0,61 | 1,14 |
| Cadera y rodilla STS3250 | 0,41 | 0,62 | 1,15 |

### 3.2 Qué dice

1. **Lo que limita es la velocidad angular de la cadera al balancear la pierna** (unos 3,3 rad/s útiles con STS3215). El par para balancearla es bajo (~0,35 N·m).
2. **La rodilla limita la cadencia, no la velocidad.** Para despejar 15 mm hay que flexionar ~20° extra y volver en medio vuelo; con 20 mm, ~26°. Por eso K1 no pasa de 1,75 pasos/s: con doble apoyo, el tiempo en el aire es corto.
3. **K1 queda justo en la meta (0,25 m/s) y sin margen.** K2 deja ~50 % de margen sobre la meta. K3 la triplica en teoría.
4. **K3 cuesta par de rodilla:** con 35 % de apoyo por pie, la fuerza pico es ~2,2 veces el peso y la rodilla necesita ~1,4 N·m en el apoyo, frente a ~0,6 N·m caminando. Supera el nominal del STS3215 (0,98 N·m), con riesgo de calentamiento en 100 m.
5. **Mejor inversión para velocidad:** STS3250 en los **dos pitch de cadera**. Para rodillas (levantarse y trotar), un **resorte en paralelo** sigue siendo lo más barato (informes 02 y 04).

---

## 4. Tres cinemáticas para comparar en simulación (sobre R1)

Las tres usan el mismo R1, el mismo terreno (`terreno.py`, plano y adoquín) y el mismo modelo de servo (`servo.py`), y se comandan con la misma interfaz de teleoperación (velocidad hacia adelante, lateral y giro).

### K1 — Marcha ZMP/LIPM clásica ("la segura")

- **Inspiración:** ToddlerBot (su referencia ZMP), ROBOTIS OP3 y Kondo.
- **Cómo:** péndulo invertido lineal con CdM a altura constante, control por *preview* del ZMP, **20 % de doble apoyo** (r = 0,40), pie plano paralelo al suelo y despeje de 20 mm.
- **Parámetros a optimizar:** duración del paso, largo de paso, ancho de paso, altura del CdM, despeje y ganancias del tobillo.
- **Esperado:** la más estable quieta y a baja velocidad, pero **topada en ~0,25 m/s** por cinemática. Sirve de línea base y de referencia para RL.

### K2 — Paso rápido sin doble apoyo ("estilo NAO")

- **Inspiración:** rUNSWift Walk2014 (NAO) y el LIPM extendido optimizado con GA.
- **Cómo:** r = 0,50 (sin doble apoyo), **2,5–3 pasos/s**, pasos de 12–15 cm, despeje de 15 mm. **El cambio de pie lo dispara la IMU del pie o el contacto**, con respaldo por tiempo. Pitch de tobillo realimentado con el giróscopo. Se deja oscilar la altura del CdM y se usa braceo opuesto a la pierna para cancelar el giro (R1 tiene brazos de 3 ejes, así que no cuesta servos extra).
- **Parámetros a optimizar con CMA-ES:** periodo, despeje, oscilación del CdM, inclinación del torso, amplitud del braceo y ganancias.
- **Esperado:** la mejor relación velocidad/estabilidad en adoquín; techo cinemático de ~0,38 m/s.

### K3 — Trote con resorte, aprendido por RL ("estilo Cassie")

- **Inspiración:** Cassie (recompensa periódica, r y frecuencia como comandos, pierna elástica) y las tres estrategias de Tiangong Ultra.
- **Cómo:** política PPO en MuJoCo con relojes de fase por pie, **r = 0,60–0,65** con fase de vuelo corta, 3–3,5 pasos/s. K2 sirve como movimiento de referencia en las primeras etapas. Se prueba con y sin **resorte en paralelo en la rodilla** (rigidez a definir).
- **Esperado:** la más rápida en plano (techo de ~0,7 m/s), pero con más impactos y par de rodilla. Hay que ver si el vuelo se vuelve peligroso cuando el pie cae en una junta.
- **Riesgo:** es la más costosa de desarrollar (horas de entrenamiento y *sim-to-real*).

### 4.1 Cómo compararlas

| Métrica | Cómo se mide |
|---|---|
| Velocidad media en 10 m | plano y adoquín, comando de máxima velocidad estable |
| Caídas por 100 m | 30 corridas por terreno, con semillas de adoquín distintas |
| Robustez a empujones | empujón lateral y frontal de magnitud creciente hasta caer |
| Par y tiempo sobre el nominal | pico y % del tiempo por articulación (rodilla y roll de cadera, como en Cassie) |
| Calor del servo | integral de I² como aproximación, en una corrida de 100 m |
| Costo de transporte | energía eléctrica / (peso × distancia) |
| Arranque y frenado | distancia y caídas al pasar de 0 a v_max y de v_max a 0 |
| Giro | radio mínimo a velocidad máxima |

Criterio de selección (para discutir): la marcha ganadora es la de mayor velocidad con **0 caídas en 30 corridas de adoquín**, siguiendo la regla de estabilidad antes que velocidad. Si K2 y K3 empatan, gana la más simple.

---

> Actualización 21-dic-2026: se suma una cuarta marcha, **K4 "tronco activo"** (rotación de pelvis, braceo e inclinación). Ver informe 07. El diseño de pie para trotar está en el informe 08.

## 5. Recomendaciones para el diseño de R1 que salen de este análisis

1. **Pitch de cadera con STS3250** (o con una correa que acelere la STS3215). Es lo que más sube el techo de velocidad [E].
2. **Resorte en paralelo en la rodilla:** sirve para levantarse y para trotar [E].
3. **IMU en cada pie** para disparar el cambio de apoyo (NAO usa presión; EVAL-03 usa IMU, informe 01).
4. **Revisar el par del roll de cadera** en marcha rápida: en Cassie fue el primero en saturar [F].
5. **Despeje del pie mínimo y adaptable:** cada milímetro de despeje cuesta cadencia en la rodilla [E].
6. **Braceo** coordinado en K2 y K3.
7. **Probar arranque y frenado**, no solo velocidad crucero (Tiangong y Cassie).
8. **No alargar la pierna todavía** (confirmado por Danna el 21-dic-2026): alargarla sube la velocidad con √L, pero también el par de rodilla al levantarse. Se decide después de comparar las marchas.

## 6. Incertidumbres

- Lightning y Tiangong Ultra publican muy poco: los patrones se infieren de lo poco que hay.
- El largo de pierna de NAO, QRIO, Cassie y Usain Bolt es una estimación mía [E]; los Froude son aproximados.
- El límite de la sección 3 es cinemático; el equilibrio en adoquín bajará esas cifras. La simulación dirá cuánto.
- La curva par-velocidad real del STS3215 se reemplaza con la del banco de pruebas.

## Fuentes (páginas que abrí)

- Al Jazeera, "Usain Bolt's 100m record broken at World Humanoid Robot Games", 22-ago-2026: https://www.aljazeera.com/sports/2026/8/22/usain-bolts-100m-record-broken-at-world-humanoid-robot-games
- Interesting Engineering, Lightning de Honor: https://interestingengineering.com/ai-robotics/chinas-humanoid-robot-beat-usain-bolts-record
- Humanoid Press, ficha de Honor Lightning: https://humanoid.press/database/humanoid-press-database-honor-lightning/
- CGTN, "Tiangong Ultra sets 100m record as World Humanoid Robot Games close": https://news.cgtn.com/news/2026-08-27/Tiangong-Ultra-sets-100m-record-as-World-Humanoid-Robot-Games-close-1PWx9LjZDC8/p.html
- GCN, Tiangong Ultra en 8,86 s: https://gcn.com/beijing-track-robot-crossed-100-meter/22753/
- eWeek, MirrorMe "Bolt" (10 m/s, 175 cm, 75 kg): https://www.eweek.com/news/bolt-humanoid-robot-speed-record/
- "Optimizing Bipedal Locomotion for The 100m Dash With Comparison to Human Running" (Cassie), arXiv 2508.03070: https://arxiv.org/html/2508.03070v1
- IEEE Spectrum, récord de Cassie: https://spectrum.ieee.org/bipedal-robot-world-record-speed
- Siekmann et al., "Sim-to-Real Learning of All Common Bipedal Gaits via Periodic Reward Composition", arXiv 2011.01387: https://ar5iv.labs.arxiv.org/html/2011.01387
- Weyand et al. 2000, "Faster top running speeds are achieved with greater ground forces not more rapid leg movements": https://pubmed.ncbi.nlm.nih.gov/11053354/
- Hengst, rUNSWift Walk2014 Report: https://cgi.cse.unsw.edu.au/~robocup/2014ChampionTeamPaperReports/20140930-Bernhard.Hengst-Walk2014Report.pdf
- "A Fast and Stable Omnidirectional Walking Engine for the Nao Humanoid Robot", arXiv 1906.06932: https://arxiv.org/pdf/1906.06932
- ToddlerBot, arXiv 2502.00893: https://arxiv.org/html/2502.00893v4
- Open Duck Mini: https://github.com/apirrone/Open_Duck_Mini y Hackaday: https://hackaday.com/2025/04/05/disneys-bipedal-bdx-series-droid-gets-the-diy-treatment
- QRIO (Wikipedia): https://en.wikipedia.org/wiki/QRIO
