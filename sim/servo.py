"""Modelo de servo de bus serial y controlador de bajo nivel.

Supuestos del STS3215 a 12 V (por confirmar en el banco de pruebas):
- par de bloqueo 2,94 N·m (30 kg·cm), par nominal 0,98 N·m (10 kg·cm)
- velocidad sin carga ~5,2 rad/s (0,2 s / 60°)
- curva par-velocidad lineal: tau_max(w) = tau_bloqueo * (1 - |w| / w0)
- control interno P con ganancia kp y amortiguamiento kd
Fricción y armadura del rotor están en el MJCF (clase "servo").
"""
from dataclasses import dataclass
import numpy as np
import mujoco


@dataclass
class ServoSpec:
    tau_bloqueo: float = 2.94
    tau_nominal: float = 0.98
    w0: float = 5.2
    kp: float = 20.0
    kd: float = 0.4


STS3215 = ServoSpec()
STS3250 = ServoSpec(tau_bloqueo=4.9, tau_nominal=1.57, w0=4.7)


class Robot:
    """Envuelve modelo y datos; aplica el modelo de servo como par en cada paso."""

    def __init__(self, xml: str, specs: dict | None = None, defecto: ServoSpec = STS3215):
        self.m = mujoco.MjModel.from_xml_string(xml)
        import modelos
        modelos.asignar_choques(self.m, internos="choques_internos=False" not in xml)
        self.d = mujoco.MjData(self.m)
        self.nombres = [self.m.joint(i).name for i in range(1, self.m.njnt)]
        self.qadr = np.array([self.m.jnt_qposadr[i] for i in range(1, self.m.njnt)])
        self.vadr = np.array([self.m.jnt_dofadr[i] for i in range(1, self.m.njnt)])
        specs = specs or {}
        sp = [next((v for k, v in specs.items() if n.startswith(k)), defecto) for n in self.nombres]
        self.tau_b = np.array([s.tau_bloqueo for s in sp])
        self.tau_n = np.array([s.tau_nominal for s in sp])
        self.w0 = np.array([s.w0 for s in sp])
        self.kp = np.array([s.kp for s in sp])
        self.kd = np.array([s.kd for s in sp])
        # Articulaciones pasivas (dedo del pie): sin servo, solo su resorte del MJCF
        self.pasiva = np.array([n.startswith("dedo") for n in self.nombres])
        self.kp[self.pasiva] = 0.0
        self.kd[self.pasiva] = 0.0
        self.tau_b[self.pasiva] = 0.0
        self.tau_n[self.pasiva] = 1.0
        self.limite = np.ones(len(sp))   # fracción del par de bloqueo permitida (límite de par por software)
        self.objetivo = np.zeros(len(sp))
        self.tau = np.zeros(len(sp))
        self.id_torso = self.m.body("torso").id
        # Resorte paralelo opcional (mecanismo de rodilla): índices, rigidez N·m/rad, ángulo de inicio rad.
        # Es de un solo lado: solo empuja hacia la extensión cuando la articulación pasa de q_ini.
        self.resorte = None
        self.tau_resorte = np.zeros(len(sp))

    def idx(self, nombre):
        return self.nombres.index(nombre)

    def poner_objetivo(self, pose: dict):
        for k, v in pose.items():
            for i, n in enumerate(self.nombres):
                if n == k or n.startswith(k + "_"):
                    self.objetivo[i] = np.deg2rad(v)

    def q(self):
        return self.d.qpos[self.qadr]

    def qd(self):
        return self.d.qvel[self.vadr]

    def paso(self, n=1):
        for _ in range(n):
            q, w = self.q(), self.qd()
            tau = self.kp * (self.objetivo - q) - self.kd * w
            tmax = self.tau_b * np.clip(1 - np.abs(w) / self.w0, 0.0, 1.0) * self.limite
            self.tau = np.clip(tau, -tmax, tmax)
            total = self.tau
            if self.resorte is not None:
                idx, k, q_ini = self.resorte
                self.tau_resorte[:] = 0.0
                self.tau_resorte[idx] = -k * np.clip(q[idx] - q_ini, 0.0, None)
                total = self.tau + self.tau_resorte
            self.d.qfrc_applied[self.vadr] = total
            mujoco.mj_step(self.m, self.d)

    def fijar_pose(self, pose: dict, altura=None):
        """Pone las articulaciones en la pose (sin dinámica) y apoya los pies en el suelo."""
        self.poner_objetivo(pose)
        self.d.qpos[self.qadr] = self.objetivo
        self.d.qvel[:] = 0
        mujoco.mj_forward(self.m, self.d)
        if altura is None:
            zmin = min(self.d.site(f"planta_{l}").xpos[2] for l in ("izq", "der"))
            self.d.qpos[2] -= zmin - 0.001
        else:
            self.d.qpos[2] = altura
        mujoco.mj_forward(self.m, self.d)

    # Orientación del torso
    def ejes_torso(self):
        R = self.d.xmat[self.id_torso].reshape(3, 3)
        return R[:, 0], R[:, 1], R[:, 2]   # adelante, izquierda, arriba (en el mundo)

    def inclinacion(self):
        _, _, arriba = self.ejes_torso()
        return np.degrees(np.arccos(np.clip(arriba[2], -1, 1)))

    def postura(self):
        adelante, izq, arriba = self.ejes_torso()
        if arriba[2] > 0.7:
            return "erguido"
        if adelante[2] < -0.7:
            return "boca abajo"
        if adelante[2] > 0.7:
            return "boca arriba"
        if abs(izq[2]) > 0.7:
            return "de lado"
        return "intermedia"
