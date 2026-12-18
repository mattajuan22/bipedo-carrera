# 04 — Actuadores, transmisión, estructura y electrónica: exploración abierta

> Fecha: 17-dic-2026. Objetivo: explorar ampliamente antes de cerrar el diseño. Robot: bípedo teleoperado de 30–50 cm, impreso en 3D (Prusa XL, Kobra X; también hay láser, CNC y torno), que camine rápido y robusto sobre adoquín y se levante solo. **Estabilidad > velocidad.**
>
> **Convenciones**
> - **[F]** = dato tomado de una fuente abierta (ver Fuentes al final).
> - **[E]** = estimación propia (cálculo o criterio de ingeniería). No es un precio cotizado.
> - **[V]** = por verificar (no logré abrir una fuente que lo confirme).
> - Tasa de cambio: TRM del 14-dic-2026 = **3.507,07 COP/USD** [F]. Para los cálculos uso **3.500 COP/USD**. Con esa tasa, 3,5 M COP ≈ **1.000 USD**, no 850. Aun así **diseño con un techo de ~850 USD** para dejar ~15 % de colchón para repuestos, cambios de la TRM y sorpresas en aduana.
> - Conversión: 1 kg·cm ≈ 0,098 N·m.

---

## 0. Resumen

1. **El cuello de botella es la rodilla**, sobre todo al agacharse y al levantarse. Un STS3215 de 12 V tiene 30 kg·cm (2,94 N·m) de torque de bloqueo, pero solo **10 kg·cm (0,98 N·m) nominales** [F]. Para un robot de ~2,5 kg [E] en cuclillas, la rodilla necesita del orden de 1–2 N·m [E]. Hay tres salidas: un servo más grande en la rodilla, una reducción extra con varillaje o correa, o un **resorte en paralelo**. Las tres son baratas comparadas con el motor BLDC.
2. **Los servos de bus (Feetech STS/Waveshare ST) son la base más realista** para el presupuesto: entre 17 y 22 USD cada uno [F], encoder magnético de 12 bits, y reportan posición, velocidad, carga, corriente y temperatura [F]. Open Duck Mini, el proyecto abierto más parecido a lo que queremos (~40 cm), usa 14 STS3215 con una Raspberry Pi Zero 2 W [F].
3. **El cuasi-accionamiento directo (QDD) con BLDC e impresión 3D funciona** (Berkeley Humanoid Lite) **pero no cabe en el presupuesto** para 12 articulaciones. El BOM reportado es de 94–188 USD por actuador [F]. Además exige mucho más desarrollo (FOC, CAN, calibración). Lo dejo como opción híbrida o de investigación.
4. **Importación**: en 2026 la exclusión de IVA para tráfico postal y envíos urgentes solo aplica a bienes de **≤ 50 USD**. El arancel 0 % sigue para envíos de **≤ 200 USD FOB** [F]. En la práctica: **hay que presupuestar 19 % de IVA sobre casi todo lo importado** y mantener cada paquete por debajo de 200 USD FOB para no pagar el 10 % de arancel.

---

## 1. Actuadores

### 1.1 Tabla comparativa

