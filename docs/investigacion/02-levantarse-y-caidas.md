# 02 — Caídas y levantarse solo: investigación amplia y opciones

> Contexto: bípedo teleoperado de ~40 cm y ~2 kg, impreso en 3D, presupuesto ~850 USD con envío e impuestos, carrera de 50 a 100 m sobre adoquín de ladrillo. **Requisito duro:** levantarse solo desde cualquier posición (boca abajo, boca arriba, de lado y posturas raras).
>
> Convenciones: **[fuente]** = dato tomado de una página que abrí (ver *Fuentes*). **[estimado]** = cálculo o juicio mío, no medido. No hay números inventados sin esa marca.

---

## 0. Resumen en 10 líneas

1. Los robots pequeños de RoboCup resuelven el problema con **pocas rutinas fijas (keyframes)**: una boca abajo, una boca arriba y otras para "de lado", que primero ruedan a una de las dos [fuente: igus, NimbRo-OP]. Esto funciona y es barato.
2. El truco más poderoso no es de control, es de **forma**: si diseñamos torso y brazos para que el robot **solo pueda quedar en 2 estados estables** (boca arriba o boca abajo), el problema "cualquier posición" se reduce a dos rutinas.
3. La naturaleza (tortugas, cucarachas) y los robots pequeños (hexápodo con caparazón de King y Revzen) muestran que **la geometría del caparazón por sí sola puede producir el momento que lo voltea** [fuente].
4. Cuando la geometría no alcanza, la naturaleza combina **un apéndice que empuja** con **otro que agita para inyectar energía**, e **intenta varias veces**. Fallar el primer intento es parte de la estrategia [fuente: cucaracha].
5. Las políticas aprendidas (HumanUP, HoST, FIRM) ya logran levantarse sobre ladrillo, piedra y pasto en robots grandes. La lección clave es que la política debe ser **lenta, suave y con torque acotado** para pasar a la realidad [fuente].
6. Antes de levantarse hay que **sobrevivir la caída**: detectar inclinación > ~30°, aflojar servos, meter brazos, usar acolchado y "fusibles" mecánicos [fuente: NimbRo-OP, Bonn, HRP-2P].
7. ToddlerBot (3,4 kg, piezas impresas) aguantó **~7 caídas antes de romperse** [fuente]. Las caídas sobre adoquín son la principal amenaza mecánica del proyecto.
8. Torque: con servos tipo ST3215 a 12 V (stall 30 kg·cm ≈ 2,94 N·m, nominal 10 kg·cm ≈ 0,98 N·m [fuente]), levantarse desde cuclillas en doble apoyo cabe, pero **justo** [estimado]. Ver §6.
9. Propongo **8 conceptos** (§7). Mi recomendación es combinar **B (torso de 2 estados) + A (rutinas keyframe) + F (manejo de caída)** como base, con **D (política aprendida)** como mejora posterior.
10. Hay ideas descartadas o de baja factibilidad (rueda de reacción, airbag, cuerpo tipo Gömböc puro) y explico por qué.

---

## 1. Levantarse en humanoides

### 1.1 RoboCup y plataformas con servos (el "estado del arte barato")

- **igus Humanoid Open Platform (Bonn, 6,6 kg, impreso por SLS, 20 Dynamixel MX):**
  - Tiene rutinas de levantarse **boca abajo (3 s)** y **boca arriba (4 s)**, más **cuatro rutinas para cuando queda de lado** [fuente].
  - Ambas incluyen fases en que **solo las puntas de los brazos tocan el suelo** y las piernas van en el aire [fuente].
  - Tras la caída, la estimación de estado decide si se levanta de frente, de espaldas o de lado [fuente].
  - Un módulo de protección **corta el torque de todos los servos** cuando la inclinación supera un límite considerado irrecuperable [fuente].
  - Usan compensación de gravedad *feed-forward* para poder poner los servos más "blandos", con menos calentamiento y desgaste (sin cifras) [fuente].
  - Lección para nosotros: en la primera versión **el rango de la cadera era insuficiente** y tocó cambiar el CAD y reimprimir [fuente]. Los rangos articulares para levantarse deben diseñarse desde el día 1.
