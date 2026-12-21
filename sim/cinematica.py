"""Cinemática inversa analítica de la pierna de R1 (6 ejes).

Cadena: cadera yaw (z) -> cadera roll (x) -> cadera pitch (-y) -> rodilla (+y) -> tobillo pitch (+y) -> tobillo roll (x).
Los ejes de roll y pitch de cadera se cruzan en un punto; los de tobillo también.
Convenciones de signos de modelos.py: cadera_pitch > 0 lleva el muslo adelante, rodilla > 0 flexiona,
tobillo_pitch > 0 baja la punta.
Las posiciones se dan en el marco del torso (x adelante, y izquierda, z arriba), en metros.
"""
import numpy as np


class Pierna:
    def __init__(self, p, lado):
        s = 1 if lado == "izq" else -1
        self.lado = lado
        self.cadera = np.array([0.0, s * p.sep_cadera, -0.025 - 0.035])
        self.a, self.b = p.muslo, p.tibia
        self.alto = p.alto_tobillo
        self.planta = np.array([0.015, 0.0, -p.alto_tobillo])   # sitio de la planta respecto al tobillo

    def ik(self, tobillo, yaw=0.0, pitch_pie=0.0, roll_pie=0.0):
        """tobillo: posición del tobillo (marco del torso). yaw: giro del pie (rad).
        pitch_pie: inclinación del pie respecto al torso (+ punta abajo). Devuelve ángulos en rad:
        (yaw, roll, cadera_pitch, rodilla, tobillo_pitch, tobillo_roll)."""
        D = np.asarray(tobillo, float) - self.cadera
        c, s = np.cos(yaw), np.sin(yaw)
        Dl = np.array([c * D[0] + s * D[1], -s * D[0] + c * D[1], D[2]])   # al marco girado por el yaw
        roll = np.arctan2(Dl[1], -Dl[2])
        dz = -np.hypot(Dl[1], Dl[2])
        dx = Dl[0]
        l = np.hypot(dx, dz)
        l = np.clip(l, abs(self.a - self.b) + 1e-4, self.a + self.b - 1e-4)
        cos_k = (l * l - self.a ** 2 - self.b ** 2) / (2 * self.a * self.b)
        rodilla = np.arccos(np.clip(cos_k, -1, 1))
        phi = np.arctan2(dx, -dz)
        alfa = np.arctan2(self.b * np.sin(rodilla), self.a + self.b * np.cos(rodilla))
        cadera_pitch = phi + alfa
        tobillo_pitch = cadera_pitch - rodilla + pitch_pie
        tobillo_roll = -roll + roll_pie
        return np.array([yaw, roll, cadera_pitch, rodilla, tobillo_pitch, tobillo_roll])

    def ik_planta(self, planta, yaw=0.0, pitch_pie=0.0, roll_pie=0.0):
        """Igual que ik, pero recibe la posición del sitio de la planta (pie plano respecto al torso)."""
        c, s = np.cos(yaw), np.sin(yaw)
        off = np.array([c * self.planta[0], s * self.planta[0], self.planta[2]])
        return self.ik(np.asarray(planta, float) - off, yaw, pitch_pie, roll_pie)


ARTIC_PIERNA = ("cadera_yaw", "cadera_roll", "cadera_pitch", "rodilla", "tobillo_pitch", "tobillo_roll")
