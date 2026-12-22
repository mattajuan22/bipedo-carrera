# 10 — Acelerar K4 en adoquín: control, pierna estirada y rodilla

> Fecha: 22-dic-2026. Prueba en simulación las tres mejoras propuestas tras el informe 09, por separado y juntas, sobre un adoquín más suave (pedido de Danna).
> Robot: R1 con la marcha K4 (tronco y brazos activos) y el pie P2 (balancín + dedo). Simulador y modelo de servo iguales que en el informe 09.
> Código: `sim/marcha.py` (control y mecanismo de rodilla), `sim/servo.py` (resorte paralelo), `sim/optimizar_marcha.py` (variantes), `sim/evaluar_marcha.py`. Resultados: `sim/resultados/marcha/*_suave.json` y `sim/resultados/marcha/comparacion_variantes.csv`; tabla y figura con `sim/informe10_calculos.py`.

---

## 0. Resumen

1. **La mejora que funciona es la de control.** Con ella K4 + P2 va a **0,29 m/s en adoquín, sin caídas en 30 terrenos nuevos, y la corrida más lenta va a 0,27 m/s**. En plano llega a 0,33 m/s, cerca de los 0,34 m/s de NAO (que son en cancha plana). La base, con la misma optimización pero sin la mejora, va a 0,20 m/s. Es +44 % y la diferencia es clara en la prueba pareada (p < 0,0001).
2. **Las dos piezas del control importan.** Sin la pisada por punto de captura el robot se cae en 12 de 30 adoquines; sin esperar el contacto, en 4 de 30.
3. **Con el control, el robot da pasos el doble de largos** (6,4 cm contra 3,2 cm), con el mismo ritmo aproximado. Eso es lo que sube la velocidad.
4. **Estirar la pierna no ayudó.** Descarga poco la rodilla (32 % contra 35 % del tiempo sobre su par cómodo), hubo 2 caídas de 30 y la velocidad no cambió de forma clara. El optimizador siempre se va al límite más agachado que se le permite.
5. **La biela y el resorte de rodilla descargan la rodilla** (27 % del tiempo sobre su par cómodo) y suben la velocidad en plano (0,30 m/s), pero **solos no mejoran el adoquín** (0,22 m/s, 1 caída). Sumados al control mantienen la velocidad (0,30 m/s) con la rodilla mucho más descansada (28 % contra 46 %), pero con 3 caídas de 30.
6. **El costo del control es la rodilla:** con pasos más largos pasa el 46 % del tiempo sobre su par cómodo y aguanta empujones algo menores (2,5 / 3 N). Por eso el mecanismo de rodilla sigue siendo la segunda prioridad.

---

## 1. Qué cambió respecto al informe 09

### 1.1 Adoquín más suave
| | Antes (informe 09) | Ahora |
|---|---|---|
| Escalón entre piedras vecinas | hasta 10 mm (±5 mm cada una) | **hasta 4 mm** (±2 mm) |
| Ancho de junta | 5–15 mm | **3–8 mm** |
| Profundidad de junta | 5–10 mm | **2–4 mm** |
| Inclinación de cada piedra | hasta 1,5° | **hasta 0,75°** |

Medido sobre el mapa generado: el escalón entre celdas vecinas en el percentil 99 bajó de 6,9 a 2,9 mm, y el máximo de 14,7 a 6,2 mm. Corresponde a un adoquín bien colocado y algo gastado; **hay que confirmarlo midiendo la pista real** (bastan un calibrador y una regla sobre 20 juntas).

Dato útil: la marcha de ayer, sin reoptimizar, va casi igual en el adoquín suave (0/30 caídas, 0,20 m/s) que en el brusco (0,19 m/s). **El terreno no era lo que la frenaba**; lo era el controlador.

### 1.2 Las tres mejoras
- **Punto 1, control** (`mejora_control`):
  - **Pisada por punto de captura:** el pie en vuelo cae más adelante o más al costado según la diferencia entre la velocidad del cuerpo y la pedida, multiplicada por √(altura/g). Es la idea de "dar un paso de rescate" de forma continua: cada paso corrige un poco. Se suma al ajuste por inclinación que ya existía.
  - **Esperar el contacto:** antes, el cambio de pie ya se adelantaba si el pie tocaba el suelo antes de tiempo. Ahora, además, si el pie llega al final del vuelo sin tocar (por ejemplo, sobre una junta), el ritmo se detiene hasta 0,3 del paso y el pie baja hasta 12 mm buscando el suelo.
  - **Ritmo adaptable:** el paso se acelera si el error del punto de captura es grande. El optimizador lo dejó casi en cero (k_t ≈ 0,02), así que no aporta.
