# 13 — Simulación con las piezas reales

> 22-dic-2026. Repite la marcha y la levantada de R1 con la pierna del diseño 3D y los datos de las piezas del informe 12.

**El robot económico camina y se levanta en simulación, con servos STS3215 en todo, sin engranajes y sin cambiar la pierna del diseño 3D.** Va más lento que antes (0,22 m/s contra 0,29) y todavía se cae a veces. Falta comprobar dos datos del servo que nadie publica, y para eso sirve la pierna de prueba.

| | Modelo anterior | Piezas reales |
| --- | --- | --- |
| Velocidad en adoquín suave | 0,29 m/s | **0,22 m/s** |
| Caídas en 7 s de marcha, adoquín suave | 1 de 30 | **2 de 30** |
| Levantarse en adoquín suave, hasta 3 intentos | no se había probado con el pie curvo | **37 de 40** |
| Levantarse en plano | 40 de 40, con pie plano | **40 de 40**, con pie curvo |

A 0,22 m/s, los 50 m toman unos 3 min 50 s. Juntando los tres agarres hubo 8 caídas en unos 10 minutos de marcha: es de esperar **unas 3 caídas por carrera**, de unos 11 s cada una. Es una extrapolación; no se simuló una carrera completa.

## Qué hacer antes de comprar

1. **Comprar solo la pierna de prueba** (6 servos STS3215, cerca de 1,1 millones). Nada de esta simulación obliga a cambiar piezas.
2. **No comprar el STS3250 por ahora.** No redujo las caídas (3 de 30 contra 2 de 30) ni cambió casi la velocidad (0,23 contra 0,22 m/s), aunque no se reajustó la marcha para él. Queda como mejora si la rodilla se calienta.
3. **Medir en la pierna, antes de comprar los otros 12 servos:**
   - **Inercia y freno del servo.** Es lo que más puede cambiar el resultado. Con el doble de la inercia supuesta la marcha aguanta (3 caídas de 20); con 2,8 veces se cae casi siempre (24 de 30) y habría que reajustarla.
   - **Temperatura de la rodilla** repitiendo el movimiento de la marcha 5 minutos.
   - **Agarre de la suela**, con la prueba de inclinación del informe 12.
4. **Correr con la batería cargada.** Con la batería baja las caídas suben a 10 de 30.

## Qué se cambió en el modelo

| Tema | Antes | Ahora |
| --- | --- | --- |
| Pierna | Cajas y cápsulas | Masas, inercias, recorridos y formas del diseño 3D |
| Masa | 1,88 kg | 2,2 kg |
| Rodilla | Engranajes ×1,4 y resorte | STS3215 directo |
| Servo | 5,2 rad/s, sin protección | 4,7 rad/s; más de 2 s sobre el 80 % del par lo baja al 20 % |
| Holgura | No había | 0,8° en cada servo de las piernas |
| Agarre | 0,9 | 0,7, y se probó con 0,5 y 0,9 |
| Sensores | Exactos | IMU con error y ruido, velocidad estimada con las piernas, contacto de sí o no y 20 ms de atraso |

Supuestos propios, sin medir: 50 g de tornillos y cables por pierna, error de la IMU de 1°, inercia del rotor de 0,01 kg·m² y ganancias del servo. El torso y los brazos siguen simplificados porque aún no tienen diseño 3D.

## Un error que encontramos en el simulador

**Los choques entre partes del robot nunca habían estado activos**, aunque los resultados del 18 de diciembre decían que sí: una pierna podía atravesar la otra. Ya está corregido. Repetí las pruebas anteriores con el arreglo y los resultados casi no cambian: la marcha sigue en 1 caída de 20 y 0,29 m/s, y la levantada en 16/16 en plano y 14/16 en adoquín brusco. Esa comparación usó menos corridas que las pruebas originales.

También había un error menor: la prueba de levantarse decía variar la postura inicial ±8°, pero en la práctica casi no la variaba. Corregido.

## Marcha

La marcha anterior, tal cual, se cae en las 20 corridas con todas las condiciones reales juntas. Cada cambio por separado:

