# 03 · Caminar sobre adoquín: pies, marcha, morfología e inspiración no robótica

> Investigación exploratoria para el bípedo teleoperado de ~40 cm y ~2 kg que debe recorrer 50–100 m sobre adoquín de ladrillo de arcilla.
> Supuestos del terreno (dimensiones estándar, sin medir): ladrillos de ~20–25 × 10–12 cm, juntas de 5–15 mm, escalones entre ladrillos de hasta ~10 mm.
> Convención: **[dato]** = viene de una fuente abierta y citada al final. **[estimado]** = cálculo o juicio nuestro, sin verificar. No hay cifras inventadas: lo que no tiene fuente está marcado como estimado.

---

## 0. Qué hace difícil el adoquín para un robot de este tamaño

Antes de buscar soluciones conviene describir bien el reto, porque cambia según la escala:

- **Escala relativa.** Si la pierna mide ~18–20 cm **[estimado]**, un escalón de 10 mm es ~5 % de la longitud de pierna. Para comparar, las gallinas de Guinea de Daley corrieron sin caerse sobre una caída oculta de ~40 % de la longitud de pierna **[dato]**. En altura, el reto *no es grande*. Lo peligroso es otra cosa:
- **Juntas que "muerden" puntas.** Una junta de 5–15 mm atrapa una punta de pie, una esquina dura o un dedo delgado. Si el pie mide unos 8–10 cm de largo **[estimado]**, casi en cada paso queda montado sobre una junta o sobre dos ladrillos a distinta altura.
- **Apoyo en balancín.** Una suela plana y rígida sobre dos ladrillos desnivelados se apoya en una arista y queda girando sobre ella. La CoP salta de un borde al otro y el control de tobillo pierde autoridad.
- **Variabilidad, no obstáculo único.** Los humanos en terreno irregular *no cambian mucho* el promedio de sus pasos: lo que crece es la **variabilidad** (ver §4). El robot tiene que tolerar un error distinto en cada paso, no superar un obstáculo grande.
- **Impactos repetidos.** 50–100 m son cientos de pasos **[estimado]** de impactos sobre una superficie dura. Eso castiga los servos y los engranajes plásticos.

Conclusión de trabajo: **el problema es más de pie y de tolerancia a errores pequeños y frecuentes que de altura de paso.**

---

## 1. Diseño de pie

### 1.1 Lo que enseña la naturaleza

**Cabra (pezuña hendida).** Cada uno de sus dos dedos tiene una pared exterior dura y una almohadilla blanda y gomosa en la base. La almohadilla se deforma hacia adentro y se adapta a la roca irregular. Como los dos dedos se mueven por separado, la cabra puede pararse sobre uno solo en un borde estrecho o abrirlos para ganar área **[dato, Core77]**.
→ Para nosotros: **borde rígido que soporta y suelo blando que se adapta**, partido en dos mitades independientes (izquierda/derecha o adelante/atrás).

**Avestruz.** El 3.er dedo lleva la mayor parte de la carga (~77 % en suelo firme, ~84 % en arena suelta). El 4.º dedo (~23 % / ~14 %) sirve sobre todo para **equilibrar** y corregir desbalances. Las almohadillas digitales, de tejido adiposo viscoelástico, absorben el impacto y se deforman para aumentar el área de contacto. En suelo firme toca primero el borde lateral del dedo 3, lo que según los autores limita el impacto transitorio **[dato, Zhang et al. 2017]**. (Muestra pequeña: 2 avestruces.)
→ Para nosotros: **un "dedo" principal de carga más uno estabilizador lateral**, ambos con almohadilla blanda, en vez de una placa grande y rígida.

**Caballo (casco).** La cápsula es viscoelástica: se deforma con presión alta y luego rebota, lo que disipa energía. Los talones, la ranilla y el cojinete digital reciben y reparten el choque. La ranilla además "sirve de agarre para evitar resbalar" **[dato, The Horse]**.
→ Para nosotros: **pared perimetral dura y núcleo central blando** que absorbe el impacto y da agarre.

**Aves corredoras (general).** Ver §4. El pie se apoya sobre dedos largos y la pierna tiene una articulación extra (tarso-metatarso), lo que da cumplimiento distal.

### 1.2 Lo que enseñan las prótesis

**Pies ESAR (Energy Storing and Return).** Son una placa, normalmente de fibra de carbono, que almacena energía elástica al cargarse y la libera de forma progresiva en el despegue. Se desarrollaron en los años 80. Una variante con **placas divididas** (split plates) puede imitar inversión y eversión, y en la simulación del artículo tuvo una ventaja clara en terreno irregular porque sus placas se deforman de forma desigual sobre la superficie **[dato, MDPI Appl. Sci. 2021]**. El pie **SACH** (años 50) usa un talón compresible barato que absorbe impacto **[dato, misma fuente]**.
→ Para nosotros: una **suela en "ballesta" partida en dos o tres lengüetas** (impresa en PETG/nylon, o hecha con lámina de fibra de vidrio/carbono) que se adapta al desnivel entre ladrillos, más un **talón blando tipo SACH** en TPU.

