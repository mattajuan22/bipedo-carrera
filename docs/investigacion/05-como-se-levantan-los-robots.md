# 05 — Cómo se levantan los robots: videos, bibliografía y qué hacer con R1, R2 y R3

> Contexto: después de la primera ronda de simulación (`sim/RESULTADOS.md`), ningún candidato logra levantarse.
> El cuello de botella es geométrico: desde la "mesa" (cadera a 120°, piernas rectas, manos en el suelo) las manos de 17 cm
> dejan de tocar el suelo hacia 60° de inclinación del torso, y el robot solo queda en equilibrio sobre los pies por debajo de ~30°.
> Forzar ese paso con impulso dio picos de rodilla de 2,9 N·m (el par de bloqueo del STS3215).
>
> Convenciones (las mismas de los informes anteriores): **[fuente]** = dato de una página que abrí (ver *Fuentes*).
> **[estimado]** = cálculo mío con el modelo MuJoCo del repositorio. **[juicio]** = opinión sin medición.

---

## 0. Resumen

1. **Ningún robot documentado pasa de "manos y pies con piernas rectas" a "de pie" de un solo golpe.** Todos pasan antes por una
   postura en la que **los pies ya están debajo del centro de masa mientras las manos todavía tocan el suelo**. Solo después sueltan las manos.
   Las tres formas que encontré son: cuclillas profundas con manos adelante (Hamburg Bit-Bots), de rodillas sobre la punta de los pies
   con los antebrazos en el suelo (Jupp, Bonn) y a cuatro patas moviendo el tronco hacia atrás (HRP-2P, AIST) [fuente].
2. **HRP-2P describe exactamente nuestro problema.** Sus autores escriben que, sin la articulación de cintura, *las manos dejan el suelo
   antes de que el centro de masa llegue a las rodillas y el robot cae hacia adelante*. Descartaron brazos más largos (rompen las proporciones)
   y el movimiento dinámico (exige articulaciones fuertes y produce impactos grandes). Lo resolvieron con más rango de cadera y cintura [fuente].
3. **Cuando hay fase dinámica, es una sola, corta y bien ubicada.** Jupp usa un único empujón de brazos para volcarse sobre el borde
   delantero de los pies. HRP-2P solo tiene una transición dinámica (de rodillas a pies). Kuniyoshi muestra que lo que separa un éxito
   de un fracaso es el *momento* en que se inyecta la energía, no la trayectoria completa [fuente].
4. **Chequeo rápido con nuestro modelo [estimado]:** con cadera limitada a 120° y brazos de 17 cm **no existe ninguna postura** con manos y pies
   planos en el suelo y el centro de masa sobre los pies. Con **cadera a 130°** ya existen (margen de 2,5 cm), con **140°** el margen sube a 3,9 cm,
   y con **brazos de 20 cm** también existen aunque la cadera siga en 120°. Desde esa postura, desplegarse hasta quedar de pie es posible
   de forma casi estática con **rodilla ≤ 0,4 N·m y cadera ≤ 0,8 N·m**: sin impulso y sin acercarse al bloqueo. Ver §3.
5. **Recomendación principal para R1:** subir la flexión de cadera a 135–140° en el CAD (y brazos de ~20 cm como respaldo) y cambiar la
   rutina boca abajo por **"mesa → acercar los pies → V invertida → soltar manos → desplegar"**. Para boca arriba (54 % de las caídas),
   **rodar a boca abajo** con un solo brazo y reutilizar esa rutina.
6. **R2 (rodilla de ave)** queda justo al límite en el chequeo: el mejor caso tiene el centro de masa en el borde de la punta del pie.
   Necesita otra ruta, probablemente sentarse sobre las canillas como hacen las aves [juicio].
7. **R3 (palancas)** sale bien en el chequeo boca abajo (la palanca delantera alcanza el suelo con el centro de masa ya sobre los pies),
   pero sus palancas solo se mueven adelante-atrás y **no le sirven para salir de "de lado"**, que es el 45 % de sus caídas.
8. **Lo que más falla en la práctica** no es la rutina en sí, sino el hardware: articulaciones que se traban o se quedan atrás,
   engranajes gastados, batería baja y motores calientes tras varios intentos (B-Human, Jupp, Wolfgang) [fuente].
   Las rutinas que funcionan al 97 % tienen **máquina de estados con condiciones de aborto y reintentos limitados** [fuente].

---