- **Punto 2, pierna estirada:** la altura de cadera (z0) se limitó a 0,262–0,278 m, es decir, rodilla doblada entre ~47° y casi recta. La marcha de ayer usaba 0,246 m (~60°).
- **Punto 3, rodilla:** biela que multiplica el par del servo por 1,4 (de 2,94 a 4,12 N·m de bloqueo) y divide su velocidad por 1,4, más un resorte paralelo de un solo lado que ayuda a extender la rodilla. El optimizador elige la rigidez (0–1,2 N·m/rad) y desde qué ángulo empieza a actuar (0–45°). Se modeló el aumento de inercia y fricción que ve la articulación; no se modelaron pérdidas propias de la biela.

### 1.3 Cómo se comparó
- Cada variante se reoptimizó con CMA-ES, **20 generaciones, población 16, desde el mismo punto de partida** (K4 + P2 de ayer), en 1 plano y 6 adoquines suaves por generación.
- **La velocidad pedida quedó libre** (0,15–0,6 m/s), para que cada variante pueda dar pasos más largos si le conviene.
- Evaluación en **30 adoquines suaves nuevos** (semillas 100–129, las mismas para todas las variantes) y 10 corridas en plano. Como los terrenos son los mismos, la velocidad se compara **corrida a corrida** contra la base (prueba de Wilcoxon pareada).

---

## 2. Resultados

![Velocidad en adoquín suave y carga de rodilla por variante](10-figura-variantes.png)

**Figura.** a) Velocidad media de cada una de las 30 corridas en adoquín suave (los mismos 30 terrenos para todas las variantes); la raya vertical es la mediana y los círculos abiertos son corridas con caída, con su velocidad hasta caer. A la derecha, caídas de 30. b) Fracción del tiempo con el servo de rodilla sobre su par cómodo. Todas las variantes usan K4 + pie P2 y se reoptimizaron 20 generaciones; "1 + 3, desde el mejor 1" partió del resultado de la variante 1.

| Variante | Caídas | v media adoquín | Peor corrida | v plano | Rodilla sobre par cómodo | Paso | Empujón (frontal / lateral) | Diferencia mediana vs. base | p |
|---|---|---|---|---|---|---|---|---|---|
| Ayer, sin reoptimizar | 0/30 | 0,20 | 0,08 | 0,23 | 34 % | 3,0 cm | 3 / 3 N | −0,013 | 0,17 |
| Base reoptimizada | 0/30 | 0,20 | 0,07 | 0,24 | 35 % | 3,2 cm | 3 / 4 N | — | — |
| **1. Control** | **0/30** | **0,29** | **0,27** | **0,33** | 46 % | **6,4 cm** | 2,5 / 3 N | **+0,074** | **< 0,0001** |
| 2. Pierna estirada | 2/30 | 0,22 | 0,14 | 0,27 | 32 % | 3,7 cm | 2,5 / 3 N | +0,015 | 0,055 |
| 3. Biela + resorte | 1/30 | 0,22 | 0,07 | 0,30 | 27 % | 3,2 cm | 3 / 4 N | +0,009 | 0,096 |
| 1 + 2 + 3 | 0/30 | 0,18 | 0,15 | 0,22 | 26 % | 3,7 cm | 3 / 3 N | −0,041 | 0,005 |
| 1 + 3 | 3/30 | 0,27 | 0,22 | 0,30 | 33 % | 4,3 cm | 4 / 4 N | +0,049 | < 0,0001 |
| 1 + 3, desde el mejor 1 | 3/30 | 0,30 | 0,24 | 0,29 | 28 % | 5,1 cm | 2,5 / 4 N | +0,077 | 0,0001 |

Velocidades en m/s. "Peor corrida" es la más lenta de las que no se cayeron. Tabla completa en `comparacion_variantes.csv`.

