"""Rutinas de levantarse que funcionan en simulación (segunda ronda)."""

# R1 boca abajo: flexión de brazos -> mesa -> V invertida sobre los pies -> desplegar (4,7 s con la pose final)
R1_BOCA_ABAJO = [
    ({"hombro_pitch": 100, "hombro_roll": 10}, 0.6),                                   # levantar el pecho
    ({"cadera_pitch": 120, "hombro_pitch": 110}, 0.9),                                 # mesa
    ({"cadera_pitch": 140, "rodilla": 30, "tobillo_pitch": 16, "hombro_pitch": 70}, 1.0),  # V invertida, manos se sueltan
    ({"cadera_pitch": 80, "rodilla": 35, "tobillo_pitch": 2, "hombro_pitch": 30}, 0.6),    # desplegar
    ({"cadera_pitch": 20, "rodilla": 40, "tobillo_pitch": -23, "hombro_pitch": 0}, 0.6),
]

# Versión afinada con CMA-ES en plano y adoquín (afinar.py)
R1_BOCA_ABAJO_AFINADA = [
    ({"hombro_pitch": 98, "hombro_roll": 22}, 0.38),
    ({"cadera_pitch": 118, "hombro_pitch": 101}, 0.75),
    ({"cadera_pitch": 134, "rodilla": 14, "tobillo_pitch": 25, "hombro_pitch": 79}, 0.98),
    ({"cadera_pitch": 87, "rodilla": 52, "tobillo_pitch": -7, "hombro_pitch": 17}, 0.48),
    ({"cadera_pitch": 16, "rodilla": 45, "tobillo_pitch": -30, "hombro_pitch": -14}, 0.53),
]

# R1 boca arriba: rodar hacia la derecha hasta boca abajo (brazo izquierdo empuja, pierna izquierda cruza,
# brazo derecho por encima de la cabeza para no estorbar). Luego se encadena R1_BOCA_ABAJO_AFINADA.
R1_RODAR_BOCA_ARRIBA = [
    ({"hombro_pitch_der": 170, "hombro_pitch_izq": -130, "cadera_pitch_izq": 60, "rodilla_izq": 60,
      "cadera_roll_izq": -30, "cadera_yaw_izq": 40, "cadera_roll_der": -30}, 0.5),
    ({"hombro_pitch_izq": -170, "cadera_pitch_izq": 90, "rodilla_izq": 30}, 0.5),
    ({"hombro_pitch_izq": -90, "hombro_roll_izq": 0, "cadera_pitch_izq": 100}, 0.5),
    ({"hombro_pitch_izq": -90, "hombro_roll_izq": 0, "cadera_pitch_izq": 100}, 0.5),
    ({"hombro_pitch": 0, "hombro_roll": 10, "cadera_pitch": 0, "rodilla": 0, "cadera_roll": 0, "cadera_yaw": 0}, 0.8),
]

# R1 de lado: el brazo de arriba se lleva hacia atrás y el robot cae boca abajo (3/3 en ambos lados).
def r1_de_lado(lado_apoyo):
    arriba = "der" if lado_apoyo == "izq" else "izq"
    return [
        ({f"hombro_pitch_{arriba}": -90}, 0.6),
        ({f"hombro_pitch_{arriba}": -90}, 0.4),
        ({"hombro_pitch": 0, "hombro_roll": 10, "cadera_pitch": 0, "rodilla": 0}, 0.6),
    ]


def espejo(rutina):
    """La misma rutina hacia el otro lado: cambia izquierda por derecha y el signo de roll y yaw de cadera."""
    def art(k):
        return k[:-3] + ("der" if k.endswith("izq") else "izq") if k.endswith(("_izq", "_der")) else k
    return [({art(k): -v if k.startswith(("cadera_roll", "cadera_yaw", "tobillo_roll")) else v for k, v in pose.items()}, d)
            for pose, d in rutina]