| Actuador | Torque de bloqueo | Torque nominal | Velocidad sin carga | Masa | Retroalimentación | Precio visto | Notas |
|---|---|---|---|---|---|---|---|
| **Feetech STS3215 / Waveshare ST3215 (12 V)** | 30 kg·cm ≈ 2,94 N·m @12 V [F] | 10 kg·cm ≈ 0,98 N·m [F] | 0,222 s/60° ≈ 45 rpm [F] | 55 g [F] | Posición (4096 pasos), velocidad, carga, voltaje, temperatura, corriente [F] | 16,99–21,99 USD (Waveshare) [F]; 27,25 € (OpenELAB, UE) [F] | Holgura ≤ 0,5° [F]; reducción 345:1 [F]; corriente de bloqueo 2,7 A [F]; rango 6–12,6 V [F] → **ideal con LiPo 3S** |
| **STS3215 7,4 V** | 19,5 kg·cm @7,4 V [F] | — | 0,192 s/60° ≈ 52 rpm [F] | ~55 g [E] | Igual [F] | Rango similar [V] | Es la versión de Open Duck Mini [F]. Pierde ~35 % de torque frente a la de 12 V |
| **Feetech STS3250** | 50 kg·cm ≈ 4,90 N·m @12 V [F] | 16 kg·cm ≈ 1,57 N·m [F] | 0,133 s/60° ≈ 75 rpm [F] | 74,5 g [F] | Igual que STS [F] | **103,95 €** (OpenELAB, UE) [F]; en AliExpress probablemente menos [V] | Mismo bus y protocolo que el STS3215 → se mezclan sin problema. Corriente de bloqueo 4,2 A [F]. Más rápido y fuerte, ideal para rodillas, pero caro en Europa |
| **Feetech HL-3625** | 25 kg·cm (nombre del producto) [F] | — | 0,192 s/60° ≈ 52 rpm @7,4 V [F] | 55 g [F] | Carga, posición, velocidad, voltaje, corriente, temperatura [F] | 39 USD (agotado) [F] | **Tiene modo de corriente constante (torque)** [F] → permite cumplimiento (*compliance*) real. Atractivo para tobillos y para amortiguar caídas |
| **Hiwonder HTD-45H** | 45 kg·cm ≈ 4,41 N·m @11,1 V [F] | — | 0,18 s/60° ≈ 56 rpm [F] | 64 g [F] | Voltaje, posición, temperatura [F] (no dice que reporte carga o corriente) | **24,99 USD** [F] | Mejor torque por dólar de la tabla. Rango 0–240° en modo servo [F]. Protocolo distinto al de Feetech [V] → requiere un segundo bus o adaptador |
| **Dynamixel XC330-T288** (solo para comparar) | 0,92 N·m @11,1 V [F] | — | 65 rpm [F] | 23 g [F] | Completa (Dynamixel Protocol 2.0) | **103,39 USD** (agotado) [F] | Excelente calidad (lo usa ToddlerBot [F]), pero 18 unidades costarían ~1.860 USD. Descartado |
| **DS3218 (PWM)** | 19 kg·cm @5 V / 21,5 @6,8 V [F] | — | 0,16 s/60° @5 V [F] | 60 g [F] | **Ninguna** | ~10 USD [V] | Banda muerta 3 µs [F]. Sin retroalimentación: el *sim-to-real* de RL queda "a ciegas" |
| **MG996R (PWM)** | ~9–11 kg·cm [V] | — | — | ~55 g [V] | Ninguna | ~3–5 USD [V] | Mucha holgura y jitter. No lo recomiendo para piernas |
| **QDD: BLDC + reductor cicloidal impreso (Berkeley Humanoid Lite)** | No aparece en el texto (solo en gráfica) | — | — | No reportada | Encoder AS5600 + corriente vía FOC [F] | **BOM 94 USD (China) / 136 USD (EE. UU.) para el 5010**; 157/188 USD para el 6512 [F] | Holgura máx. 0,0229 rad (~1,3°) [F]; eficiencia ~90 % [F]; driver B-G431B-ESC1 [F] (39,91 USD en DigiKey [F]); impreso en PLA [F] |
| **QDD: 5008 + cicloidal 19:1 (proyecto S. Ferro)** | > 12 N·m estático [F] | — | — | 454 g [F] | Depende del driver (ODrive) | < 60 USD sin driver [F] | Hubo que ajustar tolerancias y hacer rodaje (*break-in*) [F] |
| **QDD: T-Motor RI50 + planetario 7,5:1 (paper 2202.12395)** | 7,5 N·m (20 s) / 19,1 N·m (2 s) [F] | 4,4 N·m continuo [F] | 21 rad/s [F] | 482 g [F] | moteus (posición, velocidad, torque) [F] | < 200 USD por actuador; motor ~62 USD, moteus ~84 USD [F] | 57 h de prueba sin fallas [F] |
| **Motor de gimbal iPower GM5208-12** (base para un QDD barato) | No reportado | — | 456–504 rpm @20 V [F] | 195 g [F] | Requiere encoder | **35,11 USD** [F] | Resistencia 15,2 Ω [F] → poca corriente y poco torque por kg [E]. Es suave y barato, pero térmicamente débil |
| **Actuadores lineales** (husillo, tipo Actuonix) | — | — | — | — | — | — | No abrí fuentes. En general son lentos y caros para esta escala [E]. Útiles en un tobillo paralelo, pero no prioritarios |

### 1.2 Lectura crítica por familia

**a) Servos de bus Feetech/Waveshare (STS3215, STS3250)**
- **A favor:** son baratos. Todos van en un solo bus serie de 1 Mbps con cadena margarita (*daisy-chain*), con lo que el cableado es simple. Tienen encoder magnético absoluto (sin potenciómetro que se gaste) y telemetría de carga, corriente y temperatura [F]. Hay un ecosistema enorme gracias a SO-100/LeRobot y Open Duck Mini [F].
- **En contra:**
  - La reducción **345:1** [F] los hace **poco retroconducibles (*backdrivable*)**: en un golpe, el impacto lo absorben los engranajes. Esto es un riesgo de dientes rotos [E]. Mitigarlo con piezas fusibles, acoples flexibles y bajando el límite de torque o apagando el torque al detectar caída.
  - El torque nominal es un tercio del de bloqueo [F]. Si diseñamos con el de bloqueo, se recalientan.
  - El ancho de banda del bus limita la frecuencia de control. ToddlerBot (Dynamixel) reporta que la comunicación limita su agilidad [F]. Para 50 Hz con 18 servos alcanza en principio [E], pero hay que usar lectura y escritura sincronizadas (*sync read/write*).