Notas:
- "Rodilla sobre su par cómodo": fracción del tiempo con el servo de rodilla sobre su par nominal (0,98 N·m; 1,37 N·m con la biela, porque ella multiplica también el par nominal visto desde la rodilla).
- "Paso" = velocidad media en adoquín × duración del paso.
- p de Wilcoxon contra la base, sin corregir por comparaciones múltiples. Con 6 comparaciones, el umbral de Bonferroni es 0,008.

### 2.1 Control
- Es la única variante que mejora en todo lo que importa en adoquín: velocidad media, mediana y peor corrida, sin caídas.
- Pide 0,42 m/s y logra 0,29; los pasos pasan de 0,16 a 0,22 s y de 3,2 a 6,4 cm.
- Quitar piezas del control, con los mismos parámetros:

| | Caídas | v media | v mediana |
|---|---|---|---|
| Control completo | 0/30 | 0,29 | 0,29 |
| Sin esperar el contacto | 4/30 | 0,29 | 0,32 |
| Sin pisada por punto de captura | 12/30 | 0,22 | 0,26 |

  El punto de captura es lo que permite pasos largos sin caerse; la espera del contacto evita las caídas que quedan cuando el pie cae en una junta.

### 2.2 Pierna estirada
- La rodilla se descarga menos de lo que se esperaba: 32 % contra 35 %. En una prueba rápida, con los parámetros de ayer y solo subir z0 a 0,268, bajaba a 24–26 %, pero al reoptimizar el robot usa ese margen para ir algo más rápido.
- El optimizador se queda en el límite inferior permitido (0,262), señal de que más agachado equilibra mejor.
- Se descarta como mejora por sí sola.

### 2.3 Biela y resorte de rodilla
- Baja la carga de la rodilla de 35 % a 27 % y sube la velocidad en plano de 0,24 a 0,30 m/s.
- En adoquín no cambia de forma clara (0,22 m/s, p = 0,10), porque ahí el límite es el equilibrio y no la fuerza.
- El resorte que elige el optimizador es suave: 0,22 N·m/rad desde 5°, o sea ~0,2 N·m de ayuda con la rodilla a 60°. Casi todo el beneficio viene de la biela.
- El pico de par de rodilla sigue tocando el nuevo máximo (4,1 N·m) en algún momento de cada corrida.

### 2.4 Combinaciones
- **1 + 2 + 3 sale peor que la base** (0,18 m/s): obligar a estirar la pierna le quita al control el margen que necesita para dar pasos largos.
- **1 + 3 desde el punto común** (3/30 caídas, 0,27 m/s) quedó por debajo del control solo. Con 30 parámetros y 20 generaciones, el optimizador no llegó tan lejos.
- **1 + 3 partiendo del mejor control** iguala su velocidad (0,30 m/s) con la **rodilla mucho más descansada (28 % contra 46 %)**, pero se cayó 3 veces de 30 y aguanta algo menos el empujón frontal. Las caídas pueden ser del optimizador y no del mecanismo; no hay datos para separarlo.

---

## 3. Cuánto confiar en estos números

1. **Una sola optimización por variante.** CMA-ES con 20 generaciones encuentra un buen punto, no el mejor. Las diferencias de ±0,02 m/s entre variantes pueden deberse a la optimización y no a la mejora. La del control (+0,09 m/s, corrida a corrida) es demasiado grande para eso.
2. **La pisada por punto de captura usa la velocidad real del cuerpo**, que en simulación es exacta. En el robot hay que estimarla con la IMU y la cinemática de las piernas, con ruido y retardo. Es lo primero que hay que probar en el robot real (ver §4).
3. **El adoquín suave es un supuesto** (§1.1) hasta medir la pista.
4. **El modelo del servo sigue siendo optimista** (5,2 rad/s sin carga contra 4,72 de la hoja de datos). Con la biela ×1,4 la velocidad de rodilla baja a 3,7 rad/s en el modelo.
5. **Comparación con NAO:** sus 0,34 m/s son en cancha plana. En plano, con el control, R1 llega a 0,33 m/s en simulación.

---

## 4. Recomendación

