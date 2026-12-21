# 07 — Brazos, torso e inclinación: ¿ayudan a correr más rápido? Propuesta de una cuarta marcha (K4)

> Fecha: 21-dic-2026. Sigue al informe 06. Base: R1 (1,88 kg; brazos de 3 ejes con ~0,155 kg cada uno; cadera de 6 ejes por pierna, incluido el yaw). Largo de pierna confirmado: no se cambia por ahora.
> Convenciones: **[F]** fuente abierta; **[E]** cálculo o criterio propio; **[V]** por verificar.
> Cálculos: `sim/brazos_pelvis_pie.py` (usa el modelo de `sim/limite_marcha.py`).

---

## 0. Resumen

1. **Los brazos no hacen correr más rápido de forma directa; hacen que correr rápido cueste menos y sea más estable.** En personas, correr sin bracear cuesta entre 3 y 13 % más energía [F]. En caminata, sujetar los brazos sube el momento de giro contra el suelo un 63 % [F]. En robots, liberar los brazos permitió a una política de RL seguir comandos de 3,5–4 m/s (en simulación) donde la versión con brazos fijos fallaba [F].
2. **En R1, caminando, el momento de giro de las piernas es pequeño:** ~0,08 N·m frente a ~0,5 N·m que la fricción de un pie aguanta [E]. **Al trotar sí importa:** en cada fase de vuelo (~86 ms) el torso giraría ~7° si nada lo compensa [E]. Los brazos son entonces necesarios.
3. **Los servos de hombro no alcanzan a cancelar todo el giro.** Harían falta 4,9–6,3 rad/s y el STS3215 da ~3,8 útiles [E]: con brazos casi estirados se cancela un 60–75 %. A diferencia de las personas, **en R1 conviene bracear con el codo poco doblado**, porque así cada grado de hombro mueve más momento.
4. **Inclinarse hacia adelante sirve para acelerar y frenar, no para subir la velocidad máxima.** Para pasar de 0 a 0,38 m/s en medio segundo basta con ~4,4° de inclinación [E]. En velocistas, lo que más se relaciona con la velocidad es orientar la fuerza contra el suelo hacia adelante (R² ≈ 0,95) [F], y eso se logra inclinándose al arrancar.
5. **El hallazgo más útil es la rotación de pelvis.** R1 ya tiene cadera yaw: girar la pelvis ±10–15° en cada paso alarga el paso 1,6–2,3 cm **sin pedirle más velocidad al pitch de cadera**, que era el cuello de botella. Sube el techo de K2 de 0,38 a **0,42–0,43 m/s** (+11–13 %) [E]. Más de 15° no ayuda, porque entonces se satura el servo de yaw.
6. **Propuesta K4, "tronco activo":** K2 más rotación de pelvis, braceo opuesto con codo casi estirado, inclinación proporcional a la aceleración pedida y ajuste fino del centro de masa con los brazos. Se puede usar en marcha o en trote.

---

## 1. Qué hacen los brazos al correr

### 1.1 En personas

- **Cancelan el giro de las piernas.** Al avanzar, una pierna va hacia adelante y la otra hacia atrás, lo que hace girar el cuerpo alrededor del eje vertical. Los brazos se mueven al revés y lo compensan. Collins, Adamczyk y Kuo midieron, caminando a 1,25 m/s, un momento vertical pico contra el suelo de **3,0 N·m con braceo normal, 5,0 N·m con los brazos atados (+63 %) y 8,8 N·m con braceo invertido** [F].
- **Ahorran energía.** En esa misma caminata, sujetar los brazos costó **12 % más** y el braceo invertido **26 % más** [F]. Corriendo, restringir los brazos subió el costo entre **3 % (brazos atrás), 9 % (cruzados al pecho) y 13 % (manos en la cabeza)** [F]. Sin brazos, el cuerpo **gira más los hombros y la pelvis** para compensar [F].
- **Son casi pasivos.** Un modelo con brazos sueltos, sin ningún par en hombros ni piernas, ya produce un braceo como el humano. El par real de hombro es menos del 25 % del necesario para sostener el brazo horizontal [F].
- **No mejoran el equilibrio lateral al correr:** quitar el braceo no cambió la variabilidad del ancho de paso [F].

### 1.2 En robots

- **XBot-L (simulación, RL):** se liberaron el hombro y el codo (4 de 16 articulaciones) y se penalizó el momento angular total. Con eso la política siguió comandos de **3,5 m/s en entrenamiento y 4,0 m/s en MuJoCo sin caerse**. La versión base, con recompensas fijas, falló a altas velocidades y volvió a caminar lento [F]. Además, en el currículo la base pudo bajar con la velocidad, se exigió despeje del pie y el ciclo de marcha se acortó un 5 % en cada etapa, hasta 0,48 s [F]. No hubo prueba en un robot real [F].
- **Humanoide del MIT (24,9 kg, real hasta 1,3 m/s):** brazos y piernas son dos agentes de RL distintos. Los brazos siguen una referencia de momento angular vertical. Frente a brazos fijos, la región de recuperación ante empujones fue **~23 % mayor** y el momento de giro contra el suelo fue el más bajo, lo que asocian con menos deslizamiento de los pies [F]. **Un braceo pasivo sin esa recompensa fue el peor** [F].
- **Brazos y cintura para marcha rápida (BIT, solo simulación a 2 km/h):** diseñaron un braceo y un movimiento de cintura que compensan el giro de la pierna en vuelo para evitar que el pie se deslice [F].
- **Lightning y Tiangong Ultra** bracean al correr, pero no publican cómo lo controlan [F; informe 06].

