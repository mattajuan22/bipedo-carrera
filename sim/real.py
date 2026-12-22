"""Condiciones de las piezas reales para la simulación (informe 13).

REAL reúne los supuestos del informe 12 y del CAD de la pierna. Cada cambio se puede apagar por separado,
para saber cuánto pesa cada uno:

    marcha.correr("K4", prm, pie="P2", suelo="adoquin_suave", real=real.condiciones(agarre=0.5))
"""
import numpy as np
import servo
from cinematica import ARTIC_PIERNA, Pierna

REAL = dict(
    pierna="cad",          # masas, inercias, recorridos y formas del CAD ("simple": las de antes)
    masa=2.2,              # kg; None deja la suma de las piezas
    masa_tornillos=0.05,   # kg por pierna, supuesto
    holgura=0.8,           # grados, medido por terceros en el STS3215: 0,77 a 0,87
    agarre=0.7,            # suela sobre adoquín seco, valor medio; 0,5 mojado o con polvo; 0,9 lo de antes
    servos=True,           # 4,7 rad/s, protección por sobrecarga y órdenes recortadas al recorrido
    rodilla="STS3215",     # o "STS3250"
    bateria_baja=False,    # 4,2 rad/s y 11 % menos par
    amortiguacion=0.05,    # N·m·s/rad propia del servo; el freno por la velocidad del motor va en la ganancia kd
    inercia=0.01,          # kg·m2 del rotor vista a la salida; supuesto, se mide con la pierna de prueba
    sensores=True,         # IMU con error, velocidad estimada con las piernas y retardo
    retardo=2,             # pasos de control (10 ms) entre medir y mover
)


def condiciones(**cambios):
    assert set(cambios) <= set(REAL), set(cambios) - set(REAL)
    return {**REAL, **cambios}


def torsion(agarre):
    """Fricción de giro de la suela (m) para la zona plana de 45 x 70 mm (informe 12): 0,9 -> 0,020."""
    return agarre * 0.020 / 0.9


def params_modelo(c):
    """Argumentos de modelos.Params que corresponden a las condiciones."""
    kw = dict(pierna=c["pierna"])
    if c["pierna"] == "cad":
        kw.update(holgura=c["holgura"], masa_tornillos=c["masa_tornillos"], rigidez_dedo=0.77)
    if c["masa"]:
        kw["masa_total"] = c["masa"]
    if c["agarre"]:
        kw.update(friccion_robot=c["agarre"], torsion_pie=torsion(c["agarre"]))
    return kw


def specs(c):
    """Servos por articulación para servo.Robot."""
    if not c["servos"]:
        return {}
    general = servo.STS3215_REAL
    rodilla = {"STS3215": servo.STS3215_REAL, "STS3250": servo.STS3250_REAL}[c["rodilla"]]
    if c["bateria_baja"]:
        general, rodilla = servo.con_bateria_baja(general), servo.con_bateria_baja(rodilla)
    return {"rodilla": rodilla, "": general}


def ajustar_servos(rob, c):
    """Fricción viscosa e inercia propias del servo, que en el MJCF son iguales para todas las articulaciones."""
    rob.m.dof_damping[rob.vadr[~rob.pasiva]] = c["amortiguacion"]
    rob.m.dof_armature[rob.vadr[~rob.pasiva]] = c["inercia"]


def _rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def _rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def planta(pierna: Pierna, q):
    """Cinemática directa: posición de la planta en el marco del torso. q en rad, orden ARTIC_PIERNA."""
    y, r, p, k, tp, tr = q
    pie = np.array([0, 0, -pierna.b]) + _ry(tp) @ (_rx(tr) @ pierna.planta)
    return pierna.cadera + _rz(y) @ _rx(r) @ _ry(-p) @ (np.array([0, 0, -pierna.a]) + _ry(k) @ pie)


def par_apoyo(pierna: Pierna, q, fuerza, arriba, x_cop=0.0):
    """Par que hace cada servo de la pierna para sostener `fuerza` (N) sobre la planta. `arriba`: vertical en el marco
    del torso. x_cop: punto de apoyo por delante del centro de la planta (m). Sin el peso de la propia pierna."""
    y, r, p, k, tp, tr = q
    R1 = _rz(y)
    R2 = R1 @ _rx(r)
    R3 = R2 @ _ry(-p)
    rod = pierna.cadera + R3 @ np.array([0, 0, -pierna.a])
    R4 = R3 @ _ry(k)
    tob = rod + R4 @ np.array([0, 0, -pierna.b])
    R5 = R4 @ _ry(tp)
    pie = tob + R5 @ _rx(tr) @ (pierna.planta + np.array([x_cop, 0, 0]))
    F = fuerza * np.asarray(arriba)
    ejes = (np.array([0, 0, 1.0]), R1[:, 0], -R2[:, 1], R3[:, 1], R4[:, 1], R5[:, 0])
    origenes = (pierna.cadera, pierna.cadera, pierna.cadera, rod, tob, tob)
    return np.array([-e @ np.cross(pie - o, F) for e, o in zip(ejes, origenes)])


class Sensores:
    """Lo que el robot sabría de sí mismo.

    - IMU: inclinación con un error fijo por corrida (1° típico) y ruido; el rumbo deriva unos 2° por minuto.
    - Ángulo de los servos con su resolución de 0,088°.
    - Interruptores de contacto: solo dicen si el pie toca (más de 1,5 N).
    - Velocidad del torso: la del pie de apoyo respecto al torso, con signo contrario (supone que no resbala ni rueda).
    - Todo llega con `retardo` pasos de atraso.
    """
    PASO_SERVO = 2 * np.pi / 4096

    def __init__(self, rob, mp, rng, dt, retardo):
        self.rng, self.dt = rng, dt
        self.piernas = {l: Pierna(mp, l) for l in ("izq", "der")}
        self.idx = {l: [rob.idx(f"{a}_{l}") for a in ARTIC_PIERNA] for l in ("izq", "der")}
        self.sesgo = rng.normal(0, np.radians(1.0), 2)
        self.deriva = rng.normal(0, np.radians(2.0) / 60)
        self.t = 0.0
        self.antes = {}
        self.vel = np.zeros(2)
        self.cola = []
        self.n = retardo + 1

    def medir(self, rob, roll, pitch, rumbo, w, fuerza):
        rng = self.rng
        self.t += self.dt
        roll, pitch = np.array([roll, pitch]) + self.sesgo + rng.normal(0, np.radians(0.3), 2)
        rumbo = rumbo + self.deriva * self.t + rng.normal(0, np.radians(0.2))
        w = np.asarray(w) + rng.normal(0, 0.02, 2)
        q = np.round(rob.q() / self.PASO_SERVO) * self.PASO_SERVO
        R = _rz(rumbo) @ _ry(pitch) @ _rx(roll)
        contacto = {l: 10.0 if fuerza[l] > 1.5 else 0.0 for l in fuerza}
        vs, ahora = [], {}
        for l, i in self.idx.items():
            if contacto[l]:
                ahora[l] = (R @ planta(self.piernas[l], q[i]))[:2]
                if l in self.antes:
                    vs.append(-(ahora[l] - self.antes[l]) / self.dt)
        self.antes = ahora
        if vs:
            self.vel = np.mean(vs, axis=0)
        self.cola.append(((roll, pitch, w[0], w[1]), contacto, self.vel.copy(), rumbo))
        self.cola = self.cola[-self.n:]
        return self.cola[0]