- **NimbRo-OP (95 cm, 6,6 kg):**
  - Reflejo de protección: si el torso se desvía **más de 30°** de la vertical, **afloja todos los servos** (rueda libre) [fuente].
  - Sus autores reportan que los **engranajes rotos eran el daño más frecuente en RoboCup**, y que aflojar en la caída lo reduce mucho [fuente].
  - Después **sube el torque gradualmente** hasta un primer keyframe y ejecuta la rutina de frente o de espalda [fuente].
  - La rutina lleva el centro de masa (CoM) sobre los pies usando rodillas, codos y manos, endereza el torso y estira las piernas [fuente].
  - **La de espaldas exige rangos de pitch especialmente grandes** [fuente].
  - Las rutinas se hicieron con el interpolador lineal de keyframes del software DARwIn-OP [fuente].
- **Bonn, movimientos de caída (Wilken et al.):**
  - En KidSize, la **parte superior del brazo es acolchada y flexible** y absorbe el primer impacto [fuente].
  - El hombro tiene **un solo grado de libertad sagital**, para que los engranajes no reciban carga lateral [fuente].
  - En TeenSize usaron brazos con espuma, puntales de caucho y un **resorte en la cadera que cede por encima de ~64 N, como fusible mecánico** [fuente].
  - Antes del impacto **levantan los brazos y relajan las articulaciones** [fuente].

### 1.2 Políticas aprendidas (2025–2026)

- **HumanUP (Unitree G1, RSS 2025):**
  - Usa **dos etapas**. La etapa I descubre un movimiento con recompensa escasa, malla simplificada y poca regularización. La etapa II lo sigue **8 veces más lento**, con penalización de torque y suavidad, posturas iniciales aleatorias y terrenos aleatorios [fuente].
  - Boca abajo, **primero rueda a boca arriba** y luego se levanta [fuente].
  - En simulación logra 95 % (boca arriba) y 92 % (boca abajo). **Sin la etapa II cae a ~25 %, y sin posturas aleatorias a ~30–65 %** [fuente].
  - Se probó en el robot real sobre concreto, **ladrillo**, baldosa de piedra, pasto embarrado y pendiente de ~10° [fuente].
  - El controlador de fábrica **calentaba mucho los motores de los brazos**. La política aprendida carga más las piernas, que tienen más torque [fuente].
- **HoST (G1):**
  - Aprende desde cero, con un crítico por grupo de recompensas; con un solo crítico el éxito fue 0 % [fuente].
  - Usa un currículo con una **fuerza de ayuda hacia arriba que se va retirando** (200 N, bajando 20 N por paso) [fuente].
  - Un **escalador de acción** acota implícitamente torque y velocidad [fuente].
  - En el robot real logró **20/20** en suelo, plataforma, pared y pendiente, y funcionó afuera en caminos de piedra [fuente].
  - Limitación: **entrenar boca arriba y boca abajo juntos empeoró el desempeño** [fuente].
- **FIRM (Michigan, G1):**
  - Una sola política que previene la caída, mitiga el impacto y se levanta, a partir de **5 videos humanos** convertidos en keyframes dispersos [fuente].
  - Sobre terreno irregular logró **93 % frente a 23 % de HoST** [fuente].
  - Entrenamiento: ~5 h de RL con 4096 entornos, más ~40 h de difusión en una A40 [fuente]. Pesado para nuestro presupuesto.

### 1.3 Robots pequeños "de juguete serio"

- **ToddlerBot (Stanford):**
  - 0,56 m, 3,4 kg, menos de 6000 USD, Dynamixel XC330, piezas impresas [fuente].
  - Aguanta **hasta ~7 caídas antes de romperse**. Repararlo toma ~21 min de impresión y 14 min de ensamblaje [fuente].
  - La transición de **"plancha" a "de pie" es un reto** particular [fuente].
  - Lección: diseñar **piezas fusible baratas y rápidas de reimprimir**.

### 1.4 Caer bien (UKEMI y similares)

- **HRP-2P (Fujiwara et al., AIST):**
  - Máquina de estados: agacharse → extender → tocar suelo → extender → fin [fuente].
  - Al tocar el suelo **apaga los servos** para proteger engranajes y los reactiva ~0,2 s después para no rodar de más [fuente].
  - Con 4 láminas de gel de 5 mm en la espalda, el impacto fue **~3 veces menor**: pico ~11 G frente a un objetivo < 10–15 G [fuente].
  - El impacto más fuerte fue el de la zona lumbar, la última en tocar el suelo [fuente].