| Cambio, uno a la vez | Caídas de 20 | Velocidad |
| --- | --- | --- |
| Modelo anterior | 1 | 0,29 |
| Sin engranajes ni resorte de rodilla | 2 | 0,25 |
| Servo real | 3 | 0,28 |
| Agarre 0,7 | 4 | 0,28 |
| Pierna del diseño 3D y 2,2 kg | 6 | 0,27 |
| Sensores reales y atraso | 8 | 0,27 |
| Pierna del diseño 3D, 2,2 kg y holgura | 9 | 0,25 |

Lo que la recuperó:

- **Pies unos milímetros más atrás**, porque los servos de atrás corren el centro de masa.
- **Más freno en el servo** (ganancia D). En una prueba previa bajó las caídas de 4 a 1 de 12 y descargó la rodilla. En el robot es un ajuste de configuración, sin costo.
- **Reajuste de 40 generaciones** variando agarre, masa, holgura, batería y atraso en cada intento.

Resultado en 30 adoquines que no se usaron al ajustar:

| Condición | Caídas de 30 | Velocidad (m/s) |
| --- | --- | --- |
| Agarre 0,7 | 2 | 0,22 |
| Agarre 0,5 (mojado o con polvo) | 2 | 0,21 |
| Agarre 0,9 | 4 | 0,22 |
| 2,3 kg | 4 | 0,22 |
| Atraso de 10 ms en vez de 20 | 3 | 0,21 |
| Adoquín brusco | 1 | 0,22 |
| Plano | 0 | 0,23 |
| Rodilla STS3250 | 3 | 0,23 |
| Batería baja | **10** | 0,21 |
| Rotor con 2,8 veces más inercia | **24** | 0,23 |

Con 30 corridas, diferencias de 1 a 4 caídas pueden ser azar. El desvío lateral es de 12 cm en promedio y 30 cm como máximo en unos 1,5 m.

**Rodilla:** su par eficaz es de 1,02 N·m, casi igual al nominal (0,98), con el 34 % del tiempo por encima y picos en el máximo del servo. La protección nunca saltó. En la prueba de terceros citada en el informe 12, el servo sostuvo 1,47 N·m más de una hora a 48 °C, así que una carrera de 4 minutos parece posible, pero sin margen de sobra. El tobillo trabaja casi igual (0,96 N·m).

## Levantarse

**La rutina anterior no funcionaba con el pie curvo de la marcha** (0 de 16 en plano). Solo se había probado con pie plano: el robot llegaba a pararse y luego se iba hacia atrás.

Cambios, todos de control:

- **Desplegarse despacio** (2 s), con el centro de masa siempre sobre la zona plana de la suela.
- **Corregir los tobillos con la IMU** mientras termina de pararse.
- **Rodar hacia el otro lado** en el segundo intento, y encogerse si quedó recostado sobre algo.

| Condición | Se levanta | Al primer intento |
| --- | --- | --- |
| Plano | 40/40 | 40 |
| Adoquín suave | 37/40 | 33 |
| Adoquín suave, agarre 0,5 | 38/40 | 34 |
| Adoquín suave, agarre 0,9 | 37/40 | 31 |
| Adoquín suave, batería baja | 37/40 | 33 |
| Adoquín brusco | 33/40 | 19 |

- Tarda unos 11 s. El par máximo típico de rodilla es de 1,6 N·m, con picos de hasta 2,9.
- **Las piernas se tocan en algunas caídas o al rodar**, con picos de hasta unos 100 N en la simulación. En la mayoría no se tocan. La resistencia a golpes de las piezas no está comprobada.

## Archivos

Código en `sim/`: `real.py` (condiciones), `importar_cad.py`, `cambios_reales.py`, `evaluar_real.py`, `desplegar.py`, `afinar_real.py` y `evaluar_levantada.py`. Datos en `sim/resultados/real/`. Videos en los archivos del proyecto, carpeta `simulacion/piezas-reales/`.

## Lo que falta

- Simular 50 m seguidos: el terreno actual mide 4 m.
- Reducir las caídas, con aprendizaje por refuerzo o más ajuste, cuando se conozcan los datos medidos del servo.
- Repetir con el torso y los brazos cuando tengan diseño 3D.