### 1.3 Qué significa para R1 (cálculo propio [E])

| Marcha | Momento de giro de las piernas | Fricción de giro de un pie (μ = 0,8) | Fase de vuelo | Giro del torso en vuelo sin brazos |
|---|---|---|---|---|
| K1 ZMP, 0,25 m/s | 0,05 N·m | ~0,5 N·m | no | — |
| K2 paso rápido, 0,38 m/s | 0,08 N·m | ~0,5 N·m | no | — |
| K3 trote, 0,70 m/s | 0,14 N·m | ~0,5 N·m | ~86 ms por paso | **~7° por paso** |

- **Caminando**, el pie de apoyo aguanta el giro sin resbalar: los brazos ayudan, pero no son críticos.
- **Trotando** no hay pie en el suelo durante el vuelo, así que el giro se acumula en el torso: ~7° por paso sacuden la IMU y desvían el rumbo. **Para K3 y K4 en trote, el braceo es necesario.**
- **Cancelación completa:** el hombro tendría que girar a 4,9 rad/s (K2) o 6,3 rad/s (K3). El STS3215 da ~3,8 rad/s útiles, así que **se cancela un 60–75 %**. Con el codo a 90° haría falta todavía más velocidad, porque el brazo corto lleva menos momento: **en R1 el codo va casi estirado (10–30°)**, al revés que en un velocista.
- **Mover el centro de masa con los brazos:** llevar los dos brazos 45° adelante mueve el CdM 0,9 cm; a 90°, 1,3 cm. Es poco, pero rápido y gratis: sirve para afinar el equilibrio adelante-atrás sin tocar las piernas.

---

## 2. Inclinación del torso

### 2.1 Lo que se sabe

- En velocistas de élite, la velocidad se relaciona sobre todo con **la orientación de la fuerza contra el suelo hacia adelante** (R² ≈ 0,95) y con la fuerza horizontal (R² ≈ 0,89) [F]. Esa orientación es máxima en la salida, cuando el cuerpo va muy inclinado, y se va enderezando a medida que la velocidad sube [V].
- A velocidad constante no hace falta fuerza horizontal neta (a esta escala el aire es despreciable [E]), así que **la inclinación no sube la velocidad máxima**.
- **Tiangong Ultra** chocó contra la pared al final por no poder frenar. Su ingeniero habló de una "postura de carrera más segura" [F; informe 06]: frenar exige inclinarse hacia atrás a tiempo.

### 2.2 Qué significa para R1 (péndulo invertido, CdM a 25 cm [E])

| Maniobra | Aceleración | Inclinación necesaria | CdM delante del CoP |
|---|---|---|---|
| 0 → 0,38 m/s en 1 s | 0,38 m/s² | 2,2° | 1,0 cm |
| 0 → 0,38 m/s en 0,5 s | 0,76 m/s² | 4,4° | 1,9 cm |
| 0 → 0,70 m/s en 0,5 s | 1,40 m/s² | 8,1° | 3,6 cm |

- R1 no tiene cintura, así que se inclina doblando las dos caderas. Eso mueve el rango de trabajo del pitch de cadera hacia la flexión, pero no le quita velocidad.
- **Uso recomendado:** inclinación proporcional a la aceleración que pide el operador (λ = atan(a/g), con tope de ~8°), más 2–3° fijos para cargar la parte delantera del pie al empujar. Para frenar, el mismo mecanismo al revés.

**Respuesta a tu hipótesis:** inclinar el robot y moverlo junto con brazos y torso **sí ayuda**, pero de otra forma que la esperada. Inclinarse sirve para arrancar y frenar más rápido; el braceo sirve para mantener el rumbo y ahorrar energía. Lo que **sí sube la velocidad máxima es la rotación de pelvis** (sección 3), que entra en la misma familia de movimientos del tronco.

---

## 3. Rotación de pelvis: paso más largo sin cadera más rápida

En personas, la pelvis gira en cada paso alrededor del eje vertical: la cadera de la pierna que avanza va adelante y la otra atrás. Así el paso es más largo con el mismo ángulo de pierna. Sin braceo, esa rotación aumenta [F].

En R1, el yaw de cadera de la pierna de apoyo puede girar la pelvis ±ψ. Cada paso gana **≈ 9 cm · sen ψ** de largo (distancia entre caderas de 9 cm) sin mover más el pitch de cadera, que es el servo que limita la velocidad (informe 06).