## 1. Qué hacen los robots que sí se levantan

### 1.1 Robots de servos (los más parecidos al nuestro)

**Jupp (Bonn, 2005–2006): 60 cm, 2,3 kg, 19 servos de modelismo** [fuente: Stückler, Schwenk y Behnke]

Es el caso más cercano en tamaño y masa. Los servos de pierna daban 2,0 N·m y los de brazo solo 0,64 N·m.
Los autores dicen que **los brazos eran demasiado cortos para sostener el movimiento solos**, así que la rutina se apoya en rodillas y pies.

- *Boca abajo (4 fases):*
  1. Levanta el tronco y pone los antebrazos debajo de los hombros. Levanta los pies para que **las rodillas toquen el suelo** y lleva el tobillo a su máximo.
  2. Dobla columna, caderas y rodillas para llevar el centro de masa **cerca del borde delantero de los pies**. Queda apoyado en rodillas, punta de los pies y antebrazos.
  3. **Fase dinámica:** estira los codos y gira los hombros hacia +90°, de modo que el cuerpo **se vuelca sobre el borde delantero de los pies**.
  4. Lleva todas las articulaciones a cero (de pie).
- *Boca arriba (4 fases):*
  1. Se sienta con los brazos apoyados detrás de la espalda.
  2. Forma un "puente" sobre los brazos.
  3. **Fase dinámica:** inclina el tronco atrás y luego lanza los brazos adelante mientras la columna acelera el tronco hacia adelante; el centro de masa pasa sobre los pies.
  4. De pie.
- Cada rutina tiene **un solo parámetro crítico** (amplitud de cadera boca arriba, amplitud de codo boca abajo) con un rango que funciona [fuente].
- Duración: ~8–12 s boca arriba y ~8 s boca abajo, según los gráficos [fuente].
- Resultado: **100 de 100 en laboratorio** con batería normal. Su principal falla: **con batería baja, el voltaje de los brazos colapsa en la fase dinámica boca abajo** [fuente].
- Ojo: Jupp tiene una articulación de columna (pitch y roll) que nuestros candidatos no tienen.

**Wolfgang-OP (Hamburg Bit-Bots): 78 cm, ~8 kg, Dynamixel MX-64/106, brazos de 38 cm y piernas de 41 cm** [fuente: tesis de Stelter]

- La rutina define con **splines quínticas en coordenadas cartesianas** la posición de las dos manos y los dos pies, y una cinemática inversa calcula los ángulos.
  Un PID con la IMU corrige cadera pitch y roll, pero **solo desde las cuclillas**, cuando ya está sobre los pies.
- *Boca abajo:* brazos arriba de la cabeza (pasando por un punto lateral para no rozar el suelo) → recoge las piernas con los pies planos →
  brazos adelante y abajo empujando el tronco hacia **cuclillas** mientras los pies se mueven hacia atrás → cuclillas estables → se estira.
- *Boca arriba:* se apoya en las muñecas → rota los brazos sobre el hombro para levantar el tronco y meter las piernas debajo → cuclillas → sigue como boca abajo.
- **Lección geométrica clave:** con las manos **demasiado cerca de los pies** no había una postura intermedia estable para pasar a cuclillas.
  En el robot real lo arreglaron **cambiando la distancia manos-pies**. La posición de las manos respecto de los pies es el parámetro que más importa [fuente].
- En simulación: 18/20 con el estabilizador, 16/20 sin él y 14/20 con la rutina de keyframes clásica. Su método tardó ~3 s menos que los keyframes [fuente].
- Par: la rutina de keyframes carga más los **brazos** (pico de ~12 N·m en el hombro). La de splines carga más las **piernas**.
  Con intentos repetidos **los motores se calientan y pierden par; la rodilla es la mayor preocupación** y planeaban agregar resortes de torsión [fuente].

**NAO (B-Human y otros equipos de la Standard Platform League)** [fuente: "Stand Up, NAO!" y documentación de B-Human]