- **Lecciones de Microduck/Open Duck** [F]: el torque de bloqueo es un límite de corta duración. Hay que **medir los transitorios de corriente sincronizados** (al levantarse, al golpear, con la articulación bloqueada), **poner un fusible y un interruptor físico**, y probar primero con soporte y ganancias bajas.

**b) HL-3625 y HTD-45H (alternativas dentro del mundo servo)**
- El **HL-3625** es el único servo barato que encontré con **modo de corriente/torque** documentado [F]. Para RL eso es valioso porque permite políticas de torque o impedancia. Pero es de 7,4 V y aparece agotado [F].
- El **HTD-45H** da 45 kg·cm por 25 USD [F]: el mejor torque por dólar. Pero no reporta carga ni corriente según la página [F], tiene un rango de 240° y usa otro protocolo [V]. Puede servir en las **rodillas** si aceptamos un segundo bus.

**c) PWM baratos (MG996R, DS3218)**
- Sin retroalimentación de posición, el robot no sabe dónde están sus articulaciones. Para RL y para levantarse es una desventaja grande.
- El intento de leer el potenciómetro interno con el ADC del ESP32 produjo **espasmos violentos** por carga eléctrica y ruido. Se resolvió con un buffer de op-amp dentro de cada servo [F]. Funciona, pero es trabajo artesanal por cada servo.
- **Conclusión:** solo valen para funciones secundarias (cabeza, una palanca para levantarse), no para las piernas.

**d) QDD con BLDC (Berkeley Humanoid Lite, ODRI, estilo MIT)**
- **A favor:** son retroconducibles, permiten control de torque real, aguantan impactos (la energía mueve el motor en vez de romper dientes), tienen holgura de ~1,3° [F] y su durabilidad está probada en PLA (60 h en BHL [F]; 57 h en el paper de 2202.12395 [F]).
- **En contra:**
  - **Costo:** el mínimo reportado es ~94 USD por actuador [F], y 12 actuadores ≈ 1.130 USD [E]. No cabe.
  - **Masa:** ~450–540 g por actuador [F], contra 55 g de un servo. Para un robot de 40 cm es desproporcionado [E].
  - **Electrónica:** un driver FOC por motor (39,91 USD el B-G431B-ESC1 [F]; 69 USD el moteus-c1 [F]) y un bus CAN.
  - **Software:** calibración, sintonización FOC, tolerancias del cicloidal y rodaje [F].
  - Las placas baratas tipo MKS dual FOC tienen documentación pobre, ejemplos con errores, problemas de sensado de corriente y hasta unidades quemadas [F].
- **Veredicto:** es la tecnología "correcta" a largo plazo, pero para la v1 es un sobrecosto. Solo lo consideraría **en 2 rodillas** como experimento, o en una v2.

### 1.3 Necesidad de torque (estimación de orden de magnitud) [E]

- Supuestos: masa total 2,5 kg, muslo y tibia de ~10 cm cada uno.
- **En cuclillas, con un solo pie de apoyo**, el brazo de palanca horizontal en la rodilla puede llegar a ~8 cm: 2,5 × 9,81 × 0,08 ≈ **2,0 N·m**. Con los dos pies se reparte (~1 N·m por rodilla).
- STS3215: **0,98 N·m nominal / 2,94 N·m de bloqueo** [F]. Alcanza, pero **opera cerca o por encima del nominal** al levantarse → recalentamiento y desgaste.
- Opciones:
  - (i) Un STS3250 en la rodilla: 1,57 N·m nominal / 4,9 N·m de bloqueo [F].
  - (ii) Una reducción extra de 1,5:1 con varillaje o correa: 4,4 N·m de bloqueo, pero la velocidad baja a ~3,1 rad/s [E].
  - (iii) Un **resorte en paralelo** que cargue ~40–60 % del torque estático en cuclillas [E].

---

## 2. Transmisión y estructura: ideas para inspirarnos

### 2.1 Motores cerca de la cadera y varillajes (*linkages*)
- **ToddlerBot** (56 cm, 3,4 kg, 30 GDL) usa un **varillaje paralelo en la rodilla**, con el motor más arriba para reducir la inercia de la pierna. Su tobillo es de 2 GDL, con un rango de cabeceo extendido que compensa el rango limitado de la rodilla [F].
- **AGILOped** (110 cm) acciona rodilla y tobillo desde los motores del muslo y la tibia mediante varillajes en el plano sagital. Su tobillo es **completamente pasivo** [F].
- **Para nosotros**: subir el servo de la rodilla al muslo superior, con una biela hacia la tibia. Así la pierna baja más liviana, cada paso es más rápido con el mismo torque, y la **relación de la biela puede dar la reducción extra de 1,2–1,5:1** "gratis" [E]. Además, **el servo queda protegido** del impacto directo contra el piso.