### 1.3 Pies de robots

**Pie de tres dedos con sensores Hall (Castro Gómez, Vona y Kanoulas).** Tres dedos de flexión en ABS, cada uno con un imán sobre una placa con sensores Hall (9 sensores en total). Mide 64 × 100 × 30 mm y pesa 53 g. Costó ~US$115, frente a una celda de carga de 6 ejes ~50 veces más cara. Tres dedos dan el mínimo de tres puntos que definen un plano, y los espacios entre ellos ayudan a adaptarse a superficies irregulares. Error medio de CoP ~2,5 mm con fuerza ≥16 N **[dato]**. Los autores dejaron las pruebas en terreno irregular como trabajo futuro **[dato]**.
→ Es casi exactamente nuestra escala. **Muy relevante.**

**Zapatos sensores para NAO (Han, Li y Chirikjian).** Placa superior delgada y flexible, placa inferior gruesa y 4 celdas de carga de un eje (0–50 N) entre ellas. Menos de US$30 en componentes por zapato, ~135 g, 170 × 95 × 21 mm. Con calibración por mínimos cuadrados el error medio de CoP queda por debajo de 2 mm. Es de código abierto **[dato]**.
→ Para nosotros: **la opción "4 celdas" es barata y probada en un humanoide pequeño**, aunque 135 g por pie es mucho para un robot de 2 kg (~13 % de la masa en los dos pies **[estimado]**). Habría que aligerarla.

**Pie reconfigurable con sensores multimodales para Cassie (Georgia Tech).** Dos "tarsos" con bisagra a los lados de un pie central, movidos por un solo servo. Al desplegarse aumentan el área de contacto en un 292 %. Sensores: táctiles barométricos (BMP390), acelerómetro, micrófono, capacitivo y temperatura. Clasificaron 10 terrenos con ~99,8 % de acierto en un banco Instron (no en el robot). El sensor táctil solo ya daba 99,8 %, y el acelerómetro solo 96,2 % **[dato]**.
→ Para nosotros: confirma que **un acelerómetro y unos pocos sensores táctiles ya dan mucha información de contacto**. Desplegar superficie solo cuando el terreno lo pide es una idea elegante, pero agrega un servo por pie.

**Pie en arco para caminar con rodilla extendida (Zhu et al. 2025).** Un pie cuadrilátero con balancines movidos por cuerda forma un arco y ajusta su inclinación. Se combina con una pierna virtual con resorte-amortiguador y un modelo ILIPM. La marcha con rodilla extendida y control complaciente gastó menos energía y tuvo menor error de velocidad del CoM **[dato]**.

**Disney (personaje bípedo, 2025).** No hay actuador de roll en el tobillo: ese roll es **pasivo gracias a suelas redondeadas** moldeadas en espuma de uretano para amortiguar impactos en suelo duro **[dato]**.
→ Para nosotros: **suela con curvatura lateral y espuma o TPU** permite quitar un servo (roll de tobillo) y deja que el pie "ruede" sobre el desnivel entre ladrillos.

### 1.4 Suelas en celosía (lattice) impresas

Un estudio de suelas de zapato en celosía (elastómero de poliuretano por DLS, **no** TPU FDM) comparó celdas circulares, elípticas y hexagonales con la misma cantidad de material, en simulación FEM. Los autores sostienen que variar el patrón permite **ajustar rigidez y amortiguación** con poco material. Las celdas hexagonales absorbieron más energía bajo carga fuera del plano **[dato, Zolfagharian et al. 2021]**. Son resultados de simulación; los mismos autores piden validación experimental.
→ Para nosotros: una suela de TPU 95A con **gyroid o panal y densidad variable** (más blanda en el centro, más firme en el borde, como el casco) es fácil de iterar en impresora FDM. La rigidez real hay que medirla en banco (§6).

### 1.5 Sensado de contacto barato (resumen)

| Opción | Lo que mide | Antecedente abierto | Comentario |
|---|---|---|---|
| Microinterruptor o pulsador en cada esquina | Contacto sí/no por esquina | (no se abrió fuente específica) | El más barato y robusto **[estimado]**. Suficiente para saber "qué esquinas tocan". |
| FSR bajo almohadilla | Fuerza aproximada | Castro Gómez et al. citan precisión comparable a las FSR del DarwIn-OP **[dato]** | Baratas, no lineales y con deriva **[estimado]**. |
| 4 celdas de carga de un eje + HX711 | Fuerza y CoP | Zapatos NAO: <US$30/zapato, CoP <2 mm **[dato]** | Mejor dato que las FSR. Pesan más. |
| Hall + imán en dedo flexible | Deflexión → fuerza y CoP | Pie de tres dedos, ~US$115 **[dato]** | Sin contacto eléctrico que se desgaste. El dedo es a la vez resorte y sensor. |
| Barómetro (BMP390) en silicona | Presión táctil | Pie Cassie GT **[dato]** | Interesante, pero exige moldear silicona. |
| Acelerómetro en el pie | Impacto y tipo de suelo | 96 % de clasificación por sí solo en el pie GT **[dato]** | Casi gratis si ya hay IMU. |

