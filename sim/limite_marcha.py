"""Límite cinemático de velocidad de marcha de R1 según la velocidad de sus servos.

Modelo simple (no reemplaza la simulación dinámica):
- v = largo de paso x pasos por segundo.
- Cada pie pasa una fracción r del ciclo en el aire (swing ratio) y 1-r apoyado.
- En el apoyo el pie recorre v*(1-r)*T respecto a la cadera; en el vuelo la cadera lo devuelve
  con un perfil de mínimo jerk (pico de velocidad 1,875*dθ/T_vuelo).
- La rodilla se flexiona y extiende en el vuelo para despejar el pie (pico 1,875*dk/(T_vuelo/2)).
- El servo sigue una curva par-velocidad lineal; se usa el 80 % de la velocidad disponible.
- En el apoyo la cadera gira a v/L con ~0,4 N·m de carga.

Medidas y masas de modelos.py (R1). Resultado en el informe 06 de investigación.
"""
import numpy as np

G = 9.81
MUSLO = TIBIA = 0.10
ALTO_TOBILLO = 0.03
RODILLA_MARCHA = np.radians(40)
MASA_ROBOT = 1.88
# (masa kg, distancia a la cadera m): muslo, servo rodilla, tibia, servos de tobillo, pie
PARTES_PIERNA = [(0.03, 0.05), (0.055, 0.10), (0.03, 0.15), (0.055, 0.20), (0.055, 0.21), (0.04, 0.22)]

SERVOS = {  # velocidad sin carga (rad/s), par de bloqueo (N·m), a 12 V
    "STS3215": (np.radians(60) / 0.222, 2.94),
    "STS3250": (np.radians(60) / 0.133, 4.90),
}

MARCHAS = {  # fracción en el aire, despeje del pie (m)
    "A_zmp": (0.40, 0.020),
    "B_paso_rapido": (0.50, 0.015),
    "C_trote": (0.65, 0.015),
}


def altura_cadera(rodilla):
    return np.sqrt(MUSLO**2 + TIBIA**2 + 2 * MUSLO * TIBIA * np.cos(rodilla)) + ALTO_TOBILLO


L = altura_cadera(RODILLA_MARCHA)
I_PIERNA = sum(m * r * r for m, r in PARTES_PIERNA)
M_PIERNA = sum(m for m, _ in PARTES_PIERNA)
R_CM = sum(m * r for m, r in PARTES_PIERNA) / M_PIERNA


def flexion_despeje(c):
    objetivo = L - c - ALTO_TOBILLO
    k = np.arccos((objetivo**2 - MUSLO**2 - TIBIA**2) / (2 * MUSLO * TIBIA))
    return k - RODILLA_MARCHA


def demanda(v, pasos_s, r, despeje):
    T = 2 / pasos_s
    t_vuelo = r * T
    recorrido = v * (1 - r) * T
    if recorrido / (2 * L) >= 1:
        return None
    dth = 2 * np.arcsin(recorrido / (2 * L))
    w_cadera = 1.875 * dth / t_vuelo
    alfa = 5.774 * dth / t_vuelo**2
    par_cadera = I_PIERNA * alfa + M_PIERNA * G * R_CM * np.sin(dth / 2)
    w_rodilla = 1.875 * flexion_despeje(despeje) / (t_vuelo / 2)
    return dict(dth=dth, w_cadera=w_cadera, par_cadera=par_cadera, w_rodilla=w_rodilla)


def factible(v, pasos_s, r, despeje, cadera, rodilla, margen=0.8, par_apoyo=0.4):
    d = demanda(v, pasos_s, r, despeje)
    if d is None:
        return False
    wc, tc = cadera
    wr, _ = rodilla
    return (d["w_cadera"] <= margen * wc * max(0, 1 - d["par_cadera"] / tc)
            and d["w_rodilla"] <= margen * wr
            and v / L <= margen * wc * max(0, 1 - par_apoyo / tc))


def v_max(r, despeje, cadera, rodilla):
    mejor = (0.0, None)
    for f in np.arange(1.0, 6.01, 0.25):
        ok = [v for v in np.linspace(0.01, 2.0, 800) if factible(v, f, r, despeje, cadera, rodilla)]
        if ok and max(ok) > mejor[0]:
            mejor = (max(ok), f)
    return mejor


def fuerza_pico_mg(r):
    beta = 1 - r
    return np.pi / (4 * beta) if beta < 0.5 else 1.0


if __name__ == "__main__":
    print(f"Altura de cadera {L:.3f} m, inercia de pierna {I_PIERNA:.5f} kg·m²")
    configs = {
        "base STS3215": (SERVOS["STS3215"], SERVOS["STS3215"]),
        "cadera STS3250": (SERVOS["STS3250"], SERVOS["STS3215"]),
        "cadera STS3215 + correa 1,5:1": ((SERVOS["STS3215"][0] * 1.5, SERVOS["STS3215"][1] / 1.5), SERVOS["STS3215"]),
        "cadera y rodilla STS3250": (SERVOS["STS3250"], SERVOS["STS3250"]),
    }
    for nombre, (cad, rod) in configs.items():
        for marcha, (r, c) in MARCHAS.items():
            v, f = v_max(r, c, cad, rod)
            print(f"{nombre:32s} {marcha:14s} v_max {v:.3f} m/s a {f} pasos/s")
    for marcha, (r, _) in MARCHAS.items():
        F = fuerza_pico_mg(r)
        par = F * MASA_ROBOT * G * MUSLO * np.sin(RODILLA_MARCHA / 2)
        print(f"{marcha}: fuerza pico por pie {F:.2f} mg, par de rodilla en apoyo {par:.2f} N·m")
