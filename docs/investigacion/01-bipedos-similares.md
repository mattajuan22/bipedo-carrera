# 01 — Bípedos pequeños similares: qué existe y qué aprendemos

*Investigación para el mini bípedo teleoperado (30–50 cm, impreso en 3D, < ~850 USD con envío e impuestos a Colombia), que debe caminar 50–100 m sobre adoquín de ladrillo sin caerse y levantarse solo desde cualquier posición.*

Fecha: 2026-12-17. Convenciones: **N/D** = dato no encontrado en las páginas que abrí; **(no verificado)** = lo creo probable pero no lo confirmé en una fuente abierta. No inventé cifras; si una celda está vacía es porque no la encontré.

> Nota de método: el presupuesto de descargas web de la sesión se agotó a mitad del trabajo. Por eso algunos robots (PLEN2, Bioloid, ROBOTIS MINI con cifras, Unitree QMini, BirdBot en detalle, reglas del sprint de HuroCup) quedaron con menos datos de los que me hubiera gustado. Lo marco en cada ficha.

---

## 1. Tabla comparativa rápida

| Robot | Altura | Masa | DoF (piernas) | Actuadores | Control | ¿Se levanta solo? | Costo aprox. |
|---|---|---|---|---|---|---|---|
| Open Duck Mini v2 | ~42 cm (piernas extendidas) | N/D | N/D (estilo BDX: ~5/pierna + cuello, no verificado) | Servos de bus serial (modelo exacto no confirmado; v1 usaba Dynamixel XC330-M288-T) | RL (Isaac Gym/AWD → MuJoCo Playground), imitación de movimiento de referencia | Hay trabajo en una política de "pararse", sin detalle | Meta BOM < 400 USD |
| Microduck (derivado comercial) | 25 cm | N/D | N/D (15 motores) | N/D | RL con mjlab/MuJoCo Warp, PPO a 50 Hz, ONNX | N/D | 399 USD preventa (sin impuestos/envío) |
| Disney BDX (paper) | 0,66 m | 15,4 kg | 5 por pierna + 4 cuello/cabeza | Módulos comerciales cuasi-directos: 34 N·m (cadera, rodilla), 24 N·m (rotación cadera, tobillo) | RL PPO en Isaac Gym, varias políticas (pararse, caminar, animaciones) | No descrito (los episodios terminan al tocar el suelo con torso/cabeza) | N/D |
| ToddlerBot (Stanford) | 0,56 m | 3,4 kg | 30 DoF: 6/pierna, 7/brazo, 2 cintura, 2 cuello | Dynamixel XC330 (1,0 N·m), XC430 (1,9), XM430-W210 (3,0), 2XC430 (1,8), 2XL430 (1,5) | RL PPO (MuJoCo) para caminar; keyframes para acrobacias | No descrito en lo que leí | < 6.000 USD (≈90 % motores + cómputo) |
| Berkeley Humanoid Lite | 0,8 m | 16 kg | N/D en lo leído (22 actuadores) | BLDC de dron + cicloidal impreso (PLA): 6512 ≈188 USD c/u, 5010 ≈136 USD c/u | RL PPO Isaac Gym, 25 Hz en mini-PC Intel N95 | N/D | BOM 4.312 USD (EE. UU.) / 3.236 USD (China) |
| MEVITA (U. Tokio) | N/D (pierna ~0,32 m por eslabón) | 19,8 kg | 5 por pierna (sin roll de tobillo) | T-MOTOR AK10-9 y AK70-10 | RL IsaacGym/LeggedGym → MuJoCo → real | No discutido | N/D |
| ROBOTIS OP3 | 51 cm | 3,2–3,5 kg | 20 DoF total (6/pierna) | Dynamixel XM430-W350-R | Clásico (caminata paramétrica/ZMP) | Sí, por movimientos pregrabados (no verificado en fuente abierta) | N/D en lo leído |
| ROBOTIS MINI | N/D | N/D | N/D | Dynamixel XL-320 | Movimientos pregrabados | Sí: botón "Stand Up" ejecuta el Motion #2 | N/D |
| Kondo KHR-3HV | 40 cm | ~1,5 kg | 17 servos activos | KRS-2555HV: 14 kgf·cm a 11,1 V | Movimientos pregrabados (RCB-4HV) | El rediseño facilita levantarse (rodilla que pliega mejor) | ~1.800 USD (dato de 2012) |
| Poppy Humanoid | N/D | N/D | 25 Dynamixel | Dynamixel (modelos no confirmados en lo leído) | Investigación; caminata asistida | N/D | 8.000–9.000 USD (~60 % actuadores) |
| Bolt (ODRI) | cadera a 28–40 cm | 1,34 kg | 3 por pierna + tobillo pasivo | BLDC ODRI (mismos de Solo) | RL con restricciones (CaT), IsaacLab | N/D | N/D |
| Zeroth Bot (K-Scale) | N/D | N/D | N/D | Feetech (modelo no confirmado) | RL acelerado por GPU + SysID | N/D | BOM "desde 350 USD" |
| Wolfgang (Bit-Bots, RoboCup) | 82,5 cm | 7,1 kg | 20 DoF | 12× MX-106 (piernas), 2× XH540-W270 (rodillas), 8× MX-64 | Clásico/ROS | "Sobrevive caídas y se recupera solo" | N/D |
| NUgus (NUbots, RoboCup) | N/D | N/D | ~18 servos | MX-106, XH540-W270, MX-64AR | Clásico/ROS | N/D | N/D |
| Sigmaban (Rhoban) | 70 cm | 7,5 kg | N/D | MX-106 y MX-64 | Clásico; levantarse con RL (FRASA) | Sí: boca abajo ~2,1 s, boca arriba ~2,7 s | N/D |
| AGILOped (U. Bonn) | 110 cm | 14,5 kg | 10 actuadores (4/pierna + 1/brazo), tobillo pasivo | MyActuator RMD X6-40 (18 N·m nominal, 40 pico) | CPG + impedancia | Sí: cae sobre una mochila elástica y se levanta | 6.380 USD base |
| Sony EVAL-03 | ~24 cm | 1,73 kg | 12 activos en piernas (27 total) | Micromotores con reducción alta (sin sensor de torque) | RL PPO (Legged Gym), IMU en cada pie | N/D | No comercial |
| Booster K1 | 95 cm | 19,5 kg | 22 (6/pierna) | Propios | Pila propia (RL) | Sí (incluido en su pila) | ~12.900 GBP |
| Unitree R1 | 1,21 m | ~25 kg | 6/pierna, 5/brazo, 2 cintura | Propios | RL | N/D en lo leído | Desde 5.900 USD |

