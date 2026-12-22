"""Modelo de servo de bus serial y controlador de bajo nivel.

Supuestos del STS3215 a 12 V (por confirmar en el banco de pruebas):
- par de bloqueo 2,94 N·m (30 kg·cm), par nominal 0,98 N·m (10 kg·cm)
- velocidad sin carga ~5,2 rad/s (0,2 s / 60°)
- curva par-velocidad lineal: tau_max(w) = tau_bloqueo * (1 - |w| / w0)
- control interno P con ganancia kp y amortiguamiento kd
Fricción y armadura del rotor están en el MJCF (clase "servo").
"""
from dataclasses import dataclass, replace
import numpy as np
import mujoco


@dataclass
class ServoSpec:
    tau_bloqueo: float = 2.94
    tau_nominal: float = 0.98
    w0: float = 5.2
    kp: float = 20.0
    kd: float = 0.4
    # Protección por sobrecarga: más de t_prot segundos seguidos sobre frac_prot del par de bloqueo y el servo
    # baja a frac_segura hasta que se le pide menos que eso. t_prot = 0 la desactiva.
    t_prot: float = 0.0
    frac_prot: float = 0.8
    frac_segura: float = 0.2


STS3215 = ServoSpec()
STS3250 = ServoSpec(tau_bloqueo=4.9, tau_nominal=1.57, w0=4.7)

# Valores de las piezas reales (informe 12), a 12 V. Los de arriba se dejan para repetir los informes 09 y 10.
STS3215_REAL = ServoSpec(w0=4.7, t_prot=2.0)
STS3250_REAL = ServoSpec(tau_bloqueo=4.9, tau_nominal=1.57, w0=7.9, t_prot=2.0)


def con_bateria_baja(s: ServoSpec, k=4.2 / 4.7):
    """Con menos tensión bajan en la misma proporción el par de bloqueo y la velocidad sin carga."""
    return replace(s, tau_bloqueo=s.tau_bloqueo * k, w0=s.w0 * k)


class Robot:
    """Envuelve modelo y datos; aplica el modelo de servo como par en cada paso."""

    def __init__(self, xml: str, specs: dict | None = None, defecto: ServoSpec = STS3215):
        self.m = mujoco.MjModel.from_xml_string(xml)
        import modelos
        modelos.asignar_choques(self.m, internos="choques_internos=False" not in xml)
        self.d = mujoco.MjData(self.m)
        # Las articulaciones juego_* (holgura de los engranajes) no tienen motor ni aparecen en nombres
        todas = {self.m.joint(i).name: i for i in range(1, self.m.njnt)}
        self.nombres = [n for n in todas if not n.startswith("juego_")]
        ids = np.array([todas[n] for n in self.nombres])
        self.qadr = self.m.jnt_qposadr[ids]
        self.vadr = self.m.jnt_dofadr[ids]
        self.rango = np.where(self.m.jnt_limited[ids][:, None], self.m.jnt_range[ids], [-np.inf, np.inf])
        self.i_juego = np.array([i for i, n in enumerate(self.nombres) if "juego_" + n in todas], dtype=int)
        jj = np.array([todas["juego_" + self.nombres[i]] for i in self.i_juego], dtype=int)
        self.qadr_juego, self.vadr_juego = self.m.jnt_qposadr[jj], self.m.jnt_dofadr[jj]
        self.recortar = False    # True: como el servo real, ninguna orden sale del recorrido de la articulación
        specs = specs or {}
        sp = [next((v for k, v in specs.items() if n.startswith(k)), defecto) for n in self.nombres]
        self.tau_b = np.array([s.tau_bloqueo for s in sp])
        self.tau_n = np.array([s.tau_nominal for s in sp])
        self.w0 = np.array([s.w0 for s in sp])
        self.kp = np.array([s.kp for s in sp])
        self.kd = np.array([s.kd for s in sp])
        self.t_prot = np.array([s.t_prot for s in sp])
        self.frac_prot = np.array([s.frac_prot for s in sp])
        self.frac_segura = np.array([s.frac_segura for s in sp])
        self.t_sobre = np.zeros(len(sp))               # tiempo seguido por encima del umbral
        self.protegido = np.zeros(len(sp), bool)
        self.n_protecciones = np.zeros(len(sp), int)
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
        if self.recortar:
            self.objetivo = np.clip(self.objetivo, self.rango[:, 0], self.rango[:, 1])

    def q(self):
        """Ángulo a la salida del servo (donde está su sensor), con la holgura incluida."""
        q = self.d.qpos[self.qadr]
        if len(self.i_juego):
            q[self.i_juego] += self.d.qpos[self.qadr_juego]
        return q

    def qd(self):
        w = self.d.qvel[self.vadr]
        if len(self.i_juego):
            w[self.i_juego] += self.d.qvel[self.vadr_juego]
        return w

    def _proteger(self, pedido, tmax):
        """Limita el par de los servos en protección y actualiza sus relojes."""
        dt = self.m.opt.timestep
        activa = self.t_prot > 0
        self.protegido &= np.abs(pedido) > self.frac_segura * self.tau_b
        sobre = activa & (np.minimum(np.abs(pedido), tmax) > self.frac_prot * self.tau_b)
        self.t_sobre = np.where(sobre, self.t_sobre + dt, 0.0)
        salta = activa & ~self.protegido & (self.t_sobre > self.t_prot)
        self.n_protecciones += salta
        self.protegido |= salta
        return np.where(self.protegido, np.minimum(tmax, self.frac_segura * self.tau_b), tmax)

    def paso(self, n=1):
        for _ in range(n):
            q, w = self.q(), self.qd()
            tau = self.kp * (self.objetivo - q) - self.kd * w
            w_motor = self.d.qvel[self.vadr] if len(self.i_juego) else w
            tmax = self.tau_b * np.clip(1 - np.abs(w_motor) / self.w0, 0.0, 1.0) * self.limite
            if self.t_prot.any():
                tmax = self._proteger(tau, tmax)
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
