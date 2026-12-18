# Resultados de simulación (primera ronda, 18 dic 2026)

Modelos simplificados en MuJoCo 4.2, generados por `modelos.py`. Todas las masas y medidas son supuestos
hasta tener CAD y banco de servo: R1 pesa 1,88 kg, R2 1,66 kg y R3 1,51 kg. Servos modelados como STS3215
a 12 V (2,94 N·m de bloqueo, 0,98 N·m nominal, curva par-velocidad lineal). Sin colisiones entre partes
del propio robot (solo robot contra suelo).

## Prueba 1: ¿en qué posición queda al caer?

`prueba_caidas.py`: 2.400 caídas. Mitad empujones desde de pie con reflejo de caída (recoger extremidades
y limitar el par al 30 % al pasar 30° de inclinación), mitad caídas con orientación aleatoria. Suelo plano y adoquín.

| Candidato | Boca arriba | Boca abajo | De lado |
| --- | --- | --- | --- |
| R1 clásico (brazos de 3 ejes) | 54 % | 27 % | 19 % |
| R2 tipo ave (brazos de 2 ejes) | 56 % | 30 % | 13 % |
| R3 patas de apoyo (sin brazos) | 37 % | 17 % | 45 % |

Hallazgos:

1. **Boca arriba es el caso más frecuente** (más de la mitad con brazos). La rutina boca arriba es la más importante, no la boca abajo.
2. **Sin brazos, el robot queda de lado casi la mitad de las veces.** En R1 y R2 los brazos recogidos actúan como "costados" que impiden apoyarse de lado; R3 no los tiene. Es un punto en contra serio de R3.
3. **El torso de costados redondeados ("lente") no cambió el resultado** (R1: 20 % → 18 % de lado). Lo que decide la posición final son las extremidades recogidas, no la carcasa. Para que la idea del torso de 2 estados funcione, la forma tiene que incluir brazos y piernas en la postura de reflejo. Queda como siguiente experimento.
4. El adoquín no cambia mucho las proporciones.

## Prueba 2: par al agacharse

`prueba_cuclillas.py`: poses de cuclillas en equilibrio estático, pie plano, apoyo en los dos pies.

| Flexión de rodilla | R1 rodilla (N·m) | R2 rodilla (N·m) | R3 rodilla (N·m) |
| --- | --- | --- | --- |
| 40° (de pie al caminar) | 0,19 | 0,30 | 0,16 |
| 90° | 0,47 | 0,55 | 0,39 |
| 140° (cuclillas profundas) | 0,67 | 0,65 | 0,53 |

- Apoyado en los dos pies, la rodilla nunca pasa del par nominal del STS3215 (0,98 N·m) en reposo.
- En un solo pie el par se duplica aproximadamente (1,3 N·m en cuclillas profundas): por encima del nominal, por debajo del bloqueo.
- En las rutinas dinámicas de levantarse se midieron picos de 1,0 a 1,8 N·m en la rodilla. El servo aguanta,
  pero trabajando sobre su par nominal: confirma que conviene reforzar la rodilla (biela, resorte o STS3250).
- La cadera de R2 (rodilla de ave) necesita hasta -95° de extensión en cuclillas profundas.

## Prueba 3: levantarse (en curso)

`levantarse.py`: rutinas de poses clave optimizadas con CMA-ES. Es el reto más difícil, como se esperaba.

- Ninguna rutina inicial hecha a mano funcionó, y el optimizador partiendo de ellas tampoco.
- Viendo las imágenes (`render.py`, `ver.py`) se encontró una postura intermedia estable para R1 boca abajo:
  la **"mesa"** (cadera a 120°, piernas rectas, pies planos, brazos verticales). Ver `resultados/R1_boca_abajo_intento_mesa.png`.
- **El cuello de botella es geométrico:** desde la mesa, el robot solo queda en equilibrio sobre los pies cuando el torso
  baja a menos de ~30° de inclinación, pero con brazos de 17 cm las manos dejan de tocar el suelo hacia los 60°.
  Hay que cruzar esa brecha de forma dinámica (impulso) o con brazos más largos.
- Estudio de largo de brazo (`estudio_brazo.py`), 17 cm frente a 24 cm: **0 de 30 éxitos en ambos casos.**
  Con 24 cm el optimizador llegó más lejos, pero con movimientos violentos que aprovechan que el modelo no tiene
  colisiones internas (piernas atravesando el cuerpo) y con la rodilla en su par de bloqueo (2,9 N·m). No es una
  rutina válida (`resultados/R1_boca_abajo_brazo_largo.png`).
- Conclusión de esta ronda: optimizar poses clave a ciegas no basta. Siguiente ronda: activar colisiones internas,
  diseñar la rutina por etapas con posturas intermedias estables (como la "mesa") y probar refuerzos de rodilla.

### Chequeo estático del "puente" (investigación 05)

`puente_estatico.py` busca posturas con pies planos y manos en el suelo donde el centro de masa ya esté sobre los pies.
Con cadera a 120° y brazos de 17 cm (R1 actual) no hay ninguna; con cadera a 130–140° o brazos de 20 cm sí.
`camino_puente.py` muestra que desde esa "V invertida" se puede desplegar hasta de pie con rodilla ≤ 0,4 N·m y cadera ≤ 0,8 N·m (estático).
Detalle y bibliografía en `docs/investigacion/05-como-se-levantan-los-robots.md`.

## Limitaciones de esta ronda

- Fricción, holgura y armadura de los servos son supuestos; se reemplazan con el banco de pruebas.
- Sin colisiones internas: el robot puede atravesarse a sí mismo (optimista al levantarse).
- Las masas no vienen de un CAD.