1. **Implementar primero el control en el robot real.** No cuesta nada y es lo único que subió la velocidad de forma clara. Orden sugerido:
   - **Esperar el contacto:** necesita saber cuándo toca el pie. Con los microinterruptores o las FSR del informe 03 basta.
   - **Pisada por punto de captura:** necesita la velocidad del cuerpo. Se estima con la IMU y la cinemática de la pierna de apoyo; hay que probar en simulación cuánto ruido aguanta (siguiente paso sugerido).
2. **No estirar la pierna.** Se descarta.
3. **Dejar la biela de rodilla como segunda etapa.** Con el control, la rodilla pasa casi la mitad del tiempo sobre su par cómodo y se va a calentar en una carrera larga. La biela ×1,4 la baja a ~28 % sin perder velocidad. Conviene construirla si en las pruebas reales la rodilla se calienta o se apaga por temperatura. El resorte casi no hace falta: el optimizador lo elige muy suave.
4. **El STS3250 en rodilla no parece necesario por ahora.** La biela da un efecto parecido (+40 % de par) por mucho menos dinero.

Siguiente paso sugerido en simulación: repetir la variante 1 con la velocidad del cuerpo estimada (IMU + cinemática, con ruido y 20 ms de retardo) en vez de la exacta, para saber si la mejora sobrevive en el robot real.

---

## 5. Cómo sería el mecanismo de rodilla (variante 1 + 3)

> Animación: `simulacion/marcha/mecanismo_rodilla_1y3.mp4` (archivos del proyecto), movida con el ángulo y los pares de rodilla registrados en la simulación. Es un esquema: el modelo 3D de MuJoCo no dibuja los engranajes, aplica su efecto como par.

**Transmisión ×1,4 con dos engranajes rectos** (supuesto de diseño, sin CAD todavía):
- Piñón de 20 dientes en el servo y rueda de 28 dientes fija a la tibia, módulo 1 (diámetros primitivos 20 y 28 mm, distancia entre ejes 24 mm).
- El servo sube al muslo, 24 mm por encima del eje de rodilla. La rodilla necesita su propio eje con dos rodamientos pequeños (por ejemplo 3 × 10 × 4 mm).
- El servo gira 1,4 veces lo que gira la rodilla: la rodilla a 150° pide 210° al servo, dentro de su vuelta completa. Hay que multiplicar por 1,4 los ángulos que se le mandan y ajustar sus límites.
- Se eligen engranajes (o una correa GT2 de 20 y 28 dientes) y no una biela de cuatro barras porque la simulación supuso una relación **constante**. Una biela cambia la relación con el ángulo.
- Lo delicado es el juego entre dientes: conviene comprar engranajes de POM o metal de módulo 1 en vez de imprimirlos, y ajustar bien la distancia entre ejes.

**Resorte** (lo que eligió el optimizador: 0,29 N·m/rad, empieza a actuar a los 13° de flexión):
- Un resorte de extensión de ~2 N/mm tirando de un cable que se enrolla en una polea de 12 mm de radio en la rodilla da esa rigidez (rigidez de giro = rigidez del resorte × radio²).
- Con la rodilla a 75° el resorte tira ~26 N, se estira ~13 mm y aporta ~0,3 N·m. Un poco de holgura en el cable hace que no actúe por debajo de 13°.
- Aporta poco frente al servo (que llega a ~3,6 N·m en los picos), pero es constante durante el apoyo y le quita carga continua a la rodilla.

**Costo estimado** (sin cotizar): engranajes, rodamientos, eje y resorte, unos 10 USD por rodilla.

**Lo que se pierde:** la velocidad máxima de giro de la rodilla baja de 5,2 a 3,7 rad/s en el modelo. La simulación ya incluye esa pérdida.

---

## 6. Corregir la desviación (variante 1 + 3)

> Pedido de Danna del 22-dic-2026, tras ver los videos: corregir las desviaciones; las 3 caídas de 30 no preocupan tanto.

![Trayectorias vistas desde arriba antes y después del control de rumbo](11-trayectorias-rumbo.png)

**Figura.** Trayectoria del centro de masa vista desde arriba, respecto al punto de salida, en los mismos 30 adoquines suaves nuevos (7 s, ~1,75 m cada una). a) Variante 1 + 3 tal como estaba. b) La misma marcha con la suela con fricción de giro, control de rumbo y regreso a la línea. En rojo, corridas con caída hasta el momento de caer.

