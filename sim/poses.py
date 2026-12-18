"""Poses de referencia por candidato (grados)."""

DE_PIE = {
    "R1": {"cadera_pitch": 20, "rodilla": 40, "tobillo_pitch": -20, "hombro_roll": 10},
    "R2": {"cadera_pitch": -20, "rodilla": 40, "tobillo_pitch": 20, "hombro_roll": 10},
    "R3": {"cadera_pitch": 20, "rodilla": 40, "tobillo_pitch": -20},
}

# Reflejo de caída: recoger extremidades y bajar la altura (inspirado en UKEMI y NimbRo-OP)
RECOGIDO = {
    "R1": {"cadera_pitch": 60, "rodilla": 90, "tobillo_pitch": -30, "hombro_pitch": 0, "hombro_roll": 0, "codo": 120},
    "R2": {"cadera_pitch": -60, "rodilla": 90, "tobillo_pitch": 30, "hombro_pitch": 0, "codo": 120},
    "R3": {"cadera_pitch": 60, "rodilla": 90, "tobillo_pitch": -30, "palanca": 0},
}