- **Airbags (AIST, HRP-2Kai, 65 kg):**
  - Una caída de frente sin protección dio picos de **82–113 g**. Con rodilleras bajó a ~60 g, y con chaleco airbag (muñeco) a **23 g** [fuente].
  - Para nosotros la lección no es el airbag. Es que **el acolchado en los puntos de contacto reduce el impacto varias veces**.

---

## 2. Enderezarse en la naturaleza

| Animal o objeto | Cómo lo hace | Lección para el robot |
|---|---|---|
| **Tortugas** (Domokos y Várkonyi) | La relación alto/ancho del caparazón **R** predice la estrategia. Las **planas (R < ~0,6)** empujan con el cuello. Las **muy abombadas (R > ~0,8)** son casi monoestables y se enderezan con balanceos pequeños de cabeza y patas. Las intermedias combinan ambas [fuente]. | Un **torso más redondeado o alto** reduce el esfuerzo. Un torso plano obliga a tener un "cuello" o brazo fuerte que empuje. |
| **Cucaracha discoide** | Abre las "alas" contra el suelo. Casi nunca logra el salto mortal frontal; suele **rodar de lado sobre un ala** mientras **agita las patas traseras**. Si se aumenta la energía de las patas (pesitos de 0,14 g), sube la probabilidad de éxito [fuente]. | **Un apéndice que empuja + otro que agita.** La barrera de energía para **rodar** es menor que para **cabecear**: conviene rodar de lado y no hacer volteretas. Los reintentos son parte del plan. |
| **Robot cucaracha con alas** (Li et al.) | Alas más altas bajan la barrera de energía. Las alas deben pesar menos que el cuerpo (relación < 0,5). **Abrir asimétricamente** dio ~50 % de éxito donde abrir simétricamente daba ~0 % [fuente]. | Mover **un solo brazo o un lado** para romper la simetría y rodar. |
| **Gato** | Se dobla por la mitad y rota las dos mitades sobre ejes distintos. Recoge las patas delanteras para bajar su inercia y gira ~90° adelante contra ~10° atrás, y repite [fuente]. | Reorientarse en el aire exige columna o masas móviles. Para caídas desde 40 cm **no hay tiempo** (ver §3). |
| **Gömböc** | Cuerpo convexo homogéneo con **un solo equilibrio estable y uno inestable**. Es extremadamente sensible a la forma: tolerancia ~10⁻³, o ~0,1 mm en 10 cm [fuente]. | Un robot con piernas y brazos **no puede ser un gömböc puro**. Sí se puede tomar la idea de **reducir los equilibrios estables**. |
| **Muñeco porfiado (roly-poly)** | Se endereza si el **CoM está por debajo del centro de curvatura** de la base redonda [fuente]. | Aplica al **torso como pieza**: un respaldo con curvatura cuyo centro quede por encima del CoM tiende a rodar a la posición deseada. |

---

## 3. Enderezarse en robots (no humanoides)

- **Caparazón pasivo (King y Revzen, ICRA 2024, hexápodo MediumANT):**
  - Diseñan cada arista de la placa transversal de modo que su mediatriz sea tangente a un círculo centrado en el CoM. Así **cualquier cara que toque el suelo genera un momento enderezador** [fuente].
  - Las secciones delantera y trasera con caras inclinadas **lo desvían hacia un costado** para que gire en *roll* [fuente].
  - Resultado: **28/28 caras** se enderezan solas, y en **15/15 caídas desde 1 m** se enderezó y siguió caminando. Funciona en pendientes de hasta ~16° (teórico) [fuente].
  - El caparazón sólido subía el CoM, así que lo aligeraron por encima del CoM [fuente].
  - Falla en superficies curvas o junto a obstáculos [fuente].
  - **Este es el concepto más transferible a nuestro torso.**
- **Cola (VelociRoACH, Berkeley):**
  - Una cola de **0,8 g y ~10 cm (~1 % de la masa)** con un motorreductor pequeño voltea un robot de 77,5 g en ~0,3 s [fuente].
  - Logró 10/10 en madera, alfombra y baldosa, **8/10 en piedras sueltas** [fuente].
  - En terreno rugoso la cola pierde contacto [fuente]. Nuestro adoquín se parece más a "piedras fijas" (9/10) [fuente].