---

## 2. Marcha y control para terreno irregular en robots pequeños

### 2.1 Aprendizaje por refuerzo (RL) con terreno aleatorio

- **legged_gym (ETH, Rudin et al.).** Miles de robots en paralelo en una GPU de estación de trabajo: menos de 4 min para terreno plano y ~20 min para terreno irregular. Usa un currículo "tipo videojuego": el robot que cruza bien su parcela sube de nivel y el que no avanza baja **[dato]**. Entre los robots simulados está el bípedo Cassie **[dato]**.
- **MuJoCo Playground.** Incluye entornos *Joystick* para Berkeley Humanoid, Unitree G1, Booster T1, H1 y **OP3** (un humanoide pequeño). Berkeley Humanoid se entrenó en plano en menos de 15 min, y G1/T1 en menos de 30 min, pero con **2× RTX 4090**. El entorno *RoughTerrain* solo aparece para cuadrúpedos (Go1, Barkour). En Go1 se entrenó primero en plano y luego se afinó en terreno irregular **[dato]**. El Berkeley Humanoid real siguió velocidades sobre suelos rígidos, blandos y resbalosos **[dato]**.
  → No hay un entorno "humanoide en terreno irregular" listo para usar. Habría que adaptar el *RoughTerrain* de cuadrúpedo a nuestro bípedo. Se ve factible **[estimado]**.
- **Cassie: escaleras a ciegas (Siekmann et al. 2021).** La política solo usa propiocepción (orientación de la pelvis, velocidades y articulaciones), es una LSTM y se entrenó con escaleras aleatorias: contrahuella de 10–21 cm, **±1 cm de ruido por escalón** e inclinación del suelo de ±0,03 rad. No tuvo currículo ni recompensas especiales para escaleras. En el robot real subió el 80 % y bajó el 100 % de los intentos, y además manejó troncos, bordillos, pasto mojado y una loma que **no estaban en el entrenamiento** **[dato]**. Dos lecciones clave: **la memoria (LSTM) fue necesaria** (una red feedforward no rindió) y **bastó agregar terreno aleatorio** a un pipeline plano **[dato]**.
  → Para el adoquín: un terreno simulado de "baldosas aleatorias" con alturas de 0–10 mm, juntas de 5–15 mm y algo de inclinación parece una extensión directa de esta receta **[estimado]**.
- **Disney (bípedo de 66 cm, 15,4 kg).** Se entrenó en Isaac Gym con aleatorización de actuadores, ruido de estado, masas, fricción, empujones en torso, cabeza, caderas y pies, y **terreno aleatorio** **[dato]**.
- **ToddlerBot (Stanford).** 0,56 m, 3,4 kg, BOM < US$6.000 (~90 % se va en computador y motores), Dynamixel XC330, PPO imitando una marcha ZMP de referencia y transferencia **sim-to-real directa (zero-shot)** **[dato]**. La identificación del motor con señal chirp fue clave. **Se cayó a los 19 min por calentamiento de motores** **[dato]**. Esto importa para 50–100 m continuos.

**Ciego vs. perceptivo.** Con escalones ≤10 mm, la evidencia de Cassie sugiere que **una política ciega con memoria basta** **[estimado a partir de dato]**. Una cámara de profundidad agrega costo, peso y una brecha sim-to-real mucho mayor.

### 2.2 Control clásico: LIPM, capture point y cumplimiento

- **Capture Steps (Missura, Bennewitz y Behnke, Bonn).** Un CPG estable en lazo abierto genera la marcha base. Un LIPM ajustado al movimiento observado del CoM predice **dónde y cuándo** dar el siguiente paso para recuperar el equilibrio. Solo necesita IMU en el torso y encoders, **sin sensores de fuerza**, y un modelo cinemático aproximado. Se probó en NimbRo-OP2 (134,5 cm, Dynamixel MX-106R, exoesqueleto impreso). Los servos de posición se usan con **ganancia baja (modo complaciente)**: el seguimiento es impreciso, pero el choque al tocar el suelo se absorbe solo **[dato]**.
  → Es la receta clásica más cercana a nuestro hardware: servos de posición, IMU y nada más.
- **Pie en arco + ILIPM + DCM (Zhu et al.).** La corrección combinada de DCM (lineal + estrategia de tobillo) dio el mejor resultado **[dato]**.