---

## 2. Fichas por robot

### 2.1 Open Duck Mini (v1/v2) y Microduck — *el referente más cercano en tamaño y costo*
- **Qué es:** réplica abierta, en miniatura, de los droides BDX de Disney. Repo: github.com/apirrone/Open_Duck_Mini.
- **Altura:** ~35 cm (v1) y ~42 cm (v2), con piernas extendidas (las dos cifras salen de páginas distintas, ambas del proyecto). **Masa:** N/D.
- **Actuadores:** la versión documentada en el índice del repo usaba Dynamixel **XC330-M288-T** en las piernas (cambiaron desde XL330 "por más potencia"). Hackaday describe la v2 con "servos de hobby bastante comunes". Que la v2 use Feetech STS3215 lo creo probable, pero **no lo pude confirmar** en las páginas abiertas.
- **Cómputo:** Raspberry Pi Zero 2W; IMU BNO055 (según Hackaday).
- **Control:** RL con imitación de movimiento de referencia; primero Isaac Gym (AWD), con validación sim2sim en MuJoCo, y luego migración a **MuJoCo Playground**. Para identificar los actuadores usaron **BAM**, de Rhoban. Hay dos políticas de caminata publicadas en ONNX. Hackaday dice que aguanta empujones.
- **Levantarse:** el índice del repo menciona una política aparte "para pararse" que resiste perturbaciones. No encontré evidencia de que se levante desde el suelo.
- **Costo:** meta de BOM < 400 USD (v2). Microduck, la versión comercial de 25 cm con 15 motores y RK3566, se vende en preventa a 399 USD sin envío ni impuestos.
- **Lección:** demuestra que un bípedo de ~40 cm con servos de bus serial, una Pi Zero y RL puede caminar con robustez razonable **en interiores**. No vi pruebas en exteriores ni sobre adoquín.