- **Robots de combate:**
  - Usan cuatro familias [fuente]:
    1. el arma como volteador;
    2. un mecanismo dedicado (alas laterales, tapa que se levanta);
    3. una **carrocería que rueda sola a su posición**;
    4. ayudas pasivas (paneles redondeados, barras antivuelco).
  - La carrocería que rueda sola falla **si no hay momento suficiente o si queda de punta** [fuente].
- **ANYmal (cuadrúpedo):**
  - Usa tres políticas separadas (enderezarse, ponerse de pie, caminar) más un selector [fuente].
  - Supera el **97 %** en más de 100 pruebas y se recupera en **menos de 5 s** [fuente].
  - Una política única para todo resultó más conservadora y resbalaba [fuente].
  - Lección: **separar comportamientos** facilita depurar.
- **Mini Cheetah "gato que cae" (Notre Dame):**
  - Para reorientarse en el aire le tocó poner **~500 g de monedas en cada pie** [fuente].
  - Aun así llegó al límite de torque girando 90° desde ~3 m [fuente].
  - Conclusión para nosotros: **reorientarse en el aire es inviable** con 40 cm de altura de caída (~0,3 s de vuelo [estimado, caída libre de ~0,4 m]).
- **Rueda de reacción (tipo Cubli):** la busqué pero no alcancé a abrir la fuente porque se agotó el presupuesto de consultas. La dejo como idea, sin datos.

---

## 4. Caerse menos

- **CoM bajo y masa concentrada en la pelvis.** La batería va en la cadera, no en el pecho [estimado: mejora la estabilidad y además reduce el torque de cadera al levantarse].
- **Pies anchos y largos, con suela de TPU que se acomode al adoquín.** Las juntas entre ladrillos son la amenaza principal: punta o talón atrapados.
- **Paso corto y frecuencia alta** sobre adoquín. Sacrificamos algo de velocidad a cambio de menos caídas [juicio].
- **Brazos como contrapeso activo** (balanceo lateral). El robot ya necesita brazos para levantarse, así que el costo es casi cero.
- **Elementos compliantes:** tobillos y suelas con algo de cedencia, y **fusibles mecánicos** como el resorte de Bonn que cede a ~64 N [fuente].
- **Prevención en el control:** paso de captura, agacharse brevemente y detección de inestabilidad por giroscopio (todos citados en Wilken et al. como trabajo previo) [fuente].
- Si igual cae: caer bien (§1.4) y levantarse (§7).

---

## 5. Lecciones transversales

1. **Reducir los casos.** Todos los sistemas exitosos convierten "cualquier posición" en 2 posiciones canónicas: los de lado ruedan a boca arriba o boca abajo (igus, HumanUP).
2. **Rodar es más barato que cabecear.** Pasa en la cucaracha, en el caparazón de King y Revzen y en HumanUP, que pasa de boca abajo a boca arriba rodando.
3. **Primero sobrevivir, luego levantarse.** Aflojar los servos en la caída es la medida que más protege los engranajes (NimbRo).
4. **Lento y suave pasa a la realidad; rápido y violento no.** Lo muestran HumanUP (etapa II) y HoST (escalador de acción y L2C2).
5. **Los reintentos son legítimos.** Un intento fallido que deja al robot en un estado conocido no es un fracaso.

---

## 6. Método simple para estimar el torque en la peor postura (cuasi-estático)

**Idea.** En cada instante "congelado" de la rutina, cada articulación debe sostener el peso de todo lo que está "más allá" de ella (hacia el lado que no toca el suelo):

```
τ_j  =  Σ_i  m_i · g · d_i,horizontal
```

- `m_i`: masa del segmento i que cuelga de la articulación j.
- `d_i,horizontal`: distancia **horizontal** entre el eje de j y el CoM del segmento i.
- Si la carga se reparte entre dos extremidades simétricas, se divide entre 2. **Para el diseño conviene suponer que una sola carga todo**, porque en adoquín un pie o una mano casi nunca reparte por igual.
- Margen: **τ_diseño = τ_cuasi-estático × 1,5 a 2** por dinámica, fricción y desalineación. El resultado se compara con el **torque nominal** del servo (no con el stall).

**Procedimiento:**

1. En el CAD, poner el robot en cada keyframe de la rutina.
2. Medir la distancia horizontal del eje al CoM de cada subconjunto.
3. Llenar una tabla (o un script con la URDF) y tomar el **máximo por articulación**.