### 2.3 CPG
El CPG sirve como "metrónomo" robusto al que se le suman reflejos (Capture Steps usa justo eso). Sin realimentación, un CPG puro no corrige el apoyo cuando el pie cae en una junta **[estimado]**.

### 2.4 Caminantes pasivos: qué enseñan

- **Juguete de Coleman y Ruina (1997).** Un caminante de Tinkertoy con pies redondeados y contrapesos laterales baja una rampa de ~4,5° balanceándose de lado a lado, a ~1,3 cm por paso. **No se puede quedar quieto pero es estable caminando**. Los autores apuntan a la **disipación en los contactos** como ingrediente necesario y reconocen que sus modelos no lo predecían **[dato]**.
- **Robot de Collins y Ruina.** Las suelas curvas y anchas producen un balanceo lateral que ayuda al equilibrio, pero el diseño es **muy sensible a la rigidez y la geometría del pie** (los autores lo llaman su mayor defecto) y solo arrancaba bien en ~30 % de los lanzamientos. Ellos mismos recomiendan **pies más complacientes y control lateral activo**. Los choques del talón son la principal pérdida de energía, y empujar con el pie justo después de ese choque la reduce **[dato]**.
- **Retracción de la pierna en vuelo.** Wisse, Atkeson y Kloimwieder (2005) publicaron "Swing leg retraction helps biped walking stability" **[dato: solo título y metadatos; no se pudo abrir el texto]**. La idea, ya presente en las aves (§4), es traer el pie hacia atrás justo antes del contacto. Así, si el suelo está más alto o más bajo de lo esperado, el ángulo de ataque se corrige solo.

### 2.5 Elementos elásticos en serie (SEA)
El SEA del MIT Leg Lab (Robinson, Pratt et al.) pone un resorte entre motor y carga. Da **tolerancia a impactos y caídas** y permite **medir fuerza con la deflexión del resorte** **[dato]**. ATRIAS lleva grandes resortes en serie dimensionados para almacenar la energía de la marcha **[dato]**.
→ Para un robot de 2 kg con servos de hobby: un **resorte o elastómero entre servo y eslabón** (en tobillo o rodilla), o en la suela misma, protege los engranajes de los cientos de impactos **[estimado]**.

---

## 3. Morfología de pierna

- **Rodilla hacia atrás (tipo ave o "digitígrado" visual).** El bípedo de Disney tiene rodillas que doblan hacia atrás por diseño **[dato]**. ATRIAS y Cassie usan patas de inspiración aviar. La ventaja práctica no es la dirección de la rodilla en sí, sino **dónde queda la masa** (abajo).
- **Masa concentrada en la cadera.** En ATRIAS, cada pierna es un paralelogramo de 4 barras movido por dos motores en la cadera. Las piernas son **<5 % de la masa total**, el torso ~40 % y el pie es puntual. Piernas livianas minimizan las pérdidas por impacto **[dato]**. El *Hybrid Leg* de Disney Research usa cadenas de 5 barras para llevar el actuador de rodilla a la cadera: la inercia de las partes móviles queda en ~71 % de la de una pierna OP-3, pero la pierna pesa 0,9 kg (0,2 kg más) **[dato]**. Montaron las piernas con una guiñada de 20 ° (pies 10° hacia afuera) para ampliar el espacio de trabajo del pie sin ensanchar el cuerpo **[dato]**.
  → Para nosotros: poner los servos de rodilla y tobillo arriba (varilla o correa) **reduce la inercia de la pierna**. Eso permite pasos cortos y rápidos y que la pierna se recoja a tiempo. A cambio aparecen holguras en las transmisiones, y la holgura en una transmisión impresa es enemiga del control **[estimado]**.
- **Rodilla doblada vs. recta.** Casi todos los humanoides caminan agachados porque eso les da más autoridad de control y evita la singularidad de la rodilla. La rodilla recta es más eficiente, pero hace los impactos inevitables y deja menos margen de control (IHMC/Atlas) **[dato]**. Para nuestro caso, donde la estabilidad pesa más que la eficiencia, **rodilla doblada** **[estimado]**. Los humanos en piedra suelta también flexionan más cadera y rodilla (§4) **[dato]**.
- **Ancho de apoyo.** En caminantes pasivos, el ancho del pie y del balanceo lateral define el equilibrio lateral **[dato, Collins]**. Un apoyo más ancho da más margen estático, pero obliga a balancear más el cuerpo en cada paso **[estimado]**. Conviene exponerlo como parámetro y probarlo en simulación.

---

## 4. Inspiración no robótica