| ψ | Paso extra | Techo K1 | Techo K2 | Techo K3 |
|---|---|---|---|---|
| 0° | 0 | 0,25 | 0,38 | 0,70 |
| ±10° | 1,6 cm | 0,28 | **0,42** | 0,75 |
| ±15° | 2,3 cm | 0,29 | **0,43** | 0,74 |
| ±20° | 3,1 cm | 0,29 | 0,41 | 0,69 |

(Velocidades en m/s; cotas cinemáticas [E].) Más allá de ±15° el yaw de cadera se vuelve el nuevo cuello de botella. Lo combinaría con el braceo, porque la pelvis girando también genera momento de giro.

---

## 4. Propuesta: K4, "tronco activo"

**Idea:** usar todo lo que está por encima de las piernas (pelvis, torso y brazos) para que las piernas trabajen menos y el robot vaya más derecho. Parte de K2, porque es la marcha que más prometía en adoquín.

| Componente | Cómo | Por qué | Fuente |
|---|---|---|---|
| Base | K2: sin doble apoyo, 2,25–2,75 pasos/s, cambio de pie disparado por la IMU del pie | Mejor relación velocidad/estabilidad | informe 06 |
| Rotación de pelvis | Yaw de cadera de la pierna de apoyo, ±10–12°, en fase con el paso | +11 % de techo sin exigir más al pitch de cadera | §3 [E], humanos [F] |
| Braceo | Pitch de hombro opuesto a la pierna del mismo lado, codo a 10–30°, amplitud ajustada para cancelar el giro hasta el límite del servo | Rumbo estable y menos deslizamiento del pie; imprescindible si hay vuelo | Collins 2009, MIT, XBot-L [F] |
| Inclinación | λ = atan(a/g) según la aceleración pedida, tope de 8°, más 2–3° fijos | Arranque y frenado más rápidos, sin caerse | §2 [E], velocistas [F] |
| Ajuste del CdM | Ambos brazos adelante o atrás ±1 cm de CdM, corrección rápida del controlador | Equilibrio adelante-atrás sin tocar las piernas | §1.3 [E] |
| Altura variable | El CdM baja ~1 cm a alta velocidad | Ayudó al NAO simulado y a XBot-L | informe 06, [F] |

**Dos versiones para simular:**
- **K4-a, clásica:** todos los parámetros de arriba como funciones de la fase, optimizados con CMA-ES igual que K2. Si gana, es la opción más simple para el robot real.
- **K4-b, RL:** la política controla piernas y brazos, con recompensa por momento angular bajo (como XBot-L y MIT) y K4-a como movimiento de referencia. Es la que permitiría trotar (r ≈ 0,6) con el torso estable.

**Esperado [E]:** techo de ~0,42 m/s caminando (frente a 0,38 en K2), mejor arranque y frenado, y menos desvío de rumbo. En trote, el braceo debería reducir el giro del torso en vuelo de ~7° a ~2–3° por paso.

**Prueba de aislamiento:** para saber qué aporta cada pieza, correr K4 con cada componente apagado (sin pelvis, sin braceo, sin inclinación) y comparar con K2. Mismas métricas del informe 06 §4.1, más **desvío de rumbo en 10 m** y **giro del torso por paso** (IMU).

**Costo de hardware:** ninguno. R1 ya tiene yaw de cadera y hombros de 3 ejes. Solo hay que vigilar el par del yaw de cadera, que no se había exigido hasta ahora.

---

## 5. Incertidumbres

- Las masas de los brazos y el torso son las de `modelos.py`, no de un CAD.
- El momento de giro de las piernas sale de un modelo de masa concentrada; la simulación MuJoCo dará el valor real.
- La fricción de giro del pie depende de la suela (informe 08) y del adoquín real.
- XBot-L no se probó en un robot real; el humanoide del MIT, sí, pero a 1,3 m/s y sin comparar velocidad.

## Fuentes (páginas que abrí)

- Collins, Adamczyk y Kuo (2009), "Dynamic arm swinging in human walking": https://pmc.ncbi.nlm.nih.gov/articles/PMC2817299
- Arellano y Kram (2014), "The metabolic cost of human running: is swinging the arms worth it?": https://pmc.ncbi.nlm.nih.gov/articles/PMC4296200
- "Achieving Stable High-Speed Locomotion for Humanoid Robots with Deep Reinforcement Learning" (XBot-L), arXiv 2409.16611: https://arxiv.org/html/2409.16611v1
- Lee, Jeon y Kim, "Learning Humanoid Arm Motion via Centroidal Momentum Regularized Multi-Agent RL", arXiv 2507.04140: https://arxiv.org/html/2507.04140v1
- "The arm and waist motion design of humanoid robot for fast walking" (BIT): https://pure.bit.edu.cn/en/publications/the-arm-and-waist-motion-design-of-humanoid-robot-for-fast-walkin/
- Rabita et al. (2015), "Sprint mechanics in world-class athletes": https://pubmed.ncbi.nlm.nih.gov/25640466/