**Ejemplos.** Todos con masas y longitudes **[estimadas]** para un robot de 2 kg: muslo y canilla de ~9 cm cada uno, masa por encima de las rodillas ~1,5 kg, torso + cabeza + brazos ~1,0 kg.

| Postura crítica | Cálculo | Resultado [estimado] |
|---|---|---|
| **Subir desde cuclillas profundas** (muslo casi horizontal, CoM sobre los pies) | Rodilla: 1,5 kg × 9,81 × ~0,09 m ≈ 1,3 N·m en total. Con dos piernas ≈ 0,66 N·m por rodilla; con una ≈ 1,3 N·m | **La rodilla es el peor caso.** Frente a un nominal de ~0,98 N·m (ST3215 a 12 V [fuente]), dos piernas cumplen al ~67 %, pero una pierna sola lo excede. Mitigación: no bajar tanto (muslo a ~45°, d ≈ 0,064 m → ~0,94 N·m con una pierna). |
| **Sentarse desde boca arriba** (levantar el torso pivotando en la cadera) | 1,0 kg × 9,81 × ~0,08 m ≈ 0,78 N·m; entre dos caderas ≈ 0,39 N·m | Holgado. |
| **Flexión con brazos desde boca abajo** (brazos casi verticales) | Hombro: componente horizontal pequeña. El peor caso es el brazo inclinado unos 45° con ~1 kg sobre los brazos: 0,5 kg × 9,81 × 0,12 m × sen 45° ≈ 0,42 N·m por hombro | Cabe con servos pequeños si el brazo mide ≤ 12 cm. Con brazos largos (útiles para palanca) crece linealmente. |
| **Pasar de lado a boca arriba o boca abajo** | Levantar el CoM sobre el borde del torso: la energía es m·g·Δh, ~2 kg × 9,81 × Δh. Con Δh de ~1 cm, ~0,2 J | Un torso con buena forma (§7-B) hace Δh ≤ 0, y entonces **rueda solo**. |

**Notas:**

- Recalcular con las masas reales del CAD.
- El stall es 3 veces el nominal, pero mantener el servo en stall lo calienta y lo daña. Las rutinas deben **pasar rápido** por las posturas de mayor torque.
- Con servos de 7,4 V (stall 19,5 kg·cm, nominal 5 kg·cm ≈ 0,49 N·m [fuente]), **la rodilla no alcanza** en cuclillas profundas [estimado].

---

## 7. Opciones para nuestro robot

Factibilidad: 1 a 5, para 2 kg y ~850 USD. Es mi juicio, no un dato.

### A. Rutinas keyframe clásicas (estilo RoboCup)

- **Cómo funciona:**
  - La IMU detecta que el robot está caído y clasifica la postura: boca abajo, boca arriba, de lado izquierdo o de lado derecho.
  - Se ejecuta la rutina correspondiente: 2 rutinas principales más 2 de "rodar hacia una canónica".
  - Se editan a mano en un simulador (MuJoCo) y luego en el robot.
- **Qué exige:**
  - Brazos de **3 GDL** (hombro pitch y roll, codo). Hoy hay robots con 1 GDL de hombro para proteger engranajes [fuente: Bonn], pero esa solución choca con poder rodar.
  - Cadera con **pitch ≥ ~100–120° de flexión** y tobillo con buen rango. El supino necesita rangos de pitch grandes [fuente: NimbRo].
  - Torques según §6.
- **Pros:** probado en decenas de robots, determinista y barato. Sin GPU.
- **Contras:** frágil ante posturas raras y ante el adoquín (una mano en una junta). Hay que afinar cada rutina a mano.
- **Riesgos:** quedar trabado en una postura intermedia. Mitigación: reintentar y volver a una postura conocida.
- **Factibilidad: 5/5.**

### B. Torso de "2 estados" (caparazón diseñado)

- **Cómo funciona:**
  - Se aplica el principio de King y Revzen al **torso y los hombros**. En el corte transversal, los costados del torso son **techos inclinados o curvos** cuyas normales pasan por fuera del CoM.
  - Así, si cae de lado, la gravedad lo hace rodar a boca abajo o a boca arriba.
  - La cabeza y la parte alta de la espalda tienen una forma que impide quedarse "de cabeza".
  - Los brazos se pliegan pegados al cuerpo como parte del caparazón.