### 4.1 Humanos en terreno irregular
- **Voloshina et al. (2013), terreno con ~2,5 cm de variación a 1,0 m/s.** El paso se acorta un 4 %, la variabilidad del largo de paso sube un 22 % y la del ancho un 36 % (el ancho medio no cambia). El trabajo positivo de rodilla sube un 28 % y el de cadera un 62 %. El costo metabólico sube un 28 % **[dato]**.
- **Gates et al. (2012), superficie de rocas sueltas.** El promedio de largo, tiempo y ancho de paso no cambió, pero **su variabilidad se duplicó**. La gente **apoya con el pie más plano**, **flexiona más cadera y rodilla (baja el CoM)** y levanta el pie **~3,8 veces más** sobre el suelo en vuelo **[dato]**.
→ Receta humana para el adoquín: **pie plano al contacto, CoM más bajo, más altura de paso, pasos un poco más cortos y aceptar la variabilidad**.

### 4.2 Bebés que empiezan a caminar
Gill, Adolph y Vereijken (2009): en pendientes empinadas los bebés usan una **estrategia de frenado**: dan más pasos y más cortos (~6,9 pasos frente a ~2,5 en pendientes suaves al llegar al borde) y caminan más lento. La práctica mejora la consistencia de sus respuestas **[dato]**.
→ Para nosotros: un modo de "**pasos cortos y frecuentes**" que el operador activa en tramos malos, y un currículo de práctica en simulación.

### 4.3 Aves corredoras (Daley y colaboradores)
- **Caída oculta de 8,5 cm (~40 % de la pierna) en gallinas de Guinea (Daley y Biewener 2006).** El **ángulo de la pierna al contacto** explicó ~80 % de la variación de la carga. Contacto agachado → la pierna genera energía. Contacto extendido → la absorbe. La estabilidad viene **sobre todo de la mecánica intrínseca de la pierna**. Proponen un gradiente: cadera en lazo abierto y articulaciones distales más dependientes de la realimentación y de las propiedades de músculo-tendón **[dato]**.
- **Obstáculos en cinco especies, de codorniz a avestruz (Birn-Jeffery et al. 2014).** Todas usan la misma estrategia de 3 pasos: saltito anticipatorio, apoyo agachado sobre el obstáculo (crouch de ~39 % de la altura del obstáculo) y descenso con intercambio de energía. La fuerza pico se mantuvo dentro de 0,35 pesos corporales de la carrera plana hasta obstáculos de 0,5 veces la pierna. Las aves **priorizan la seguridad de la pierna y la economía sobre mantener el cuerpo perfectamente estable** **[dato]**. Citan trabajo de Blum et al. sobre **retracción de la pierna en vuelo afinada para mantener la carga constante** **[dato, citado dentro de la fuente]**.
→ Lecciones: (1) **cumplimiento distal** (tobillo y pie) que absorba el error sin intervención del controlador; (2) **retracción de la pierna** antes de tocar el suelo; (3) en la recompensa de RL, **penalizar picos de fuerza o torque** (proteger la pierna) en vez de exigir un torso inmóvil.

### 4.4 Zancos
Hay estudios de NIOSH/CDC sobre la marcha con zancos de construcción y la colocación de los pies **[no se pudo abrir el texto: se agotó el presupuesto de consultas; no se usan datos]**. La analogía es útil de todos modos: un zanco es un pie pequeño, rígido y lejos del cuerpo. Exactamente lo que **no** queremos **[estimado]**.

### 4.5 Juguetes caminantes
Ver Coleman y Ruina (§2.4): **pies redondeados y contrapesos laterales** dan estabilidad dinámica sin control **[dato]**. La lección para nosotros es la curvatura lateral de la suela (que coincide con la solución de Disney) y no confiar en que la estabilidad pasiva sobreviva sin ajuste fino.

---

## 5. Opciones para nuestro robot

> Costos en COP o USD marcados **[estimado]**: no se cotizaron. Todas se pueden combinar.

### Opción A · "Pezuña": suela partida con borde rígido y núcleo de TPU
- **Cómo funciona:** el pie se divide en 2 (izq./der.) o 4 almohadillas. Cada una tiene un borde rígido (PETG/PLA) y un núcleo de TPU 95A en gyroid de densidad variable que se comprime 2–4 mm **[estimado]**. Al quedar sobre dos ladrillos desnivelados, cada mitad se adapta por separado (cabra, ranilla del caballo, placas divididas ESAR).
- **Costo/complejidad:** muy bajo. Solo filamento TPU y 1–2 tardes de diseño **[estimado]**.
- **Pros:** sin electrónica, absorbe impactos (protege servos), mejor agarre y menos balancín.
- **Contras:** el TPU agrega masa en la punta de la pierna; la compresión hace la postura menos precisa; el TPU se desgasta con el roce del ladrillo **[estimado]**.
- **Prueba barata:** (1) banco: presionar la suela con pesas conocidas sobre dos ladrillos desnivelados 10 mm y medir la deflexión con calibrador para obtener una curva fuerza-deflexión; (2) pista de 3 m: comparar con una suela plana rígida, contando caídas y tropiezos cada 3 m (10 pasadas por suela).