### 2.2 Disney BDX ("Design and Control of a Bipedal Robotic Character", 2025)
- 0,66 m, 15,4 kg. Cada pierna pesa 3,6 kg.
- **5 DoF por pierna, sin roll de tobillo.** La **suela es redondeada** para dar un "roll pasivo" al tobillo y está **moldeada con espuma de uretano** para amortiguar impactos. Esta idea es directamente transferible a nuestro robot.
- Actuadores cuasi-directos de 34 y 24 N·m, cabeza con 4,8 N·m. Las rodillas doblan hacia atrás (morfología tipo ave).
- **Control:** varias políticas PPO en Isaac Gym (pararse perpetuo, caminata periódica, episodios de animación). Un motor de animación mezcla capas (fondo, disparadas, joystick) y produce los comandos. Hay aleatorización de dominio en actuadores, masa, fricción, ruido y empujones, y aleatorización de terreno para caminar. Corre a 50 Hz con PD; el puente microcontrolador funciona a 600 Hz.
- **Teleoperación:** radio redundante WiFi + LoRa. Es un buen patrón para nuestro control remoto.
- **Caídas:** el episodio termina si la cabeza o el torso tocan el suelo; en lo que leí no se describe cómo se recupera.

### 2.3 ToddlerBot (Stanford, 2025)
- 0,56 m, 3,4 kg, 30 DoF: 6 por pierna, 7 por brazo, **2 en la cintura** y 2 en el cuello. Todo impreso en 3D con motores Dynamixel.
- **Torques por articulación (datos clave para dimensionar):** XM430-W210 (3,0 N·m) en rodilla y pitch de tobillo; 2XC430 (1,8 N·m) en roll y pitch de cadera; XC330 (1,0 N·m) en yaw de cadera. Su propio análisis estima que **correr y subir pendientes exige ~2,35 N·m en rodilla, ~2,66 N·m en pitch de tobillo y ~1,77 N·m en pitch de cadera**, para un robot de 3,4 kg.
- **Rodilla con mecanismo de paralelogramo**, para subir el motor y bajar la inercia de la pierna.
- **Durabilidad (dato honesto y valioso):** "aguanta hasta 7 caídas antes de romperse". La reparación toma ~21 min de impresión y ~14 min de ensamble. El récord sin caerse fue de 19 min; después, **el calentamiento de los motores lo sacó de la distribución de entrenamiento y empezó a caerse más**. Reportan haber resuelto problemas de sobrecalentamiento y de durabilidad de eslabones.
- Cómputo Jetson Orin NX. Costo < 6.000 USD.
- Levantarse: no lo encontré en las secciones que leí.

### 2.4 Berkeley Humanoid Lite (2025)
- 0,8 m, 16 kg. **Actuadores propios:** motor BLDC de dron + ESC B-G431B + encoder AS5600 + **reductor cicloidal impreso en PLA**. El 6512 cuesta ≈188 USD (EE. UU.) o ≈157 USD (China); el 5010, ≈136/94 USD.
- Prueba de 60 h del reductor: el desgaste fue aceptable y el backlash máximo de 0,0229 rad. **Los cicloidales se imprimen mejor que los planetarios** a la resolución de una impresora de escritorio.
- RL PPO en Isaac Gym con transferencia directa (zero-shot). Corre a 25 Hz en un mini-PC Intel N95 y la caminata usa solo ~30 % del límite de torque.
- **Para nosotros:** incluso a precio China, 10–12 de estos actuadores (≥ 940 USD) superan el presupuesto. Sirve como referencia de "actuador DIY" si en el futuro hiciera falta más torque, no para la versión 1.

### 2.5 MEVITA (U. Tokio, 2025)
- 19,8 kg, 5 DoF por pierna (Y-R-P en cadera, rodilla P, tobillo P; **sin roll de tobillo**). Motores T-MOTOR AK.
- Estructura de **lámina metálica soldada** pedida por e-commerce (MISUMI meviy), con 18 piezas únicas. La suela y los topes articulares son de **TPU impreso**.
- RL en IsaacGym/LeggedGym, validado en MuJoCo, con aleatorización de masa, inercia, CdM, fricción y **latencia**.
- **Terrenos probados con éxito:** suelo irregular interior, pasto, tierra, **baldosas de concreto** y pendiente suave.
- **Limitaciones reportadas:** quieto es **menos estable que caminando**; **los pies se enganchan en el suelo al moverse de lado**; el seguimiento de velocidad lineal es peor en el robot real que en simulación.