- **Qué exige:**
  - Torso más ancho que profundo, con costados de radio pequeño o en V. Pecho y espalda relativamente planos (estables) y costados "inestables".
  - Unos ~30–80 g de carcasa adicional [estimado].
  - Validar en simulación probando todas las caras del casco convexo, como en el trabajo de King y Revzen.
- **Pros:** reduce el problema a 2 casos **sin servos extra**. Además la carcasa protege la electrónica del adoquín.
- **Contras:** las piernas y los brazos estirados cambian el casco convexo. El robot debe **plegarse** al caer para que la forma funcione. Puede aumentar la inercia del torso.
- **Riesgos:** en adoquín, una junta o un ladrillo saliente puede crear un "equilibrio" falso. King y Revzen reportan fallas en superficies curvas o con obstáculos [fuente].
- **Factibilidad: 4/5.** Es la idea con mejor relación costo/beneficio.

### C. "Ala" o tapa dorsal de volteo (inspirada en la cucaracha)

- **Cómo funciona:**
  - Un panel en la espalda (o dos, uno a cada lado) con **1 servo** se abre contra el suelo cuando el robot está boca arriba.
  - Lo hace rodar a boca abajo, que suele ser la postura más fácil para levantarse con flexión de brazos.
  - Se abre **asimétricamente** (un solo lado) para inducir *roll*, como el robot de Li et al.
- **Qué exige:** 1 servo pequeño (~20–40 g) y un panel ligero. La relación de masa ala/cuerpo debe ser < 0,5 [fuente], lo cual es trivial aquí.
- **Pros:** elimina por completo la rutina supina, que es la más difícil y la que pide más rango de cadera. Es mecánicamente simple.
- **Contras:** añade masa arriba (sube el CoM), un actuador más y un punto de falla.
- **Riesgos:** recibe golpes en cada caída de espaldas. Debe ser de TPU o tener bisagra fusible.
- **Factibilidad: 3,5/5.** Muy interesante si los brazos y la cadera no alcanzan para la rutina supina.

### D. Política aprendida en simulación (HumanUP o HoST en miniatura)

- **Cómo funciona:**
  - Se entrena con PPO en MuJoCo/MJX o Isaac a partir de posturas iniciales aleatorias, con terreno de adoquín simulado (heightfield de ladrillos con juntas).
  - Lleva penalización de torque y suavidad, y un escalador de acción.
  - Se puede **arrancar desde las rutinas A** como guía, como hace FIRM con keyframes.
- **Qué exige:**
  - Un modelo URDF/MJCF fiel (masas, fricción, backlash de los servos) y una GPU (el Lenovo Legion sirve).
  - Varias horas a días de iteración. Ojo: FIRM usó una A40 [fuente].
- **Pros:** maneja posturas raras y terreno irregular. En G1, FIRM pasó del 23 % al 93 % de éxito sobre terreno irregular frente a HoST [fuente].
- **Contras:** brecha sim-a-real con servos baratos (backlash, controlador de posición interno). Lento de depurar.
- **Riesgos:** comportamientos violentos que rompen piezas impresas. Hay que acotar el torque, como en el escalador de HoST [fuente].
- **Factibilidad: 3/5** como mejora, **2/5** como única solución.

### E. Apéndice extra: cola o "muleta" trasera

- **Cómo funciona:**
  - Una cola corta y rígida en la pelvis con 1 servo.
  - De lado, empuja para rodar, como la cola de VelociRoACH [fuente].
  - Al pararse forma un **trípode** (dos pies + cola) que reduce el torque de rodilla en la fase de cuclillas.
  - Al caminar se repliega o sirve de contrapeso en *pitch*.
- **Qué exige:** 1 servo y ~30–60 g [estimado]. Rango de ~180°.
- **Pros:** ayuda en dos problemas, rodar y la fase de cuclillas. Es barato.
- **Contras:** se puede enredar en el adoquín. Habría que verificar si el reglamento de la carrera permite apéndices. En piedras sueltas la cola de VelociRoACH bajó a 8/10 [fuente].
- **Riesgos:** recibe golpes al caer de espaldas.
- **Factibilidad: 3/5.**

### F. Manejo de la caída (obligatorio, combinable con todo)