### Opción B · Pie de 3–4 puntos con contacto sensado
- **Cómo funciona:** 3 o 4 "dedos" cortos y anchos (≥20 mm, más que la junta máxima de 15 mm **[estimado]**) en las esquinas. Cada uno lleva un microinterruptor, o un imán con sensor Hall (pie de tres dedos), o una celda de carga (zapatos NAO). El controlador sabe qué esquinas tocan, estima la CoP y no transfiere peso hasta tener ≥3 apoyos.
- **Costo/complejidad:** interruptores, muy bajo; celdas de carga y HX711, bajo-medio; Hall, medio **[estimado]**. Más cables por la pierna.
- **Pros:** da información para el control (cuándo tocó, cómo quedó el pie). Sirve igual para RL (observación de contacto) y para control clásico.
- **Contras:** peso y cables en el pie; los interruptores rebotan y se ensucian de polvo de ladrillo; un "dedo" angosto puede meterse en la junta **[estimado]**.
- **Prueba barata:** banco: pie sobre una báscula de cocina, verificar umbrales y repetibilidad de la CoP con pesas en distintas posiciones; pista: registrar el contacto en cada paso y ver cuántos pasos quedan con <3 apoyos.

### Opción C · Suela de balancín lateral + tobillo sin roll activo
- **Cómo funciona:** suela curvada de lado a lado (como Disney y los caminantes de Ruina), de modo que el roll del tobillo sea pasivo. Quita un servo por pierna, que pasa a reforzar otra articulación o se elimina.
- **Costo/complejidad:** ahorra servos **[estimado]**. Es mecánicamente simple.
- **Pros:** menos masa y menos piezas; se adapta solo al desnivel lateral entre ladrillos.
- **Contras:** menos autoridad lateral (el control lateral queda en la cadera o en la colocación del pie); según Collins y Ruina, la estabilidad es muy sensible al radio de la curvatura **[dato]**. Exige buena simulación del contacto.
- **Prueba barata:** imprimir 3 radios de curvatura y probar cada uno en simulación (MuJoCo) y en la pista de 3 m con la misma política. Banco: "prueba de muñeco": el robot de pie y apagado se suelta inclinado y se mide si se recupera solo.

### Opción D · Política RL ciega con memoria, entrenada en "adoquín sintético"
- **Cómo funciona:** se replica la receta de Cassie: propiocepción + IMU + (opcional) contactos de la Opción B, red LSTM y PPO. El terreno se genera con ladrillos de dimensiones aleatorias, juntas de 5–15 mm de ancho y profundidad aleatoria, desniveles de 0–10 mm (con margen hasta ~15 mm), inclinación ±2° y fricción aleatoria. Se usa un currículo tipo legged_gym. La recompensa penaliza picos de torque/fuerza (como las aves) y premia altura de paso (como los humanos en roca). Se aleatorizan los parámetros de servo con un modelo identificado por chirp (ToddlerBot).
- **Costo/complejidad:** software gratis. Requiere GPU (la Legion o Colab) y trabajo de modelado **[estimado]**.
- **Pros:** es lo que mejor ha generalizado a terreno no visto en bípedos (Cassie) **[dato]**; con escalones de 10 mm el margen debería ser cómodo **[estimado]**.
- **Contras:** la brecha sim-to-real con servos de hobby (holgura, calentamiento) es el riesgo grande; ToddlerBot se cayó por temperatura de motores a los 19 min **[dato]**. MuJoCo Playground no trae un terreno irregular humanoide listo **[dato]**.
- **Prueba barata:** (1) en simulación, curva de éxito vs. altura máxima del escalón (0–20 mm); (2) en el robot sobre la pista de 3 m, 10 pasadas, contando caídas y midiendo la temperatura de los servos al final; (3) prueba de resistencia: caminar en el sitio 15 min.

### Opción E · Control clásico "Capture Steps" con servos en modo complaciente
- **Cómo funciona:** un CPG genera la marcha base y un LIPM con capture point corrige dónde y cuándo pisar, usando solo IMU y encoders (Bonn). Los servos van con ganancia baja para absorber impactos. Se suma retracción de la pierna en vuelo y una postura agachada con pie plano al contacto (humanos en roca).
- **Costo/complejidad:** sin hardware extra. Requiere ajuste manual de parámetros **[estimado]**.
- **Pros:** interpretable, depurable y no necesita GPU. Sirve como **plan B** o como generador de referencia para imitación en RL (ToddlerBot imita una marcha ZMP **[dato]**).
- **Contras:** cada perturbación nueva exige ajustar a mano; los modelos LIPM suponen un pie bien apoyado, que es justo lo que el adoquín no garantiza **[estimado]**.
- **Prueba barata:** banco de empujones: golpecitos con un péndulo de cuerda y una masa conocida mientras camina en el sitio; pista de 3 m comparando "ganancia alta" vs. "ganancia baja".