### 2.2 Tobillo paralelo
- Dos servos montados en la tibia que mueven el pie con dos bielas: el cabeceo sale de la suma y el alabeo de la diferencia. Se reparte el torque entre los dos y la masa sube.
- Lo usan muchos humanoides grandes; aquí lo propongo como **idea [E]**. El costo es una cinemática más compleja, pero en simulación (MuJoCo) se puede modelar con restricciones de igualdad.

### 2.3 Resortes en paralelo (compensación de gravedad)
- La teoría y los datos muestran que un resorte en paralelo reduce el **torque RMS de la rodilla** al pasar de sentado a de pie en ~24–26 % [F].
- **Advertencia** de la misma fuente: un resorte optimizado para una sola tarea puede **aumentar** el costo en otras (en su ejemplo, +343 % de energía en otra tarea) [F]. La rigidez y la precarga deben elegirse para todo el repertorio: caminar, agacharse y levantarse.
- **Implementación barata [E]**:
  - Bandas elásticas, resortes de extensión o torsión, o TPU impreso.
  - Conviene que el resorte actúe **solo en la zona de flexión profunda** (con holgura o leva), para que no estorbe al caminar.
  - Esto se puede simular y optimizar en MuJoCo antes de construir.

### 2.4 Soporte doble del eje (horn + rodamiento)
- Nunca dejar el servo en voladizo. El horn atornillado de un lado y un **eje pasante o rodamiento 6800/688 del lado opuesto** sacan la carga radial de los engranajes del servo [E].
- En catálogos aparecen versiones "dual-axis" del STS3250 [V].

### 2.5 Materiales
| Material | A favor | En contra | Uso sugerido |
|---|---|---|---|
| **PLA** | Rígido y fácil de imprimir [F]. BHL imprime hasta los reductores en PLA [F] | **Frágil al impacto**, bajo punto de ablandamiento y sensible a UV [F] | Prototipos y piezas que no reciben golpes |
| **PETG** | Más flexible, **menos frágil y más resistente a choques** [F]. Más resistente al calor [F] | Algo menos de resistencia a tracción que el PLA; hace más hilos (*stringing*) [F] | **Piernas, carcasa, protecciones** |
| **Nylon / PA-CF** | AGILOped recomienda nylon por durabilidad [F] | Higroscópico; exige secador y cama adecuada [E] | Piezas críticas de la v2 (bielas, soportes de rodilla) |
| **PLA-CF** | Rígido y con buena estabilidad dimensional [E] | Más frágil que el PETG [E]; abrasivo (necesita boquilla endurecida) [E] | Placas rígidas que no reciban impacto |
| **TPU** | Absorbe energía; Open Duck lo usa en la suela (`foot_bottom_tpu`) [F] | Blando | **Suelas, parachoques, fusibles elásticos** |
| **Placas cortadas en láser** (MDF, acrílico; ¿aluminio en CNC?) | Rápido y plano | El acrílico es frágil [E] | Torso y placa base; el aluminio fresado en CNC, para el soporte de la rodilla [E] |

### 2.6 Piezas de sacrificio y manejo de caídas
- ToddlerBot aguantó **hasta 7 caídas antes de romper algo**. La reparación tomó ~21 min de impresión y 14 min de ensamble [F]. Esta debe ser nuestra referencia: **diseñar para reparar rápido**.
- Al detectar una caída, AGILOped baja la rigidez manteniendo el amortiguamiento, echa los brazos atrás y **rebota sobre su mochila de batería elástica** antes de recoger las piernas y pararse [F]. Esto se puede copiar: **una mochila o jaula con TPU** y la secuencia "aflojar → rodar → recoger → empujar".
- Propuesta [E]:
  - Acoples o horns impresos con una sección intencionalmente débil (más barata que un servo).
  - Parachoques de TPU en rodillas, codos y espalda.
  - Límite de torque por software mientras está en el piso.

---

## 3. Electrónica y cómputo

### 3.1 Computador para la política RL a 50 Hz
| Opción | Datos | Lectura |
|---|---|---|
| **Raspberry Pi Zero 2 W** | 4× Cortex-A53 a 1 GHz, 512 MB [F]; 19 USD [F] | **Probado en Open Duck Mini** con servos Feetech y política RL [F]. Recomendado para la v1 |
| **Radxa Zero 3W** | Microduck (sucesor de Open Duck) lo usa; RK3566 con NPU pequeña [F] | Más potente, mismo formato. No es reemplazo directo de la Pi Zero 2 W [F] |
| **Raspberry Pi 4/5** | Open Duck ofrece ediciones con Pi 5 [F] | Sobrado, pero consume más y es más grande [E]. Útil si después queremos cámara y visión |
| **ESP32-S3** | No abrí benchmarks | Una MLP pequeña (p. ej. 2×128) son ~50 mil multiplicaciones-sumas: factible a 50 Hz [E]. Pero el *toolchain* de despliegue es más incómodo [E]. **Mejor rol: coprocesador de tiempo real** (IMU, bus de servos, radio) |
| **Intel N95 mini PC** | BHL corre su política a 25 Hz ahí [F] | Demasiado grande para 40 cm |
| **Orange Pi** | No abrí fuentes | Similar a Radxa; soporte de software variable [E] |