- *Boca abajo:* junta las piernas, rota los brazos, estira las piernas para levantar el cuerpo sobre brazos y cabeza, **pasa el centro de masa sobre los pies** e inclina el tronco hacia arriba.
- *Boca arriba:* brazos detrás de la espalda, balancea las piernas arriba y adelante para inclinar el tronco, abre las piernas y pasa el peso a una pierna y luego a la otra.
- *De lado:* primero un movimiento que lo lleva a boca arriba o boca abajo.
- **Por qué falla:** brazos atrapados debajo del cuerpo y, sobre todo, **una articulación que se queda atrás** (con 20° de error el equilibrio simple ya no alcanza). Los robots gastados fallan más.
- **Solución de B-Human:** mide el error entre el ángulo pedido y el real (con ~36 ms de retardo del servo), y **compensa con otras articulaciones**.
  La rutina es una máquina de estados con **ramas, condiciones de aborto por ángulo del tronco y número máximo de reintentos**.
  Éxito: **97,5–98,1 %** en competencias de 2019 a 2025 (cayó a 81,7 % en 2024 por dos robots muy gastados) [fuente].
- Videos en cámara lenta: [boca abajo](https://youtu.be/IrvGDhXbcEw), [boca arriba](https://youtu.be/ZIa7yWbf0D4) (enlaces tomados del paper).

**Starkit (campeón KidSize 2021)** [fuente]

- "Caída activa": al detectar la caída, lanza los brazos hacia el lado de la caída y **arranca la rutina de levantarse desde esa postura**.
  Recupera 1,6 veces más rápido boca arriba y 1,4 veces boca abajo.
- Ese movimiento castigaba los servos de hombro, así que hicieron **brazos flexibles y rodamientos de apoyo en todas las extremidades**.

### 1.2 Robots grandes (lecciones de estrategia, no de hardware)

- **HRP-2P (AIST, tamaño humano)** [fuente: Hirukawa et al.]
  - Divide el movimiento en **10 estados de contacto** (pie, rodilla y punta, muñeca + rodilla + punta, pecho y punta, etc.) con un controlador por transición.
  - **El paso difícil es soltar las manos desde a cuatro patas.** Lo hace moviendo el centro de masa hacia atrás, sobre las rodillas, mientras los brazos todavía sostienen el tronco.
    Para eso **la articulación de cintura es indispensable**; sin ella, las manos dejan el suelo antes de que el centro de masa llegue a las rodillas.
  - La **única transición dinámica** es de rodillas a pies: balancea la cadera para mecer el tronco hacia atrás pivotando sobre la punta de los pies.
    Es dinámica porque rodillas y plantas no pueden tocar el suelo al mismo tiempo.
  - Rangos ampliados a propósito: cadera pitch −125° a 42°, rodilla 0 a 150°, cintura −5 a 60°.
- **Kuniyoshi et al., "Roll-and-Rise"** [fuente]: levantarse de forma totalmente dinámica, aprovechando la interacción cuerpo-suelo con control mínimo.
  El éxito depende de **pocos puntos críticos** y del **momento** en que se inyecta energía; fuera de esos puntos el movimiento puede variar mucho.
- **Atlas (Boston Dynamics)** [fuente: heise]: aparta las extremidades, **pone los pies al lado del tronco**, y desde ahí sube pasando el peso sobre su centro de gravedad.
  Si detecta algo raro, aborta y vuelve a acostarse de forma segura.
- **Políticas aprendidas (HoST, HumanUP)** [fuente]: dividen el problema en etapas por altura (enderezar el tronco, subir, estar de pie), limitan par y velocidad,
  y HumanUP **rueda de boca abajo a boca arriba** antes de levantarse. Videos en las páginas de los proyectos (§5).
- **Bípedo sin brazos (JiaRan, con ruedas)** [fuente: FTSR, 2026]: aprende a levantarse desde boca abajo, boca arriba y de lado con un currículo de fuerza guía;
  15/15 en pruebas reales. Es lo más cercano a R3 que encontré, pero tiene ruedas en los pies.

### 1.3 Resortes en la rodilla

- Wolfgang planeaba **resortes de torsión en la rodilla** por el calentamiento [fuente].
- En otros robots, un resorte paralelo en la rodilla bajó el par pico 30 % (ANYmal) o de 30 a 10 N·m (pierna de medio tamaño con embrague) [fuente: humanoid.guide].
- La contra: **un resorte fijo ayuda en una fase y estorba en otra**. Por eso se usan embragues o contactos de una sola dirección que solo cargan en cierta zona del recorrido [fuente].

---

## 2. Patrones comunes

| Patrón | Quién lo usa | Qué significa para nosotros |
|---|---|---|
| **Postura puente estática:** manos en el suelo y centro de masa ya sobre los pies | Wolfgang (cuclillas), Jupp (rodillas + punta), HRP-2P (cuatro patas + cintura), NAO | Es lo que nos falta. Hay que diseñar el robot para que esa postura exista (§3). |
| **La distancia manos-pies es el parámetro clave** | Wolfgang lo tuvo que cambiar en el robot real | En vez de alargar solo los brazos, acercar los pies a las manos (más flexión de cadera y rodilla). |
| **Una sola fase dinámica, corta** | Jupp, HRP-2P, Kuniyoshi | Si usamos impulso, que sea al final y desde una postura casi equilibrada, no para cruzar 30° de brecha. |
| **Reducir a dos casos** | NAO, igus, HumanUP | Rodar a boca abajo o boca arriba antes de levantarse. |
| **Máquina de estados con aborto y reintento** | B-Human, Atlas | Si el tronco sale de un rango, volver a una postura conocida y reintentar (con límite). |
| **El hardware falla antes que la rutina** | B-Human, Jupp, Wolfgang | Batería, calor y engranajes gastados. Medir voltaje y temperatura antes de cada intento. |

---

## 3. Chequeo rápido con nuestro modelo [estimado]

Para comprobar si el patrón del "puente estático" aplica, busqué con el modelo MuJoCo (`sim/modelos.py`) todas las posturas simétricas con
**pies planos en el suelo, manos (o palanca) tocando el suelo y el tronco sin tocar el suelo**, en una grilla de 10° para cadera, rodilla y hombro,
20° para el codo y 5° para la inclinación del tronco. Para cada una medí si el centro de masa cae dentro del pie con al menos 5 mm de margen.
Si existe, el robot puede soltar las manos sin impulso. Scripts: `sim/puente_estatico.py` y `sim/camino_puente.py`;
salidas en `sim/resultados/puente_estatico.txt` y `sim/resultados/camino_puente.txt`.

| Candidato | Flexión máx. de cadera | Brazo total | Posturas con manos en el suelo | Con CoM sobre los pies | Mejor margen |
|---|---|---|---|---|---|
| R1 | 120° (actual) | 17 cm (actual) | 1.644 | **0** | CoM 3,7 cm **por delante** de la punta |
| R1 | 130° | 17 cm | 1.866 | 8 | 2,5 cm |
| R1 | 140° | 17 cm | 2.326 | 31 | 3,9 cm |
| R1 | 120° | 20 cm | 2.460 | 28 | 4,8 cm |
| R1 | 120° | 22 cm | 3.225 | 110 | 4,8 cm |
| R1 | 140° | 22 cm | 5.021 | 557 | 4,8 cm |
| R2 | (cadera de ave, −120° a 60°) | 17 cm | 7.559 | **0** | CoM en el borde de la punta (0,2 cm afuera) |
| R2 | (cadera de ave) | 22 cm | 9.153 | **0** | CoM en el borde de la punta |
| R3 | 120° | palanca de 16 cm | 758 | 54 | 4,8 cm |

(El margen máximo posible es ~4,8 cm porque mide desde el centro del pie de 12 cm, contando el centro de las almohadillas.)

**Qué dice esto:**

- Confirma la conclusión de la primera ronda: **con el R1 actual la brecha no se puede cruzar de forma estática**.
- La brecha se cierra con **10–20° más de flexión de cadera** o con **3 cm más de brazo**. Lo primero es más barato en masa y en par de hombro.
- La postura puente que aparece en R1 con cadera a 140° es una **"V invertida"**: tronco casi horizontal, cadera muy flexionada, rodillas a 20–30°,
  pies debajo del pecho y manos 2–3 cm por delante de la punta de los pies.
- **Desplegarse desde esa V hasta de pie** (`camino_puente.py`, interpolación lineal de articulaciones con el pie plano) mantiene el centro de masa
  dentro del pie todo el recorrido (margen mínimo de 4,6 cm), con **rodilla ≤ 0,38 N·m y cadera ≤ 0,82 N·m** por lado en estático.
  Está por debajo del par nominal del STS3215 (0,98 N·m). Comparado con el pico de 2,9 N·m del intento con impulso, es la diferencia entre
  una rutina sostenible y una que quema servos.

**Límites del chequeo:**

- Es estático: no dice cómo llegar desde acostado hasta la V (eso sigue siendo trabajo de la siguiente ronda), ni incluye fricción, deslizamiento ni dinámica.
- El modelo **no tiene colisiones internas**: falta verificar en CAD que el muslo a 130–140° no choque con la panza ni con los soportes del servo de cadera.
  Al igus Humanoid le pasó justo esto: el rango de cadera de la primera versión no alcanzaba y tuvieron que rediseñar [fuente, ver informe 02].
- En R2 puede haber una solución fuera de la grilla o con otra forma de apoyo (§4.2). El resultado de R2 hay que leerlo como "difícil", no como "imposible".
- Masas y medidas siguen siendo supuestos hasta tener CAD.

---

## 4. Recomendaciones por candidato

### 4.1 R1 (clásico, brazos de 3 ejes)

1. **Cambio de diseño:** flexión de cadera hasta **135–140°** (hoy 120°). Verificarlo en CAD desde ya. Si el muslo choca con el torso, rebajar el frente de la pelvis
   o mover la batería hacia atrás. Como respaldo, **brazos de ~20 cm** (hoy 17 cm).
2. **Nueva rutina boca abajo (5 etapas, cada una termina en una postura estable):**
   1. Flexión de brazos hasta la "mesa" (ya encontrada).
   2. **Acercar los pies a las manos** ("oruga"): flexionar cadera y rodillas mientras los pies se arrastran o se mueven uno a la vez, con apoyo en dos manos y un pie.
   3. **V invertida** con los pies debajo del pecho (postura puente del §3).
   4. Soltar las manos.
   5. Desplegar hasta de pie, despacio, con el estabilizador de IMU activo solo desde aquí (como Wolfgang).
   - Ruta alternativa si la oruga patina en adoquín: **la de Jupp**, de rodillas sobre la punta de los pies con antebrazos en el suelo y un solo empujón corto de brazos.
     Exige tobillo con buena extensión y rodillas protegidas.
3. **Boca arriba (54 % de las caídas): rodar a boca abajo** con un solo brazo cruzando el cuerpo y la pierna contraria empujando, como HumanUP (en sentido inverso)
   y la cucaracha del informe 02. Así hay una sola rutina difícil que afinar. La sentadilla con brazos atrás (Jupp, NAO) queda como plan B.
4. **Rodilla:** con la ruta estática el par baja mucho, pero igual conviene reforzarla para el apoyo en un pie, los reintentos y el calor.
   Un resorte de torsión **que solo actúe en flexión profunda** (más de ~90°) ayuda justo donde se necesita y no estorba al correr [juicio].
5. **Control:** máquina de estados al estilo B-Human. Revisar inclinación del tronco en cada etapa, abortar a la última postura estable si sale de rango,
   y limitar los reintentos. Antes de cada intento, revisar voltaje y temperatura de los servos (lecciones de Jupp y Wolfgang).

### 4.2 R2 (tipo ave, rodilla invertida, brazos de 2 ejes)

- En el chequeo, ni con brazos de 22 cm aparece una postura puente con pies planos. El mejor caso deja el centro de masa justo en la punta del pie.
- Idea a probar [juicio]: **sentarse sobre las canillas** (como descansan las aves) y subir desde ahí. Con la rodilla invertida, las canillas
  y los pies pueden quedar en el suelo, debajo del cuerpo, sin necesitar que las manos sostengan el tronco al final.
  Es la versión "ave" de las rodillas de Jupp y HRP-2P.
- Si eso no funciona en simulación, R2 necesitaría una fase dinámica parecida a la de Jupp, que es justo lo que queremos evitar.

### 4.3 R3 (palancas delantera y trasera, sin brazos)

- **Boca abajo sale bien en el chequeo:** la palanca delantera alcanza el suelo con el centro de masa ya sobre los pies, incluso con cadera a 120°.
- **El problema es "de lado" (45 % de sus caídas).** Las palancas solo giran adelante-atrás, así que no pueden hacerlo rodar.
  Habría que rodar moviendo las piernas (balancear una pierna cruzada con la cadera en roll) o con un torso diseñado para rodar solo.
  No encontré ningún bípedo sin brazos y sin ruedas que lo resuelva. El más parecido es JiaRan, que tiene ruedas y una política aprendida.
- Conclusión: R3 sigue siendo el más débil para el requisito de "levantarse desde cualquier posición", aunque su rutina boca abajo sea la más fácil.

---

## 5. Videos y páginas para ver

| Qué | Dónde |
|---|---|
| NAO levantándose boca abajo (cámara lenta) | https://youtu.be/IrvGDhXbcEw |
| NAO levantándose boca arriba (cámara lenta) | https://youtu.be/ZIa7yWbf0D4 |
| HoST: Unitree G1 levantándose desde suelo, pared, sofá, pendiente | https://taohuang13.github.io/humanoid-standingup.github.io |
| HumanUP: G1 levantándose en ladrillo, pasto, pendiente | https://humanoid-getup.github.io/ |
| ToddlerBot (impreso en 3D, flexiones y plancha) | https://toddlerbot.github.io |
| JiaRan, bípedo sin brazos que se levanta (FTSR) | https://2350575870.github.io/force-guided.github.io/ |
| igus Humanoid Open Platform (videos embebidos, sin descripción) | https://ais.uni-bonn.de/nimbro/OP |
| Atlas levantándose (artículo con video) | https://heise.de/-11111880 |
| Unitree G1 haciendo "kip-up" (levantarse de un salto) | https://e.vnexpress.net/news/tech/tech-news/china-s-unitree-g1-becomes-world-s-first-humanoid-robot-to-perform-kip-up-4865263.html |

No pude verificar el contenido exacto de los videos de YouTube embebidos; los enlaces vienen de los papers o de las páginas de cada proyecto.

---

## 6. Siguiente ronda de simulación sugerida

1. R1 con cadera a 140° y colisiones internas activadas: rutina por etapas **mesa → oruga → V invertida → de pie**, cada etapa optimizada por separado
   y con la postura final de cada etapa como condición (en vez de optimizar las 4 poses a ciegas).
2. La misma rutina con cadera a 130° y brazos de 20 cm, para elegir la combinación más barata.
3. Ruta alternativa de Jupp (rodillas + punta de los pies) para comparar.
4. Boca arriba: rodar a boca abajo con un brazo.
5. Medir en todas el par pico y el par RMS de rodilla, cadera y hombro, con batería al 80 % del voltaje (la falla de Jupp).
6. R2: probar la postura "sentado sobre las canillas".

---

## Fuentes

- Stückler, Schwenk y Behnke, *Getting Back on Two Feet: Reliable Standing-up Routines for a Humanoid Robot* (IAS-9, 2006). https://www.ais.uni-bonn.de/behnke/papers/IAS9.pdf · https://ais.uni-bonn.de/behnke/papers/ias-9.html
- Stelter, tesis de licenciatura sobre levantarse con splines en Wolfgang-OP (Universidad de Hamburgo, 2020). https://tams.informatik.uni-hamburg.de/paper/2020/BSc_Sebastian_Stelter.pdf
- *Stand Up, NAO! Increasing the Reliability of Stand-Up Motions Through Error Compensation in Position Control* (2025). https://arxiv.org/html/2510.02129v1
- Documentación de B-Human, KeyframeMotionEngine. https://docs.b-human.de/master/motion/motion-keyframemotionengine/
- Starkit, RoboCup Humanoid KidSize 2021 Champion Team Paper. https://arxiv.org/pdf/2110.08377
- Hirukawa et al., *The Human-size Humanoid Robot That Can Walk, Lie Down and Get Up* (HRP-2P, IJRR 2005). https://scispace.com/pdf/the-first-humanoid-robot-that-has-the-same-size-as-a-human-10x00ohmty.pdf
- Kuniyoshi et al., *Roll-and-Rise* (resumen, J. Robotics Society of Japan). https://www.jstage.jst.go.jp/article/jrsj1983/23/6/23_6_706/_article/-char/en
- Ficht et al., AGILOped (ARM 2025). https://www.ais.uni-bonn.de/papers/ARM_2025_Ficht_AGILOped.pdf
- HoST, *Learning Humanoid Standing-up Control across Diverse Postures*. https://arxiv.org/html/2502.08378v2
- HumanUP, *Learning Getting-Up Policies for Real-World Humanoid Robots*. https://arxiv.org/html/2502.12152v2
- ToddlerBot. https://arxiv.org/html/2502.00893v4
- FTSR, *Robust Fall Recovery for Armless Bipedal-Wheeled Robots Via Force-Guided Learning* (2026). https://arxiv.org/html/2606.14270
- Atlas, explicación de Boston Dynamics (heise). https://heise.de/-11111880
- Resortes paralelos en articulaciones de humanoides (humanoid.guide). https://humanoid.guide/?p=20835
- Animación de personajes levantándose (fases manos-pies). https://arxiv.org/pdf/2304.05056