### Opción F · Pierna liviana: servos arriba y transmisión a rodilla y tobillo
- **Cómo funciona:** como ATRIAS y el Hybrid Leg de Disney, los servos de rodilla y tobillo suben a la cadera o al muslo y mueven la articulación con biela o paralelogramo. La pierna inferior queda casi sin masa.
- **Costo/complejidad:** medio. Más piezas impresas, rodamientos y varillas **[estimado]**.
- **Pros:** menos inercia → pasos más rápidos, mejor retracción y menos energía de impacto **[dato, ATRIAS]**; el pie puede llevar más TPU sin penalizar tanto.
- **Contras:** holguras en las bielas; menor rango articular; el Hybrid Leg terminó pesando más que la pierna serial que reemplazaba **[dato]**.
- **Prueba barata:** banco de péndulo: medir el período de oscilación de la pierna suelta para comparar inercias de dos versiones; medir la holgura en el pie con un comparador o un calibrador.

### Opción G · Elastómero en serie en el tobillo (mini-SEA) como protector de servos
- **Cómo funciona:** un buje de TPU o un resorte entre el cuerno del servo y el eslabón del tobillo (o la rodilla). Absorbe el choque y, con un encoder magnético barato en el lado de salida, permite estimar el torque por deflexión.
- **Costo/complejidad:** bajo con TPU; medio si se agrega encoder **[estimado]**.
- **Pros:** protege los engranajes en cientos de impactos; da cumplimiento distal "como el ave" sin depender del controlador.
- **Contras:** reduce el ancho de banda y complica la simulación; hay que modelar el resorte en sim para no romper la transferencia.
- **Prueba barata:** banco: dejar caer el pie desde 2–3 cm con carga y medir la corriente pico del servo con y sin elastómero; ciclar 1.000 impactos y revisar desgaste.

### Opción H · Modo de marcha "bebé/adoquín" seleccionable por el operador
- **Cómo funciona:** un botón del teleoperador cambia a pasos cortos, mayor frecuencia, CoM más bajo y más altura de paso (Gill; Gates). Con RL basta entrenar con la altura de paso o el largo de paso como comando.
- **Costo/complejidad:** muy bajo si la política o el controlador ya lo admiten como parámetro **[estimado]**.
- **Pros:** aprovecha el juicio del operador, que ve el terreno; de la "percepción" se encarga el humano.
- **Contras:** se pierde velocidad en esos tramos.
- **Prueba barata:** misma pista de 3 m con modo normal vs. modo adoquín, midiendo tiempo y caídas.

### Recomendación preliminar (para discutir)
Por costo-beneficio, empezar por **A + C** (pie pasivo y barato), con **B en versión mínima** (4 microinterruptores) solo como sensor de diagnóstico; **D** como camino principal de control, con **E** como respaldo y referencia; **G** si los servos sufren en la pista; **F** solo si la inercia de la pierna resulta ser el cuello de botella. Es una propuesta **[estimado]**: la pista de 3 m tiene que decidir.

---

## 6. Banco y pista de prueba propuestos

- **Pista de 3 m:** ~30 ladrillos por metro lineal en un ancho de 1–2 ladrillos **[estimado]**, sobre arena para poder ajustar desniveles con cuñas: tramo 1 plano y juntas de 5 mm; tramo 2 juntas de 15 mm; tramo 3 desniveles aleatorios de hasta 10 mm. Métricas: caídas por pasada, tiempo, tropiezos (vídeo a cámara lenta con el celular) y temperatura de servos (termómetro IR) al final.
- **Banco de pie:** báscula de cocina + juego de pesas + dos ladrillos desnivelados + calibrador. Curva fuerza-deflexión de cada suela y verificación de sensores.
- **Banco de impacto:** caída controlada del tobillo con carga, midiendo corriente del servo (INA219 o similar).

---

## Fuentes (solo páginas abiertas)