**Recomendación [E]**: Pi Zero 2 W (o Radxa Zero 3W) para la política, más un **ESP32-S3 opcional** para el bus de servos, la IMU y el receptor de radio. Si la Pi se cuelga, el ESP32 puede poner el robot en un estado seguro.

### 3.2 IMU
- **BNO085**: hace la fusión de sensores en el chip. Lo usa BHL [F].
- **BNO055**: lo usa Open Duck [F].
- **BMI088**: diseño de doble dado con "rechazo superior a la vibración" y acelerómetro especificado para 2000 g de choque. Es común en plataformas de patas abiertas [F]. Buena opción si hacemos nuestra propia fusión.
- **LSM6DSV16X**: lo usa Microduck, en su propia placa [F].
- **ICM-42688**: no abrí fuentes [V].
- **Sugerencia [E]**: BNO085 para empezar rápido; BMI088 si el ruido por impactos en el adoquín resulta problemático. Montar la IMU sobre un soporte con algo de amortiguación.

### 3.3 Batería para ~18 servos [E]
- Con STS a 12 V, una **LiPo 3S** (12,6 V a plena carga) encaja en el rango de 6–12,6 V [F].
- **Peor caso teórico**: 18 × 2,7 A ≈ **49 A** si todos se bloquean a la vez [F para los 2,7 A; E para la suma].
- **Caminando**: estimo un promedio de 3–6 A [E]. Una **3S de 1.500–2.200 mAh** con 25C+ cubre los picos. La autonomía debería ser de ~20–40 min [E].
- Siempre con **fusible, interruptor físico y regulador de 5 V aparte** para la computadora (recomendación de Microduck [F]).

### 3.4 Teleoperación
| Opción | Datos | Pro / contra |
|---|---|---|
| **ExpressLRS** (receptor Nano) | 9,99 USD, 0,7 g, salida CRSF por UART, hasta 500 Hz a 2,4 GHz [F] | Robusto en exteriores y con mucho alcance. Hay que comprar un radio o transmisor [V precio]. Excelente para el ESP32 |
| **Control Bluetooth** (8BitDo, PS4) en la Pi | — | El más barato si ya hay un control en casa [E]. Alcance corto |
| **WiFi** (web o ROS) | — | Sirve para telemetría. Latencia variable en la calle [E] |

**Sugerencia [E]**: control Bluetooth para el desarrollo, y ELRS si se va a usar en la calle con ruido de WiFi.

---

## 4. Importación a Colombia

### 4.1 Reglas vigentes (tráfico postal y envíos urgentes)
- Límite de la modalidad: **2.000 USD y 50 kg** por envío [F].
- Por encima de 200 USD: **10 % de arancel + 19 % de IVA** [F].
- **≤ 200 USD FOB**: **sin arancel**. Esta regla sigue vigente en 2026 [F].
- **IVA en 2026**: según el Decreto Legislativo 1474 de 2025 (art. 3), la exclusión de IVA **solo aplica a bienes de ≤ 50 USD** durante 2026, sin régimen de transición [F]. Antes la exclusión era de < 200 USD, pero solo para envíos desde **EE. UU.** (por el TLC) y no comerciales [F].
- **Importante para 2027**: el oficio habla de "durante 2026" [F]. No sé qué regirá en 2027 [V]. Hay que revisarlo antes de comprar.

### 4.2 Estrategia práctica [E]
1. **Presupuestar 19 % de IVA sobre todo lo importado** y no contar con la exclusión.
2. **Mantener cada paquete ≤ 200 USD FOB** para no pagar el 10 % de arancel. Que sea por la separación natural entre vendedores y tandas de compra. **No fraccionar artificialmente** un mismo pedido: la DIAN prohíbe el fraccionamiento al menos para celulares [F] y puede considerarlo evasión.
3. **Comprar los servos en 2 o 3 tandas**: la primera de 4–6 servos para validar una pierna. Así se reparte el riesgo y cada paquete queda por debajo de 200 USD.
4. Verificar si AliExpress cobra el IVA al pagar para Colombia [V].