- **Cómo funciona:**
  1. Detector con IMU: inclinación > ~30° o velocidad angular alta [fuente: NimbRo usa 30°].
  2. Reflejo: brazos hacia adelante o atrás según la dirección de la caída, rodillas flexionadas para bajar la altura (UKEMI [fuente]) y luego **soltar el torque** justo antes del impacto.
  3. Tras el impacto, esperar a que pase el rebote y **subir el torque gradualmente** [fuente].
- **Qué exige:**
  - Acolchado de TPU o espuma en codos, rodillas, espalda, frente y cabeza.
  - **Fusibles mecánicos**: acoples de cuerno de servo con pasador cortante o imán, y piezas sacrificables baratas.
  - Electrónica y batería en una zona protegida.
- **Pros:** sin esto, el resto no importa, porque ToddlerBot se rompía tras ~7 caídas [fuente]. El acolchado reduce el impacto varias veces [fuente: HRP-2P, airbags].
- **Contras:** algo de masa (~50–100 g [estimado]).
- **Riesgos:** falsos positivos del detector mientras camina en adoquín. Hay que ajustar umbrales con datos reales.
- **Factibilidad: 5/5.**

### G. Agitación y reintentos estocásticos

- **Cómo funciona:**
  - Si una rutina falla, se agitan brazos y piernas de forma asimétrica para inyectar energía en *roll* y salir de un "pozo" de energía, como las patas de la cucaracha [fuente].
  - Luego se clasifica de nuevo la postura y se reintenta.
- **Qué exige:** solo software, más un detector de "atascado" (sin cambio de orientación en N segundos).
- **Pros:** gratis. Cubre los casos raros que A y B no previeron.
- **Contras:** no es determinista. Gasta tiempo y batería.
- **Riesgos:** golpes repetidos contra el adoquín. Hay que limitar la amplitud.
- **Factibilidad: 4,5/5** como capa de respaldo.

### H. Modo cuadrúpedo de respaldo (gatear)

- **Cómo funciona:**
  - Si levantarse falla varias veces (o como estrategia deliberada en tramos muy malos), el robot **gatea en cuatro apoyos** con brazos largos.
  - Hay que confirmar si el reglamento lo permite: si el requisito es "bípedo", el gateo cuenta solo como recuperación.
- **Qué exige:** brazos casi tan largos como las piernas (cambia la estética y la masa) y codos fuertes.
- **Pros:** brazos largos también ayudan a levantarse, porque dan palanca y llevan el CoM sobre los pies más fácil.
- **Contras:** más masa en los brazos, que suben la inercia al caminar, y más torque en el hombro (§6 crece linealmente con el largo).
- **Factibilidad: 2,5/5.** Lo dejo como idea abierta.

### Descartadas o de baja factibilidad

- **Reorientarse en el aire (gato o Mini Cheetah):** a 40 cm el vuelo dura ~0,3 s [estimado]. El Mini Cheetah necesitó ~500 g por pie y ~3 m de altura [fuente]. **1/5.**
- **Airbag:** demasiado pesado y caro para 2 kg, y de un solo uso [juicio]. El acolchado pasivo captura buena parte del beneficio. **1/5.**
- **Cuerpo tipo Gömböc puro:** necesita tolerancias de ~0,1 mm en 10 cm y un cuerpo convexo homogéneo [fuente], incompatible con piernas. **1/5** como cuerpo completo. Sí se usa su idea parcialmente en B.
- **Rueda de reacción:** masa y consumo altos para un robot de 2 kg [juicio, sin fuente abierta]. **1,5/5.**

### Tabla comparativa

| Concepto | GDL extra | Masa extra [est.] | Cubre "cualquier postura" | Factibilidad |
|---|---|---|---|---|
| A. Keyframes | 0 (exige brazos de 3 GDL) | 0 | Parcial | 5 |
| B. Torso de 2 estados | 0 | 30–80 g | Reduce a 2 casos | 4 |
| C. Ala dorsal | 1 | 30–60 g | Elimina el caso supino | 3,5 |
| D. Política RL | 0 | 0 | Sí (si transfiere) | 3 |
| E. Cola o muleta | 1 | 30–60 g | Ayuda a rodar y en cuclillas | 3 |
| F. Manejo de caída | 0 | 50–100 g | Requisito previo | 5 |
| G. Agitación y reintentos | 0 | 0 | Respaldo | 4,5 |
| H. Modo cuadrúpedo | 0 (brazos largos) | 50–150 g | Respaldo | 2,5 |

### Recomendación preliminar