### 6.1 Qué causaba el giro
- **El pie de apoyo giraba sobre el suelo:** con el pie cargado, su giro vertical promedio era de ~30 °/s en plano y ~60 °/s en adoquín, y el rumbo del cuerpo se balanceaba ±12–15° en cada paso.
- **El modelo no tenía fricción de giro en la suela.** MuJoCo, con su contacto por defecto, no resiste el giro del pie sobre su propio eje vertical; una suela real de TPU sí lo hace. Se agregó con `torsion_pie` en `modelos.py` (0,02 m: el par máximo de giro es 0,02 × la carga vertical, lo esperable para la zona plana de la suela P2 con fricción 0,9). Solo con eso, el balanceo bajó a ±3,7° y el giro medio al final de 10,5° a 6,5°.
- **Esto también cambia otros resultados:** sin ningún control, la variante 1 + 3 pasa de 3/30 a 1/30 caídas con la suela nueva. **Desde ahora conviene simular siempre con `torsion_pie`**; los números de los informes 09 y 10 son sin ella.

### 6.2 Qué se agregó al control
- **Control de rumbo:** el rumbo se mide con la IMU (en el robot, integrando el giróscopo) y se filtra con la media de una zancada. Cada pie aterriza girado con la cadera yaw hasta ±8° hacia el lado que corrige, y ese giro se deshace durante el apoyo, así que el cuerpo gira sobre el pie.
- **Regreso a la línea:** mantener el rumbo no basta, porque el robot también se corre de lado. El rumbo deseado apunta de vuelta a la línea de salida según el desvío lateral estimado (integrando la velocidad lateral, la misma que ya usa la pisada por punto de captura), hasta ±15°.
- Se probó también alargar el paso de un lado más que del otro (como un vehículo de dos ruedas). Gira poco y no siempre hacia el mismo lado, así que se descartó.

### 6.3 Resultados (30 adoquines suaves nuevos, 7 s)
| Configuración | Caídas | v media | Rumbo al final (media / máx.) | Desvío lateral (media / máx.) |
|---|---|---|---|---|
| 1 + 3 como estaba | 3/30 | 0,30 | 10,5° / 27° | 20 cm / 67 cm |
| + suela con fricción de giro | 1/30 | 0,29 | 6,5° / 14° | 16 cm / 45 cm |
| + control de rumbo | 2/30 | 0,29 | 3,2° / 8° | 19 cm / 55 cm |
| **+ rumbo y regreso a la línea (elegida)** | **1/30** | **0,29** | 9,3° / 22° | **7 cm / 34 cm** |
| + regreso a la línea más fuerte (k_y 4, kp 1,5) | 4/30 | 0,28 | 12,7° / 28° | 5 cm / 11 cm |

- Con el regreso a la línea, el rumbo al final ya no es cero a propósito: el robot apunta un poco hacia la línea para volver a ella.
- La versión más fuerte mantiene la línea mejor (ninguna corrida se sale más de 11 cm), pero se cae más y va algo más lenta. Queda como opción si la pista exige carriles estrechos.
- Evaluación completa (`eval_K4_P2_control_rodilla_rumbo_suave.json`): 1/30 caídas, 0,289 m/s de media (mínima 0,258), 0,295 m/s en plano, rodilla sobre su par nominal el 28 % del tiempo (igual que antes) y aguanta empujones de 3 N de frente y 4 N de lado.
- Las corridas de 15 s se caen todas a los ~3,7 m porque el terreno simulado mide 4 m y el robot llega al borde. No son caídas reales; para carreras más largas hay que generar terrenos más largos.

### 6.4 Lo que falta para el robot real
- **El desvío lateral se estima integrando la velocidad** (IMU + cinemática de las piernas). En simulación esa velocidad es exacta; en el robot se acumula error, así que en distancias largas se irá abriendo. Para mantener el carril en una carrera larga hará falta una referencia externa: una cámara que vea las líneas del carril, o una línea pintada y un sensor que la siga.
- **El rumbo se integra con el giróscopo**, que deriva unos grados por minuto. Para una carrera de menos de un minuto alcanza; si es más larga, conviene un magnetómetro o la misma cámara.