### 4.3 Proveedores locales (distribuidores de Pololu en Colombia)
- **Vistronica**, Fusagasugá: vistronica.com [F].
- **Dynamo Electronics**, Bucaramanga: dynamoelectronics.com [F].
- **Sigma Electrónica Ltda.**, Bogotá (Av. Cra 24 #61D-65): sigmaelectronica.net [F].
- No confirmé que alguno venda servos de bus Feetech [V]. Son útiles para tornillería, reguladores, conectores, LiPo e IMU sin esperar el envío.

---

## 5. Opciones para nuestro robot

> Supuestos comunes [E]: altura ~40–45 cm, 3S LiPo, impresión en PETG + TPU, Pi Zero 2 W, BNO085.
> Precios: los servos salen de Waveshare (16,99–21,99 USD [F]; uso **20 USD**). El resto son **estimaciones [E]** que hay que cotizar.
> **IVA 19 %** sobre lo importado; **arancel 0** con paquetes ≤ 200 USD. Envío desde China estimado en 40–80 USD en total [E].

### Ítems comunes a todas las opciones [E]
| Ítem | USD |
|---|---|
| Pi Zero 2 W + microSD | 19 [F] + 8 = 27 |
| IMU BNO085 (módulo) | ~20 [V] |
| Placa de bus de servos (Waveshare / FE-URT) | ~10–16 [V] |
| LiPo 3S 2200 mAh + cargador balanceador | ~45 [V] |
| Teleoperación (control BT; o receptor ELRS de 9,99 [F] + radio) | 25–70 [V] |
| Filamento PETG + TPU (~3 kg, compra local) | ~60 [V] |
| Rodamientos, tornillería, insertos, resortes | ~40 [V] |
| Reguladores, fusible, interruptor, XT30, cables | ~25 [V] |
| **Subtotal común** | **~250–300** |

---

### Opción A — "Todo bus servo" (estilo Open Duck Mini ampliado)
- **Configuración**: 18 × STS3215 12 V. Por pierna: 3 de cadera, rodilla y 2 de tobillo (6). Por brazo: 2–3. Cabeza: 1–2. Montaje directo con horn y rodamiento opuesto.
- **BOM**: servos 18 × 20 = 360 + común ~275 = **~635 USD**. Más IVA sobre lo importado (~0,19 × 520 ≈ 100) y envío ~60 → **~795 USD ≈ 2,8 M COP** [E].
- **Masa**: servos 18 × 55 g = 0,99 kg [F×E]. Total estimado **2,2–2,6 kg** [E].
- **Pros**: es la ruta más probada (Open Duck [F]), con un solo bus y un solo tipo de repuesto. La simulación es sencilla.
- **Contras**: la rodilla trabaja cerca del torque nominal (§1.3). La reducción de 345:1 sufre en los impactos. Además Open Duck no tiene brazos, así que la parte de levantarse habría que diseñarla desde cero.
- **Riesgos**: recalentamiento de las rodillas al levantarse y engranajes dañados tras varias caídas.
- **Levantarse**: **media**. Los brazos con STS3215 pueden empujar, pero el torque es justo. Conviene que la secuencia sea "rodar a boca abajo → apoyar brazos → recoger piernas".

### Opción B — "Bus servo + rodillas reforzadas + resorte en paralelo" ⭐ (recomendada para explorar primero)
- **Configuración**: igual que A, con estas diferencias:
  - (1) **Servo de rodilla subido al muslo** con biela de relación ~1,3–1,5:1 [E].
  - (2) **Resorte en paralelo** (torsión, extensión o TPU) que solo actúa en flexión profunda.
  - (3) Opcionalmente, **STS3250 en las 2 rodillas** (+2 × ~90–115 USD [V]). La alternativa barata es la biela con STS3215.
  - (4) **Mochila y parachoques de TPU** al estilo AGILOped.
- **BOM** (con biela, sin STS3250): A + ~25 USD en resortes y rodamientos → **~820 USD ≈ 2,9 M COP** [E]. Con 2 STS3250: **~1.000 USD ≈ 3,5 M COP** [E], ya en el límite.
- **Masa**: ~2,3–2,7 kg [E].
- **Pros**: ataca directamente el punto débil (la rodilla) con piezas baratas y fabricables en casa (láser, torno). La pierna queda más liviana y por tanto más rápida y estable. El resorte también reduce el calor al estar de pie quieto.
- **Contras**: hay que diseñar y simular el resorte. Un resorte mal elegido empeora otras tareas [F]. La cinemática de la biela tiene que entrar al simulador.
- **Riesgos**: holgura en las bielas impresas (usar ejes de acero y rodamientos) y fatiga del resorte.
- **Levantarse**: **buena**. Es la opción que más margen de torque da en cuclillas.

### Opción C — "Híbrido QDD en rodillas + servos en el resto"
- **Configuración**: 2 actuadores QDD propios en las rodillas: motor de gimbal GM5208 (35,11 USD [F]) o 5010 de drone, cicloidal impreso ~10–15:1, encoder AS5600 y driver FOC (B-G431B-ESC1 a 39,91 USD [F], o una placa económica [V]). El resto, 16 × STS3215.
- **BOM**:
  - 2 QDD ≈ 2 × (35 motor + 40 driver + 20 impresión, rodamientos y encoder) ≈ 190 [E].
  - Servos 16 × 20 = 320.
  - Común ~290 (+ adaptador CAN o UART).
  - Total ≈ 800 + IVA ~120 + envío ~70 → **~990 USD ≈ 3,5 M COP** [E]. **Al límite o por encima.**
- **Masa**: +2 × ~0,35–0,45 kg en las rodillas [E, por analogía con 454–482 g de los QDD revisados [F]] → **~2,8–3,2 kg**. Esa masa justo en la rodilla va **contra** la idea de una pierna liviana, salvo que el motor vaya en la cadera con correa o biela.
- **Pros**: rodilla retroconducible y con control de torque; aguanta impactos; es aprendizaje valioso para una v2.
- **Contras**: dos sistemas de control (FOC + bus de servos) y mucho tiempo de desarrollo. El motor de gimbal de 15,2 Ω [F] limita la corriente, así que el torque real es incierto [V].
- **Riesgos**: presupuesto, cronograma y drivers baratos poco fiables [F].
- **Levantarse**: **buena en la rodilla** si se logra el torque. El resto sigue limitado por los servos.

### Opción D — "Pocos GDL + levantamiento mecánico dedicado" (la creativa)
- **Idea**: en vez de brazos antropomorfos caros, **piernas de 5 GDL** (sin giro de cadera, o con tobillo de 1 GDL más un pie ancho con TPU) y **dos "patas de apoyo" (*kickstands*)**, una delantera y una trasera, cada una con 1 STS3215 y una palanca larga.
  - Al caer, la patita del lado correspondiente empuja el torso hasta que los pies quedan bajo el centro de masa.
  - Luego las piernas se extienden con ayuda del resorte de rodilla (como en B).
  - De pie, las patitas se pliegan contra el cuerpo y funcionan como **parachoques**.
- **Configuración**: 10 STS3215 en piernas + 2 en *kickstands* + 1–2 en cabeza = 13–14 servos.
- **BOM**: 14 × 20 = 280 + común ~275 + resortes 25 = ~580 + IVA ~90 + envío ~50 → **~720 USD ≈ 2,5 M COP** [E]. Deja **~1 M COP** para repuestos o para STS3250 en las rodillas.
- **Masa**: ~1,9–2,3 kg [E].
- **Pros**: **la secuencia para levantarse es casi determinista** y fácil de programar sin RL. Es más liviano, más barato y tiene menos servos que romper. Una pierna de 5 GDL es estándar en bípedos tipo Disney (BD-X / Open Duck tiene 5 GDL por pierna más cabeza [V]).
- **Contras**: sin giro de cadera, girar es más torpe. Sin brazos no puede manipular. Las palancas sobresalen.
- **Riesgos**: las palancas deben cubrir las caídas hacia los lados (se puede rodar primero a boca abajo o boca arriba usando la cadera).
- **Levantarse**: **muy buena** por diseño.

### Comparación rápida [E]
| | A | B ⭐ | C | D |
|---|---|---|---|---|
| Costo total estimado | ~2,8 M COP | ~2,9 M COP (3,5 M con STS3250) | ~3,5 M+ COP | ~2,5 M COP |
| Masa | 2,2–2,6 kg | 2,3–2,7 kg | 2,8–3,2 kg | 1,9–2,3 kg |
| Torque en la rodilla | Justo | Holgado | Holgado (incierto) | Holgado (con resorte) |
| Robustez ante caídas | Media | Media-alta | Alta en la rodilla | Alta |
| Levantarse solo | Media | Buena | Buena | Muy buena |
| Complejidad de desarrollo | Baja | Media | Alta | Media |
| Riesgo de presupuesto | Bajo | Bajo-medio | Alto | Bajo |

**Sugerencia de exploración [E]**:
1. Construir y simular **una pierna B con la biela y el resorte**, usando 6 STS3215 (primer paquete ≤ 200 USD).
2. Medir corriente y temperatura en cuclillas.
3. En paralelo, evaluar en simulación las patitas de D frente a los brazos para levantarse.
4. Decidir A, B o D con datos.
5. Dejar C como experimento si sobra presupuesto.

---

## 6. Preguntas abiertas
- Precio real de STS3250 y HTD-45H en AliExpress con envío a Colombia [V].
- ¿AliExpress recauda el IVA al pagar para Colombia? ¿Qué regla de IVA aplica en 2027? [V]
- ¿Se puede leer la corriente del STS3215 lo bastante rápido para detectar contacto con el piso? [V]
- ¿Rigidez y precarga del resorte de rodilla? Se responde con un barrido en simulación.

---

## Fuentes (solo páginas abiertas)
- Waveshare, ST3215 Servo (wiki): https://docs.waveshare.com/ST3215_Servo
- Waveshare, tienda ST3215: https://www.waveshare.com/product/robotics/motors-servos/st3215-servo.htm
- OpenELAB, Feetech STS3215-C018 12 V: https://openelab.io/es/products/feetech-sts3215-c018-servo-12v
- OpenELAB, Feetech STS3250-C001: https://openelab.io/products/feetech-sts3250-c001-ttl-servo
- RCDrone, Feetech HL-3625: https://rcdrone.top/products/feetech-hl-3625-servo-motor
- Hiwonder, HTD-45H: https://www.hiwonder.com/collections/servo/products/htd-45h
- ROBOTIS US, Dynamixel XC330-T288-T: https://www.robotis.us/dynamixel-xc330-t288-t/
- DSServo DS3218 (druav): https://druav.com/products/dsservo-ds3218-digital-servo
- Hackaday.io, TNY-360, "twitchy leg syndrome" (servos PWM): https://hackaday.io/project/205079-tny-360-high-speed-closed-loop-quadruped-platform/log/247361-the-twitchy-leg-syndrome-and-the-op-amp-solution
- Berkeley Humanoid Lite (arXiv 2504.17249): https://arxiv.org/html/2504.17249v1
- 3D Printed Open-Source Actuators for Legged Locomotion (arXiv 2202.12395): https://arxiv.org/pdf/2202.12395
- S. Ferro, 3D Printed Cycloidal Actuator: https://scferro.github.io/projects/03-actuator
- ToddlerBot (arXiv 2502.00893v4): https://arxiv.org/html/2502.00893v4
- AGILOped (arXiv 2509.09364): https://arxiv.org/html/2509.09364v1
- Parallel elasticity multi-task (arXiv 2409.08889): https://arxiv.org/pdf/2409.08889
- Hackaday, Open Duck Mini: https://hackaday.com/2025/04/05/disneys-bipedal-bdx-series-droid-gets-the-diy-treatment
- Fast-feed (copia del artículo de Hackaday): https://fast-feed.onrender.com/security/hackaday/562
- Open Duck Mini, guía de ensamble: https://raw.githubusercontent.com/apirrone/Open_Duck_Mini/refs/heads/v2/docs/assembly_guide.md
- DEV, Understanding RL through OpenDuck: https://dev.to/frankfu/understanding-reinforcement-learning-through-openduck-1if0
- AIFitLab, kit OpenDuckMini: https://aifitlab.com/products/openduckmini-open-source-version-of-the-bdx-droid
- RCDrone, Microduck hardware explained: https://rcdrone.top/blogs/articles/microduck-hardware-explained-how-to-build-an-original-diy-rl-biped-robot
- iFlight, GM5208-12: https://shop.iflight.com/ipower-motor-gm5208-12-brushless-gimbal-motor-pro279
- DigiKey, B-G431B-ESC1: https://www.digikey.com/en/products/detail/stmicroelectronics/B-G431B-ESC1/10321670
- Reach.dog, moteus-c1: https://reach.dog/shop/mjbots-robotic-systems/products/moteus-c1
- SimpleFOC Community, Makerbase dual FOC: https://community.simplefoc.com/t/makerbase-dual-foc/2987
- SparkFun, Raspberry Pi Zero 2 W: https://www.sparkfun.com/raspberry-pi-zero-2-w.html
- DEV, TFLite vs ONNX en Pi Zero (Pi Zero W, no 2 W): https://dev.to/tildalice/tflite-vs-onnx-runtime-pi-zero-latency-at-32ms-vs-89ms-9ag
- Robotics Center, comparación de IMU 2026: https://www.roboticscenter.ai/learn/robot-imu-comparison-2026
- BetaFPV, ELRS Nano Receiver: https://betafpv.com/products/elrs-nano-receiver
- FTC Docs, filamentos comunes: https://ftc-docs.firstinspires.org/manufacturing/3d_printing/filament_choice/common_filaments/common_filaments.html
- DIAN, tráfico postal y envíos urgentes: https://www.dian.gov.co/Viajeros-y-Servicios-aduaneros/Paginas/Modalidad-de-trafico-postal-y-envios-urgentes.aspx
- DIAN, Oficio 0407 de 2026: https://normograma.dian.gov.co/dian/compilacion/docs/oficio_dian_0407_2026.htm
- Valora Analitik, cambios en tráfico postal: https://www.valoraanalitik.com/cambios-colombia-para-el-trafico-postal-envios-urgentes/
- El Heraldo, IVA en envíos < 200 USD (2021): https://www.elheraldo.co/economia/conozca-cuando-debe-pagar-iva-por-envios-menores-de-usd200-866043
- Dólar Colombia, TRM del 14-dic-2026: https://www.dolar-colombia.com/2026-12-14
- Pololu, distribuidor Vistronica: https://www.pololu.com/distributors/0J276
- Pololu, distribuidor Dynamo Electronics: https://pololu.com/distributors/0J70
- Pololu, distribuidor Sigma Electrónica: https://www.pololu.com/distributors/0J253
- Instructables, impacto de 21 filamentos (solo se pudo leer la descripción, no los resultados): https://www.instructables.com/Comparing-Impact-Resistance-of-21-Filaments-for-3D