- **Base:** F + B + A + G. Primero sobrevivir, después usar la forma para reducir a 2 casos, después 2 rutinas keyframe y, si algo falla, reintentar agitando.
- **Si la rutina supina resulta muy difícil** por el rango de cadera o el torque de rodilla, se añade **C** (ala dorsal) para convertir supino en prono.
- **D** (RL) se deja como fase 2 para robustez en adoquín, aprovechando el Legion. **E** y **H** quedan como experimentos de simulación.

### Próximos pasos sugeridos

1. Modelar en MuJoCo un torso con la sección "2 estados" y probar todas las caras con brazos plegados.
2. Hacer la tabla de §6 con las masas reales del CAD y decidir el voltaje de los servos (12 V parece necesario para la rodilla [estimado]).
3. Imprimir una maqueta del torso de 2 estados (sin servos) y dejarla caer sobre adoquín real para contar en qué posición termina.

---

## Fuentes (todas abiertas durante esta investigación)

- HumanUP, *Learning Getting-Up Policies for Real-World Humanoid Robots*: https://arxiv.org/html/2502.12152v2 y página del proyecto https://humanoid-getup.github.io
- HoST, *Learning Humanoid Standing-up Control across Diverse Postures*: https://arxiv.org/html/2502.08378v1
- FIRM, *Unified Humanoid Fall-Safety Policy from a Few Demonstrations*: https://arxiv.org/html/2511.07407v1
- ToddlerBot: https://arxiv.org/html/2502.00893v4
- igus Humanoid Open Platform (Bonn): https://arxiv.org/pdf/1809.10701
- NimbRo-OP (Bonn, HSR 2012): https://www.ais.uni-bonn.de/papers/HSR12_NimbRo-OP.pdf
- Wilken et al., movimientos de caída (Bonn, HSR 2009): https://www.ais.uni-bonn.de/papers/HSR09_Wilken_Falling_Motions.pdf
- Fujiwara et al., UKEMI (ficha bibliográfica; el resumen no estaba disponible): https://www.cs.utexas.edu/~shivaram/readings/b2hd-FujiwaraKKKYH2002.html
- Fujiwara et al., HRP-2P que cae de forma segura: https://scispace.com/pdf/the-first-human-size-humanoid-that-can-fall-over-safely-and-31tyc7fpx0.pdf
- IEEE Spectrum, airbags para humanoides: https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls
- Domokos y Várkonyi, *Geometry and self-righting of turtles*: https://pmc.ncbi.nlm.nih.gov/articles/PMC2562404
- Gömböc (Wikipedia): https://en.wikipedia.org/wiki/G%C3%B6mb%C3%B6c
- Muñeco porfiado (Physics Van, U. Illinois): https://van.physics.illinois.edu/ask/listing/26904
- Reflejo de enderezamiento del gato (Wikipedia): https://en.wikipedia.org/wiki/Cat_righting_reflex
- Cucaracha: patas y alas juntas para enderezarse: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8315797/
- Li et al., robot con alas para enderezarse (IROS 2016): https://li.me.jhu.edu/wp-content/uploads/2016-IROS.pdf
- *Mechanical principles of dynamic terrestrial self-righting using wings*: https://arxiv.org/pdf/2103.09450
- King y Revzen, *Self-Righting Shell for Robotic Hexapod* (ICRA 2024): https://www.birds.eecs.umich.edu/assets/pdf/2024-King-Revzen-ICRA.pdf y https://par.nsf.gov/servlets/purl/10549315
- Casarez y Fearing, enderezamiento asistido por cola (IROS 2017): https://people.eecs.berkeley.edu/~ronf/PAPERS/casarez-iros2017.pdf
- ANYmal, recuperación de caídas aprendida: https://ar5iv.arxiv.org/html/1901.07517
- IEEE Spectrum, Mini Cheetah "gato que cae": https://spectrum.ieee.org/mini-cheetah-robots-feline-skills
- Self-righting mechanism (Wikipedia, robots de combate): https://en.wikipedia.org/wiki/Self-righting_mechanism
- Waveshare ST3215 (especificaciones del servo): https://docs.waveshare.com/ST3215_Servo

*Limitación:* se agotó el cupo de consultas web antes de abrir fuentes sobre Cubli (rueda de reacción), RoboCup Starkit y la hoja de datos del MX-28, así que no se citan.