1. Birn-Jeffery, Hubicki, Blum, Renjewski, Hurst, Daley (2014). *Don't break a leg: running birds from quail to ostrich prioritise leg safety and economy on uneven terrain*. J. Exp. Biol. — https://pmc.ncbi.nlm.nih.gov/articles/PMC4213177
2. Daley y Biewener (2006). *Running over rough terrain reveals limb control for intrinsic stability*. PNAS — https://pmc.ncbi.nlm.nih.gov/articles/PMC1622881
3. *Biomechanics and energetics of walking on uneven terrain* (2013). J. Exp. Biol. — https://pubmed.ncbi.nlm.nih.gov/23913951/
4. Gates, Wilken, Scott, Sinitski, Dingwell (2012). *Kinematic strategies for walking across a destabilizing rock surface*. Gait & Posture — https://pure.psu.edu/en/publications/kinematic-strategies-for-walking-across-a-destabilizing-rock-surf/
5. Gill, Adolph, Vereijken (2009). *Change in Action: How Infants Learn to Walk Down Slopes*. Dev. Science — https://pmc.ncbi.nlm.nih.gov/articles/PMC2769020
6. MuJoCo Playground (2025) — https://arxiv.org/html/2502.08844v1
7. Rudin et al. *Learning to Walk in Minutes* (legged_gym) — https://leggedrobotics.github.io/legged_gym
8. Siekmann et al. (2021). *Blind Bipedal Stair Traversal via Sim-to-Real RL* — https://ar5iv.arxiv.org/html/2105.08328
9. *Design and Control of a Bipedal Robotic Character* (Disney, 2025) — https://arxiv.org/html/2501.05204v1
10. Shi et al. *ToddlerBot* — https://arxiv.org/html/2502.00893v4
11. Missura, Bennewitz, Behnke. *Capture Steps: Robust Walking for Humanoid Robots* — https://www.ais.uni-bonn.de/papers/IJHR_2020_Missura.pdf
12. Collins y Ruina. *A Bipedal Walking Robot with Efficient and Human-Like Gait* — https://www.andrew.cmu.edu/user/shc17/Collins_2005_ICRA.pdf
13. Coleman y Ruina (1997). *An Uncontrolled Toy That Can Walk But Cannot Stand Still* — https://ar5iv.arxiv.org/html/physics/9711006
14. Wisse, Atkeson, Kloimwieder (2005). *Swing leg retraction helps biped walking stability* (solo metadatos) — https://repository.tudelft.nl/record/uuid:82ea4d42-e362-4058-b3ef-1e1e37fd754a
15. Robinson, Pratt, Paluska, Pratt. *Series Elastic Actuator Development for a Biomimetic Walking Robot* — https://www.ftp.ai.mit.edu/pub/users/dwrobin/pdf/robinson_aim99.pdf
16. ATRIAS (Grizzle, Hurst et al., manuscrito 2012) — https://grizzle.robotics.umich.edu/files/ATRIAS_Journal_AR_submit_Dec2012.pdf
17. Gim, Kim, Yamane. *Design and Fabrication of a Bipedal Robot using Serial-Parallel Hybrid Leg Mechanism* — https://la.disneyresearch.com/wp-content/uploads/Design-and-Fabrication-of-a-Bipedal-Robot-using-Serial-Parallel-Hybrid-Leg-Mechanism-Paper.pdf
18. IEEE Spectrum. *IHMC Teaches Atlas to Walk Like a Human* — https://spectrum.ieee.org/ihmc-teaches-atlas-to-walk-like-a-human
19. Zhu et al. (2025). *Exploiting Arch-like Foot Structure for Knee-Extended Walking in Bipedal Robots*. Biomimetics — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11852419/
20. *Integrating Reconfigurable Foot Design, Multi-modal Contact Sensing, and Terrain Classification for Bipedal Locomotion* (Georgia Tech) — https://arxiv.org/pdf/2304.09370
21. Castro Gómez, Vona, Kanoulas. *A Three-Toe Biped Foot with Hall-Effect Sensing* — https://dkanou.github.io/publ/P6__Castro_Vona_Kanoulas__2015__A_Three-Toe_Biped_Foot_with_Hall-Effect_Sensing.pdf
22. Han, Li, Chirikjian. *Look at my new blue force-sensing shoes!* — https://arxiv.org/pdf/2104.06618
23. *Foot/Ankle Prostheses Design Approach Based on Scientometric and Patentometric Analyses*. Appl. Sci. 2021 — https://www.mdpi.com/2076-3417/11/12/5591/htm
24. Zolfagharian et al. (2021). *Custom Shoe Sole Design and Modeling Toward 3D Printing* — https://pmc.ncbi.nlm.nih.gov/articles/PMC8600303/
25. Zhang et al. (2017). *Plantar pressure distribution of ostrich during locomotion on loose sand and solid ground*. PeerJ — https://pmc.ncbi.nlm.nih.gov/articles/PMC5530993
26. Core77. *Biomimetic designers take note: goat hooves…* — https://core77.com/posts/18851/biomimetic-designers-take-note-goat-hooves-confer-ninja-like-climbing-abilities-18851
27. The Horse. *How the Horse's Hoof Functions* — https://thehorse.com/194132/how-the-horses-hoof-functions/

*Pendiente:* no se pudieron abrir (se agotó el presupuesto de consultas web) los estudios de zancos de NIOSH, el texto completo de Wisse et al. sobre retracción de la pierna ni el artículo de Blum et al. sobre retracción en gallinas de Guinea. Valdría la pena leerlos en una segunda pasada.