### 2.6 ROBOTIS OP3 / ROBOTIS MINI
- **OP3:** 51 cm, 3,2–3,5 kg, 20 DoF, 20× XM430-W350-R. Cómputo Intel NUC (algunos equipos usan Jetson Nano) y OpenCR (Cortex-M7). Batería 3S 1800 mAh. Un equipo de RoboCup 2026 (Blenders FC) reporta **7,14 cm/s** de caminata, muy lento.
- **MINI:** servos XL-320, controlador OpenCM9.04 y Bluetooth. El botón "Stand Up" ejecuta un movimiento pregrabado editable (Motion #2). Altura, masa y precio: N/D (no pude abrir las fichas de tienda).
- **Lección:** el OP3 es la "plantilla clásica" de 50 cm y 6 DoF por pierna con servos de ~3–4 N·m. Funciona, pero con caminata clásica es lento. La masa y la escala son parecidas a las de ToddlerBot.

### 2.7 Kondo KHR-3HV (hobby)
- 40 cm, ~1,5 kg, 17 servos KRS-2555HV (14 kgf·cm ≈ 1,37 N·m a 11,1 V; 0,14 s/60°). Controlador RCB-4HV.
- Según la reseña, su rediseño buscó **facilitar levantarse tras una caída** con un pliegue de rodilla más suave, y una **suela rediseñada** para estabilidad.
- **Lección:** con ~1,4 N·m por articulación y 1,5 kg, los robots tipo KHR/Bioloid se levantan con rutinas pregrabadas desde boca arriba y boca abajo. Que la masa sea baja hace fácil levantarse. **No encontré datos de Bioloid ni de PLEN2** porque no pude abrir sus páginas.

### 2.8 Poppy Humanoid
- 25 Dynamixel, impreso en 3D, Raspberry Pi 3/4. Cuesta 8.000–9.000 USD (~60 % en actuadores).
- Conocido por su torso multiarticulado y su muslo inclinado bioinspirado. Esto **no lo confirmé** en la página abierta.
- **Lección:** el costo lo dominan los actuadores; con Dynamixel no hay forma de entrar en 850 USD.

### 2.9 Bolt (ODRI)
- 1,34 kg, **solo 3 DoF por pierna** + tobillo pasivo con contacto en línea; en el paper de RL se describe como pie puntual. Sin brazos.
- RL con restricciones (Constraints as Terminations) en IsaacLab; la política corre fuera del robot (cableado) a 50 Hz.
- **Lección fuerte:** "sin modelar la fricción articular, el robot **colapsa inmediatamente** al desplegarse". La fricción y el retardo de los actuadores fueron los factores críticos de sim2real. Y como pie puntual + sin brazos = equilibrio difícil, **no es la morfología para nuestro objetivo de estabilidad**.

### 2.10 Zeroth Bot (K-Scale)
- Impreso en 3D, servos Feetech (modelo no confirmado), BOM "desde 350 USD". RL acelerado por GPU con modelos MJCF/URDF y **actuadores calibrados por SysID**. Estaba en beta pública con meta de v1.0 a mediados de 2025.
- Altura, masa y DoF: N/D en lo leído. K-Scale como empresa: no verifiqué su estado actual.

### 2.11 RoboCup Humanoid KidSize: Wolfgang (Bit-Bots), NUgus (NUbots), Sigmaban (Rhoban)
- **Wolfgang:** 82,5 cm, 7,1 kg, 20 DoF; 12× MX-106 en piernas y **XH540-W270 en las rodillas** (la articulación más cargada recibe el servo más fuerte). Materiales: aluminio en las uniones, **CFRP en piernas y brazos**, PLA en cabeza, pies y separadores, y **Ninjaflex (TPU) en bumpers y articulaciones flexibles de hombro y cabeza**. Pies de PLA **con sensores de presión**. Camina a 0,35 m/s. Se describe como un robot que "sobrevive caídas y se recupera automáticamente".
- **NUgus:** MX-106 + XH540 en piernas y MX-64AR en brazos y cuello. Empezó impreso por FDM y **las piernas se rediseñaron en aluminio**: las piernas de Onyx se cambiaron por ángulos "L" de aluminio maquinado. **Pies con tacos de caucho cónicos o tacos de golf atornillables** para agarrar en pasto.
- **Sigmaban + FRASA:** 70 cm, 7,5 kg, MX-106/MX-64. **Levantarse con RL** (CrossQ/SAC en MuJoCo), controlando solo 5 DoF en el plano sagital con simetría espejo. Se entrena en **13–37 minutos**. Se levanta boca abajo en 2,1 s y boca arriba en 2,7 s, ~30–50 % más rápido que su rutina de keyframes. **El robot rueda solo a boca arriba o boca abajo**, así que no tratan la caída de lado como caso aparte.
- **Lección:** después de 10+ años de RoboCup, los equipos convergen en: servo más fuerte en la rodilla, bumpers blandos, pies con tacos o sensores y levantarse como rutina obligatoria.

### 2.12 FIRA HuroCup
- Las reglas de la **Maratón** (Pro/U19) son el benchmark existente más parecido a nuestro reto: **KidSize recorre 421,95 m al aire libre**, sobre "pavimento irregular" y "charcos", con desniveles < 20 mm. El manipulador **no puede tocar el robot**; reparar cuesta penalización. Menos de 30 m da 0 puntos. Límite de 1 h.
- No pude abrir las reglas del Sprint ni las generales (tamaño), así que sus cifras quedan N/D.
- **Siguiente paso recomendado:** buscar los Team Description Papers de equipos de maratón HuroCup, que resolvieron "exteriores + desnivel < 2 cm" con robots de ~50 cm.

### 2.13 Sony EVAL-03 — *el mejor dato sobre robots MUY pequeños en terreno irregular*
- ~24 cm, 1,73 kg, 12 DoF activos en piernas, micromotores con reducción alta (backlash + fricción) y **sin sensores de torque**.
- RL PPO (Legged Gym) en esquema maestro-alumno, con historial de 1 s y aumentación por simetría.
- **Pone una IMU en cada pie.** Con IMUs en los pies, en lámina de uretano irregular el éxito pasa de 0 a 0,8; en bajadas de 10–20 mm, de casi siempre fallar a 1,0; en giros rápidos, solo esa política mantuvo el equilibrio.
- **Límite revelador:** **ninguna política pudo subir un escalón de 5 mm**. A escala pequeña, un borde de adoquín es un "muro".
- Usan PD de alta ganancia con filtro pasa-bajos en las acciones y proponen control compliante como siguiente paso.

### 2.14 Referentes más grandes (para ideas, no para copiar)
- **AGILOped (Bonn):** 110 cm, 14,5 kg. Usa **solo 4 actuadores por pierna**: las piernas son serial-paralelas tipo pantógrafo y mantienen el pie paralelo al suelo con un **tobillo pasivo**; brazos de 1 DoF. **Estrategia de caída:** al detectar la caída, lleva los brazos atrás, **baja la rigidez de impedancia y cae sobre una mochila elástica (batería)**. Luego recoge las piernas, empuja y se levanta. Cuesta 6.380 USD.
- **Booster K1** (95 cm, 19,5 kg, 0,4–1,0 m/s, ~12.900 GBP) y **Unitree R1** (1,21 m, ~25 kg, 2 DoF en cintura, desde 5.900 USD): muestran que la industria pone **cintura de 2 DoF** y que levantarse viene "de fábrica". Están fuera de presupuesto por un orden de magnitud.
- **BirdBot (Max Planck):** pierna tipo ave con **un solo tendón-resorte que cruza varias articulaciones**, un motor de cadera y uno para flexionar la pierna en vuelo; **ningún motor extiende la pierna**. Según el artículo, es >4× más eficiente que robots de servo de su clase. No verifiqué si camina libre o restringido lateralmente; creo que es un prototipo de laboratorio.

### 2.15 Aprender a levantarse (además de FRASA)
- **HumanUP (Unitree G1, 2025):** RL en dos etapas. Primero "descubre" un movimiento con recompensa dispersa y malla simplificada, aunque sale demasiado rápido para desplegarlo. Después entrena una política que sigue ese movimiento **8× más lento**, con penalizaciones de suavidad y torque, posturas iniciales aleatorias y terrenos aleatorios. **Boca abajo lo resuelve rodando primero a boca arriba.** Éxito en simulación: ~92–95 %.

---

## 3. Lecciones para nuestro robot

1. **El torque necesario a nuestra escala ya está medido.** ToddlerBot (3,4 kg, 56 cm) estimó ~2,4 N·m en rodilla y ~2,7 N·m en pitch de tobillo para correr o subir pendiente. Si nuestro robot pesa 2–3 kg, los servos de bus serial de ~2,5–3 N·m (clase "30 kg·cm") en **rodilla y pitch de tobillo** bastan con margen; las demás articulaciones pueden ir con servos menores. Es mejor gastar en esas 4 posiciones que repartir el presupuesto parejo, como hacen Wolfgang y NUgus con un servo más fuerte en la rodilla.
2. **La temperatura de los servos cambia el comportamiento.** ToddlerBot empezó a caerse más después de ~19 min porque los motores calientes ya no se parecían a la simulación. Para 100 m a ritmo lento son pocos minutos, pero conviene (a) dimensionar con margen de torque, (b) dar la temperatura y el voltaje como observación o aleatorizar la "debilidad" del actuador en simulación, y (c) planear pausas.
3. **Hay que diseñar cómo se rompe el robot, no solo que no se rompa.** ToddlerBot se rompe en ~7 caídas. Wolfgang usa bumpers de TPU, MEVITA topes de TPU y AGILOped cae sobre una mochila elástica. Para nosotros: carcasa exterior de TPU en hombros, espalda, pecho y rodillas, y piezas "fusible" baratas en los eslabones que pegan primero.
4. **La forma del torso puede eliminar la caída de lado.** Sigmaban no necesita rutina de costado porque rueda solo a boca arriba o boca abajo. Con un torso de laterales redondeados o en "cuña" y una mochila/batería saliente en la espalda, el robot queda inestable de lado y basta con **2 rutinas de levantarse (boca abajo y boca arriba)** más un "rodar". HumanUP hace lo mismo: rueda a boca arriba y luego se levanta.
5. **Levantarse con RL es barato de entrenar si se reduce el problema.** FRASA entrena en 13–37 minutos controlando 5 DoF sagitales con simetría. Es razonable empezar con keyframes (como KHR, ROBOTIS MINI y Rhoban) y pasar a RL solo si hace falta. Esto también responde la pregunta de GPU: este tipo de entrenamiento cabe en un portátil con GPU NVIDIA o en Colab.
6. **Bajar la rigidez al caer** (AGILOped) protege engranajes y piezas impresas. Con servos de bus se logra bajando el límite de torque o la ganancia al detectar la caída con la IMU. Es casi gratis y protege los servos, que son lo más caro.
7. **Una IMU en cada pie** (EVAL-03) mejora mucho el desempeño en terreno blando o irregular y en bajadas de 1–2 cm, justo lo que trae el adoquín. Una IMU MEMS cuesta unos pocos dólares, así que es de las mejores relaciones costo/beneficio. Los sensores de presión en el pie (Wolfgang) son la alternativa clásica.
8. **A escala pequeña el adoquín es relativamente enorme.** EVAL-03 (24 cm) no pudo subir 5 mm. Hay que pensar en altura de paso (clearance) y largo de pierna desde el inicio: apuntar al extremo alto de 40–50 cm, levantar el pie de forma deliberada y usar pies sin bordes afilados que se enganchen. MEVITA reporta pies que se enganchan al moverse de lado.
9. **Sin modelar fricción, backlash y latencia, la política no transfiere.** Bolt "colapsa inmediatamente" sin fricción modelada. Open Duck identifica los servos con BAM, Zeroth hace SysID y EVAL-03 aleatoriza ganancias PD y offsets de sensores. Presupuestar desde el día 1 un banco de identificación del servo (péndulo + logging) es más importante que elegir el simulador.
10. **Suela redondeada y blanda en vez de roll de tobillo.** BDX elimina el roll de tobillo con una suela curva de espuma de uretano; MEVITA camina sin roll de tobillo en pasto, tierra y baldosa. Una suela compliant de TPU o caucho con curvatura lateral **ahorra 2 servos** y amortigua.
11. **El cómputo no es el cuello de botella.** Open Duck corre su política en una Raspberry Pi Zero 2W. Políticas pequeñas a 25–50 Hz son la norma. El dinero va a los actuadores (60–90 % del costo en Poppy y ToddlerBot).
12. **Quieto puede ser menos estable que caminando** (MEVITA). En teleoperación conviene una política de "pararse" robusta o pisar en el sitio cuando el operador suelta el joystick, como hace BDX con su política perpetua de pararse.
13. **Ya existe un benchmark parecido:** la Maratón de HuroCup pide 422 m al aire libre en pavimento irregular (< 20 mm), sin tocar el robot. Los papers de esos equipos son la siguiente fuente a minar.

---

## 4. Diseños alternativos que vale la pena considerar

| Idea | Visto en | A favor | En contra / riesgo |
|---|---|---|---|
| **Pierna de 5 DoF sin roll de tobillo + suela curva compliant** | Disney BDX, MEVITA, Open Duck | Ahorra 2 servos (dinero que puede ir a mejores servos de rodilla), menos masa en el pie, menos cables | El control lateral depende de la cadera; más difícil en adoquín con inclinación lateral; hay que validarlo en simulación con terreno rugoso |
| **Pierna tipo pantógrafo / paralela (4 actuadores, pie siempre paralelo)** | AGILOped, NimbRo-OP2 | Pie paralelo "gratis", menos actuadores, motores más arriba (menor inercia) | Más piezas mecánicas, holguras de los eslabones impresos y rango articular limitado para levantarse |
| **Rodilla por eslabón/paralelogramo con el motor arriba** | ToddlerBot | Baja la inercia de la pierna, lo que permite un swing más rápido y paso más alto | Holguras en los pivotes impresos; usar rodamientos o bujes |
| **Rodilla invertida (digitígrada, "tipo pato/ave")** | BDX, Open Duck, BirdBot | El robot puede "sentarse" sobre los talones, lo que podría ayudar a levantarse y a bajar el CdM; estética de personaje | Menos referencias de levantarse desde boca abajo con esta morfología; verificar en simulación |
| **Tendón-resorte multiarticular** | BirdBot | Eficiencia y absorción de impactos pasiva | Prototipo de investigación; complejo de afinar; no conozco ejemplos que se levanten solos |
| **Cintura de 1–2 DoF** | ToddlerBot, Unitree R1 | Ayuda mucho a rodar y levantarse, y a compensar el equilibrio | +1–2 servos y más masa arriba |
| **Brazos mínimos (1–2 DoF) solo para caer y levantarse** | AGILOped (1 DoF por brazo) | Los brazos son imprescindibles para empujarse desde boca abajo, pero no necesitan 5+ DoF | Hay que diseñar bien el largo del brazo para la palanca |
| **Mochila/batería como amortiguador y "patín" de rodar** | AGILOped | Protege y ayuda a la autoalineación (lección 4) | Sube el CdM si no se ubica bien |
| **Actuadores BLDC + cicloidal impreso DIY** | Berkeley Humanoid Lite | Más torque y robustez a impacto (backdrivable) | ≥ 94 USD por actuador: no cabe en 850 USD para 10–12 articulaciones; mucho trabajo de ingeniería; opción para una v2 |
| **Estructura híbrida: impresa + ángulos de aluminio en piernas** | NUgus, Wolfgang (CFRP) | Las piernas son lo que más sufre; el aluminio comercial es barato | Más peso; hay que verificar disponibilidad de perfiles en Colombia |
| **Pie puntual / mínimos DoF (3 por pierna)** | Bolt | Muy barato y liviano | **No recomendado:** inestable quieto, incompatible con "estabilidad > velocidad" |

**Recomendación preliminar (para discutir, no decisión):** evaluar en simulación dos candidatos lado a lado. **(A)** Morfología clásica tipo OP3/ToddlerBot de 6 DoF por pierna. **(B)** Tipo BDX/Open Duck de 5 DoF por pierna con suela curva y rodilla invertida. Ambos con cintura de 1 DoF, brazos de 2 DoF y torso con laterales redondeados y mochila. La comparación debe medir costo, éxito en terreno tipo adoquín y éxito al levantarse.

---

## 5. Incertidumbres explícitas
- Modelo exacto de servo de Open Duck Mini v2 y de Zeroth: no confirmado (posiblemente Feetech STS3215).
- Precio actual de servos Feetech/Dynamixel y costo de importarlos a Colombia: no investigado aquí (corresponde a otro documento).
- PLEN2, Bioloid y la altura y masa de ROBOTIS MINI: sin datos por el límite de descargas.
- Reglas de Sprint y generales de HuroCup: no abiertas.
- No encontré ningún robot pequeño documentado **específicamente en adoquín**. Lo más cercano: MEVITA en baldosa de concreto (robot grande), EVAL-03 en superficies irregulares de interior y la Maratón HuroCup en pavimento irregular.
- Velocidades de ToddlerBot, Open Duck, BDX y Bolt: no reportadas en las secciones que leí.

---

## Fuentes (solo páginas que abrí)
- Open Duck Mini — repo: https://github.com/apirrone/Open_Duck_Mini
- Open Duck Mini — índice ecosyste.ms (README anterior): https://awesome.ecosyste.ms/projects/github.com%2Fapirrone%2FOpen_Duck_Mini
- Hackaday, "Disney's Bipedal, BDX-Series Droid Gets The DIY Treatment": https://hackaday.com/2025/04/05/disneys-bipedal-bdx-series-droid-gets-the-diy-treatment
- OpenELAB, "Microduck vs Open Duck Mini": https://openelab.io/blogs/learn/microduck-vs-open-duck-mini
- Disney Research, "Design and Control of a Bipedal Robotic Character" (arXiv 2501.05204): https://arxiv.org/html/2501.05204v1
- ToddlerBot (arXiv 2502.00893v4): https://arxiv.org/html/2502.00893v4
- Berkeley Humanoid Lite (arXiv 2504.17249): https://arxiv.org/html/2504.17249v1
- MEVITA (arXiv 2508.17684): https://arxiv.org/html/2508.17684v1
- ROBOTIS OP3 e-Manual: https://emanual.robotis.com/docs/en/platform/op3/introduction/
- ROBOTIS MINI e-Manual: https://emanual.robotis.com/docs/en/edu/mini/
- Hoja de especificaciones RoboCup 2026, Blenders FC (OP3): https://hsl.robocup.org/wp-content/uploads/2026/03/small_Blenders_FC-specs-698052b2b0901.pdf
- Hoja de especificaciones RoboCup 2024, Bit-Bots (Wolfgang): https://humanoid.robocup.org/wp-content/uploads/2024-bitbots-specs.pdf
- RoboticGizmos, Wolfgang-OP: https://www.roboticgizmos.com/wolfgang-op/amp/
- NUbook, NUgus: https://nubook.netlify.app/system/hardware/nugus
- Hoja de especificaciones RoboCup 2026, NUbots/equipo australiano (Booster K1): https://hsl.robocup.org/wp-content/uploads/2026/03/mid_NUbots__joint_Australian_team_-specs-69a61c5ce317d.pdf
- FRASA, Rhoban/Sigmaban (arXiv 2410.08655): https://arxiv.org/html/2410.08655v2
- HumanUP, "Learning Getting-Up Policies for Real-World Humanoid Robots" (arXiv 2502.12152): https://arxiv.org/html/2502.12152v2
- AGILOped (arXiv 2509.09364): https://arxiv.org/pdf/2509.09364
- NimbRo-OP2(X) / igus humanoid (arXiv 2103.04675; abierto buscando Wolfgang-OP): https://arxiv.org/pdf/2103.04675.pdf
- Bolt — documentación ODRI: https://www.mintlify.com/open-dynamic-robot-initiative/open_robot_actuator_hardware/robot-platforms/biped-bolt
- Bolt — Constrained RL (arXiv 2508.02194): https://arxiv.org/html/2508.02194v1
- Zeroth Bot — repo: https://github.com/zeroth-robotics/zeroth-bot
- Poppy Humanoid — repo: https://www.github.com/poppy-project/poppy-humanoid
- Robaid, Kondo KHR-3HV: https://www.robaid.com/robotics/kondo-kagaku-khr-3hv-humanoid-kit-robot.htm
- Sony EVAL-03, "Learning Bipedal Locomotion on Gear-Driven Humanoid Robot Using Foot-Mounted IMUs" (arXiv 2504.00614): https://ar5iv.arxiv.org/html/2504.00614
- RobotShop, Booster K1 EDU: https://uk.robotshop.com/products/booster-robotics-k1-educational-humanoid-robot
- CNX Software, Unitree R1: https://www.cnx-software.com/2025/07/30/5900-unitree-r1-is-an-ultra-lightweight-customizable-humanoid-robot/
- Reglas HuroCup — Maratón (Google Doc publicado): https://docs.google.com/document/d/1mC2gLOjVYGabGnAS96kaOjltj17cigHKygP_nKmUC_M/pub
- ASME, "Bipedal Robot Mimics Bird's Gait" (BirdBot): https://www.asme.org/topics-resources/content/bipedal-robot-mimics-birds-gait
