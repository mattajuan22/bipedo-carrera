"""Cuatro marchas para R1 (informes 06 y 07) y su evaluación en MuJoCo.

K1  ZMP clásica: footsteps -> ZMP de referencia -> CdM por control preview (Kajita) -> IK. Con doble apoyo.
K2  Paso rápido (estilo rUNSWift/IKWalk): trayectorias cíclicas de los pies respecto a la pelvis,
    sin doble apoyo, cambio de pie adelantado por contacto, realimentación de la IMU.
K3  Trote: el mismo generador cíclico con fracción de vuelo > 0,5 y empuje vertical en el apoyo.
K4  Tronco activo: K2 + rotación de pelvis con la cadera yaw + braceo opuesto + inclinación según la aceleración.

Todas comparten la realimentación de IMU (torso) sobre tobillos y roll de cadera, y se comandan con una
velocidad hacia adelante que sube en rampa (arranque) hasta v_cmd.
Ángulos internos en radianes; parámetros de usuario en metros, segundos y grados.
"""
import os
import numpy as np
import mujoco
import modelos
import real as piezas_reales
import servo
import terreno
from cinematica import Pierna, ARTIC_PIERNA

DT_CONTROL = 0.01   # 100 Hz
G = 9.81
PESO_SOBRE_PIERNA = 1.75 * G   # N: robot de 2,2 kg menos la pierna que lo sostiene, para compensar el peso (k_peso)

# Parámetros por defecto (punto de partida para CMA-ES). Unidades: m, s, grados.
DEFECTO = {
    "K1": dict(T=0.45, ds=0.25, v=0.20, ancho=0.005, zc=0.21, z0=0.270, h=0.020, x_off=0.0,
               lean=3.0, k_pitch=0.3, k_roll=0.3, k_gp=0.02, k_gr=0.02, k_hr=0.3, brazo=10.0),
    "K2": dict(k_sx=0.0, k_sxd=0.0, k_sy=0.0, k_syd=0.0, T=0.20, r=0.50, v=0.30, ancho=0.005, z0=0.270, h=0.015, x_off=0.0, A_y=0.010,
               fase_y=0.0, lean=4.0, k_pitch=0.3, k_roll=0.3, k_gp=0.02, k_gr=0.02, k_hr=0.3, brazo=10.0),
    "K3": dict(k_sx=0.0, k_sxd=0.0, k_sy=0.0, k_syd=0.0, T=0.16, r=0.62, v=0.45, ancho=0.005, z0=0.265, h=0.018, x_off=0.0, A_y=0.006,
               fase_y=0.0, lean=6.0, empuje=0.006, k_pitch=0.3, k_roll=0.3, k_gp=0.02, k_gr=0.02, k_hr=0.3,
               brazo=10.0, A_brazo=15.0),
    "K4": dict(k_sx=0.0, k_sxd=0.0, k_sy=0.0, k_syd=0.0, T=0.20, r=0.50, v=0.33, ancho=0.005, z0=0.270, h=0.015, x_off=0.0, A_y=0.010,
               fase_y=0.0, lean=3.0, k_pitch=0.3, k_roll=0.3, k_gp=0.02, k_gr=0.02, k_hr=0.3,
               psi=10.0, A_brazo=20.0, codo=15.0, k_acc=1.0, brazo=10.0),
}
CICLICAS = ("K2", "K3", "K4")


def minjerk(s):
    s = np.clip(s, 0.0, 1.0)
    return s ** 3 * (10 - 15 * s + 6 * s * s)


# --------------------------------------------------------------------------------------------
# K1: control preview del ZMP (modelo carro-mesa)
# --------------------------------------------------------------------------------------------
def _ganancias_preview(zc, dt=DT_CONTROL, N=160, Qe=1.0, R=1e-6):
    from scipy.linalg import solve_discrete_are
    A = np.array([[1, dt, dt * dt / 2], [0, 1, dt], [0, 0, 1]])
    B = np.array([[dt ** 3 / 6], [dt * dt / 2], [dt]])
    C = np.array([[1, 0, -zc / G]])
    # sistema aumentado con el error integrado
    Aa = np.block([[np.eye(1), C @ A], [np.zeros((3, 1)), A]])
    Ba = np.vstack([C @ B, B])
    Q = np.zeros((4, 4)); Q[0, 0] = Qe
    P = solve_discrete_are(Aa, Ba, Q, R * np.eye(1))
    K = np.linalg.solve(R + Ba.T @ P @ Ba, Ba.T @ P @ Aa)
    Ki, Kx = K[0, 0], K[0, 1:]
    Ac = Aa - Ba @ K
    X = -Ac.T @ P @ np.array([[1], [0], [0], [0]])
    Gp = [-Ki]
    for _ in range(1, N):
        Gp.append(float((np.linalg.solve(R + Ba.T @ P @ Ba, Ba.T @ X))[0, 0]))
        X = Ac.T @ X
    return A, B, C, Ki, Kx, np.array(Gp)


def plan_k1(p, duracion, t_rampa):
    """Devuelve funciones de tiempo para pies (mundo) y CdM (mundo) de la marcha ZMP."""
    dt = DT_CONTROL
    T, ds = p["T"], p["ds"]
    n = int((duracion + 3.0) / dt)
    t = np.arange(n) * dt
    # Huellas: arranque con 0,8 s de doble apoyo, luego pasos alternos (primero el derecho).
    # Lateral: los pies quedan a ±(sep + ancho) del centro.
    yl = p["sep"] + p["ancho"]
    pies = {1: np.array([0.0, yl]), -1: np.array([0.0, -yl])}
    lado, tk, k = -1, 0.8, 0
    eventos = []   # (t_ini_apoyo_simple, t_fin, lado que vuela, desde, hasta)
    apoyos = []    # (t_ini_apoyo_simple, t_fin, posición del pie de apoyo)
    while tk < t[-1]:
        v = p["v"] * min(1.0, tk / t_rampa)
        paso = v * T
        otro = pies[-lado]
        destino = np.array([otro[0] + (paso if k > 0 else paso / 2), lado * yl])
        a, b = tk + ds * T / 2, tk + T - ds * T / 2
        eventos.append((a, b, lado, pies[lado].copy(), destino))
        apoyos.append((a, b, otro.copy()))
        pies[lado] = destino
        lado, tk, k = -lado, tk + T, k + 1
    # ZMP de referencia: fijo en el pie de apoyo en apoyo simple; transición lineal en doble apoyo
    zmp = np.zeros((n, 2))
    ref_prev, t_prev = np.array([0.0, 0.0]), 0.0
    for (a, b, pos) in apoyos:
        m_ds = (t >= t_prev) & (t < a)
        s = (t[m_ds] - t_prev) / max(a - t_prev, 1e-6)
        zmp[m_ds] = ref_prev + s[:, None] * (pos - ref_prev)
        zmp[(t >= a) & (t < b)] = pos
        ref_prev, t_prev = pos, b
    zmp[t >= t_prev] = ref_prev
    zmp[:, 0] += p["x_off"]
    # Control preview: u = -Ki·Σe - Kx·x - Σ Gd(l)·zmp(k+l)
    A, B, C, Ki, Kx, Gd = _ganancias_preview(p["zc"])
    N = len(Gd)
    zpad = np.vstack([zmp, np.repeat(zmp[-1:], N + 1, axis=0)])
    com = np.zeros((n, 2))
    for eje in range(2):
        x = np.array([zmp[0, eje], 0.0, 0.0])
        e = 0.0
        for i in range(n):
            e += float((C @ x)[0]) - zmp[i, eje]
            u = float(-Ki * e - Kx @ x - Gd @ zpad[i + 1:i + 1 + N, eje])
            x = A @ x + B[:, 0] * u
            com[i, eje] = x[0]
    return dict(t=t, eventos=eventos, com=com, zmp=zmp)


# --------------------------------------------------------------------------------------------
# Controlador
# --------------------------------------------------------------------------------------------
class Controlador:
    def __init__(self, tipo, prm, mp: modelos.Params, duracion, t_rampa=1.5):
        self.tipo, self.p = tipo, {**DEFECTO[tipo], "sep": mp.sep_cadera, **prm}
        self.piernas = {l: Pierna(mp, l) for l in ("izq", "der")}
        self.t_rampa = t_rampa
        self.fase = 0.0
        self.t = 0.0
        self.desvio = {"izq": (0.0, 0.0), "der": (0.0, 0.0)}
        self.ultimo = {"izq": (0.0, 0.0), "der": (0.0, 0.0)}
        self.en_vuelo = {"izq": False, "der": False}
        # Punto 1 (mejora_control): pisada por punto de captura, ritmo que se acelera al perder el
        # equilibrio y espera del contacto al final del vuelo.
        self.cp = (0.0, 0.0)
        self.vel_f = np.zeros(2)
        self.x_trim = 0.0       # corrección lenta del apoyo adelante/atrás para sostener la velocidad pedida (k_vi)
        self.espera = 0.0
        self.bajar = {"izq": 0.0, "der": 0.0}
        self.dz_apoyo = {"izq": 0.0, "der": 0.0}
        # Control de rumbo (mejora_rumbo): cada pie aterriza girado (cadera yaw) y ese giro se deshace durante
        # el apoyo, con lo que el cuerpo gira sobre el pie. theta > 0 gira el cuerpo a la izquierda.
        self.yaw_pie = {"izq": 0.0, "der": 0.0}
        self.yaw_ini = {"izq": 0.0, "der": 0.0}
        self.yaw_apoyo = {"izq": 0.0, "der": 0.0}
        self.vuelo_rumbo = {"izq": False, "der": False}
        self.rumbo_f = 0.0      # rumbo filtrado (media de ~una zancada, quita el vaivén de cada paso)
        self.rumbo_int = 0.0    # integral del rumbo (corrige una tendencia fija a girar)
        self.y_est = 0.0        # desvío lateral estimado integrando la velocidad lateral (odometría)
        self.dif_paso = 0.0     # paso diferencial: >0 alarga el paso izquierdo y acorta el derecho
        if tipo == "K1":
            self.plan = plan_k1(self.p, duracion, t_rampa)

    def v_cmd(self, t):
        return self.p["v"] * min(1.0, max(0.0, t) / self.t_rampa)

    def _pies_ciclicos(self, t, imu):
        """Trayectorias cíclicas de los pies (marco de la pelvis sin girar).
        Ajuste de pisada (estilo Raibert / capture step): el pie en vuelo cae más adelante o más afuera según
        la inclinación y la velocidad angular del torso; ese desvío se conserva y se reparte durante el apoyo."""
        p = self.p
        T, r = p["T"], p["r"]
        v = self.v_cmd(t)
        S_base = v * (1 - r) * 2 * T                 # recorrido del pie de apoyo respecto a la pelvis
        roll, pitch, wr, wp = imu
        dx = p.get("k_sx", 0.0) * pitch + p.get("k_sxd", 0.0) * wp
        dy = p.get("k_sy", 0.0) * roll + p.get("k_syd", 0.0) * wr
        lim_x, lim_y = 0.04, 0.03
        if p.get("mejora_control"):
            dx += p.get("k_cp", 0.0) * self.cp[0]
            dy += p.get("k_cpy", 0.0) * self.cp[1]
            lim_x, lim_y = 0.05, 0.04
        dx, dy = float(np.clip(dx, -lim_x, lim_x)), float(np.clip(dy, -lim_y, lim_y))
        out = {}
        for lado, off in (("izq", 0.0), ("der", 0.5)):
            u = (self.fase + off) % 1.0
            s_y = 1 if lado == "izq" else -1
            S = S_base * (1 + s_y * self.dif_paso)
            y0 = s_y * (p["sep"] + p["ancho"])
            if u < 1 - r:
                if self.en_vuelo[lado]:                # acaba de aterrizar: guardar el desvío de la pisada
                    self.desvio[lado] = self.ultimo[lado]
                    self.dz_apoyo[lado] = self.bajar[lado]
                    self.bajar[lado] = 0.0
                    self.en_vuelo[lado] = False
                s = u / (1 - r)
                ox, oy = self.desvio[lado]
                x = (S / 2 + ox) - (S + ox) * s
                y = y0 + oy * (1 - s)
                z = -p["z0"] - p.get("empuje", 0.0) * np.sin(np.pi * s) - self.dz_apoyo[lado] * (1 - s)
                apoyo = True
            else:
                self.en_vuelo[lado] = True
                s = (u - (1 - r)) / r
                ox, oy = self.desvio[lado]
                ini_x, ini_y = -S / 2, y0
                fin_x, fin_y = S / 2 + dx, y0 + dy
                k = minjerk(s)
                x = ini_x + (fin_x - ini_x) * k
                y = ini_y + (fin_y - ini_y) * k
                self.ultimo[lado] = (dx, dy)
                z = -p["z0"] + p["h"] * np.sin(np.pi * s) ** 2 - self.bajar[lado]
                apoyo = False
            y -= p["A_y"] * np.sin(2 * np.pi * (self.fase + p["fase_y"]))
            out[lado] = (np.array([x + p["x_off"] + self.x_trim, y, z]), apoyo, u)
        return out

    def _pies_k1(self, t):
        p, pl = self.p, self.plan
        i = min(int(t / DT_CONTROL), len(pl["t"]) - 1)
        com = pl["com"][i]
        yl = p["sep"] + p["ancho"]
        pos = {1: np.array([0.0, yl]), -1: np.array([0.0, -yl])}
        alto = {1: 0.0, -1: 0.0}
        apoyo = {1: True, -1: True}
        for (a, b, lado, desde, hasta) in pl["eventos"]:
            if t < a:
                break
            if t >= b:
                pos[lado] = np.array(hasta)
                continue
            s = (t - a) / (b - a)
            pos[lado] = np.array(desde) + minjerk(s) * (np.array(hasta) - np.array(desde))
            alto[lado] = p["h"] * np.sin(np.pi * s) ** 2
            apoyo[lado] = False
        out = {}
        for lado, sg in (("izq", 1), ("der", -1)):
            rel = pos[sg] - com
            out[lado] = (np.array([rel[0], rel[1], -p["z0"] + alto[sg]]), apoyo[sg], 0.0)
        return out

    def _giro_pies(self, rumbo):
        """Giro de cada pie respecto a la pelvis (rad) para mantener el rumbo 0 (el de la salida)."""
        p = self.p
        k, ki = p.get("k_rumbo", 0.0), p.get("ki_rumbo", 0.0)
        lim = np.radians(p.get("giro_max", 8.0))
        a = min(1.0, DT_CONTROL / (2 * p["T"]))
        self.rumbo_f += a * (rumbo - self.rumbo_f)
        # volver a la línea de salida: el rumbo deseado apunta hacia y = 0 según el desvío estimado
        self.y_est += float(self.vel_f[1]) * DT_CONTROL
        ref = float(np.clip(-p.get("k_y", 0.0) * self.y_est, -np.radians(15), np.radians(15)))
        err = self.rumbo_f - ref
        self.rumbo_int = float(np.clip(self.rumbo_int + err * DT_CONTROL, -0.5, 0.5))
        if p.get("modo_rumbo", "paso") == "paso":
            # paso diferencial: u = k·rumbo (rad) + ki·integral, como fracción del largo de paso
            self.dif_paso = float(np.clip(p.get("signo_rumbo", 1.0) * (k * self.rumbo_f + ki * self.rumbo_int)
                                          + p.get("dif_fijo", 0.0), -p.get("dif_max", 0.4), p.get("dif_max", 0.4)))
            return {"izq": 0.0, "der": 0.0}
        theta = float(np.clip(-k * err - ki * self.rumbo_int + np.radians(p.get("giro_fijo", 0.0)), -lim, lim))
        r = p["r"]
        for lado, off in (("izq", 0.0), ("der", 0.5)):
            u = (self.fase + off) % 1.0
            if u < 1 - r:                                    # apoyo: deshacer el giro de la pisada
                if self.vuelo_rumbo[lado]:
                    self.yaw_apoyo[lado] = self.yaw_pie[lado]
                    self.vuelo_rumbo[lado] = False
                self.yaw_pie[lado] = self.yaw_apoyo[lado] * (1 - u / (1 - r))
            else:                                            # vuelo: girar el pie hacia theta
                if not self.vuelo_rumbo[lado]:
                    self.yaw_ini[lado] = self.yaw_pie[lado]
                    self.vuelo_rumbo[lado] = True
                s = (u - (1 - r)) / r
                self.yaw_pie[lado] = self.yaw_ini[lado] + (theta - self.yaw_ini[lado]) * minjerk(s)
        return dict(self.yaw_pie)

    def objetivos(self, t, imu, contactos, vel=None, rumbo=0.0):
        """imu: (roll, pitch, w_roll, w_pitch) del torso. contactos: {'izq': N, 'der': N}.
        vel: velocidad horizontal del torso (m/s, marco del mundo), solo para mejora_control.
        Devuelve dict nombre_articulación -> grados."""
        p = self.p
        if p.get("t_pred"):
            # compensar el atraso: suponer que el torso siguió girando t_pred segundos a la velocidad medida
            roll, pitch, wr, wp = imu
            imu = (roll + p["t_pred"] * wr, pitch + p["t_pred"] * wp, wr, wp)
        ritmo, sostener = 1.0, False
        if self.tipo in CICLICAS and p.get("mejora_control"):
            if vel is not None:
                a = min(1.0, DT_CONTROL / 0.05)
                self.vel_f = (1 - a) * self.vel_f + a * np.asarray(vel, float)
            raiz = np.sqrt(0.22 / G)              # altura aproximada del centro de masa
            self.cp = ((self.vel_f[0] - self.v_cmd(t)) * raiz, self.vel_f[1] * raiz)
            if p.get("k_vi"):
                self.x_trim = float(np.clip(self.x_trim + p["k_vi"] * (self.vel_f[0] - self.v_cmd(t)) * DT_CONTROL, -0.02, 0.02))
            err = np.hypot(*self.cp)
            ritmo = 1.0 + p.get("k_t", 0.0) * min(err / 0.03, 1.0)
            # esperar el contacto: si el pie en vuelo llega al final sin tocar, se baja hasta 12 mm
            r = p["r"]
            for lado, off in (("izq", 0.0), ("der", 0.5)):
                u = (self.fase + off) % 1.0
                if u >= 1 - r and (u - (1 - r)) / r > 0.95 and contactos[lado] < 3.0 \
                        and self.espera < p.get("espera_max", 0.3) * p["T"]:
                    sostener = True
                    self.espera += DT_CONTROL
                    self.bajar[lado] = min(self.espera * 0.15, 0.012)
            if not sostener:
                self.espera = 0.0
        if self.tipo in CICLICAS:
            # cambio de pie adelantado por contacto (solo sin fase de vuelo)
            if p["r"] <= 0.5:
                for lado, off in (("izq", 0.0), ("der", 0.5)):
                    u = (self.fase + off) % 1.0
                    if u > 1 - p["r"] + 0.75 * p["r"] and contactos[lado] > 3.0:
                        self.fase = (1.0 - off) % 1.0
            pies = self._pies_ciclicos(t, imu)
            if not sostener:
                self.fase = (self.fase + ritmo * DT_CONTROL / (2 * p["T"])) % 1.0
        else:
            pies = self._pies_k1(t)
        roll, pitch, wr, wp = imu
        lean = np.radians(p["lean"])
        if self.tipo == "K4":
            a = p["v"] / self.t_rampa if t < self.t_rampa else 0.0
            lean += p["k_acc"] * np.arctan(a / G)
        psi = np.radians(p.get("psi", 0.0)) * (-np.cos(2 * np.pi * self.fase)) if self.tipo == "K4" else 0.0
        giro = self._giro_pies(rumbo) if (self.tipo in CICLICAS and p.get("mejora_rumbo")) else {"izq": 0.0, "der": 0.0}
        q = {}
        for lado, (pos, apoyo, u) in pies.items():
            # inclinación del torso: rotar los objetivos de los pies alrededor de la cadera
            c, s = np.cos(lean), np.sin(lean)
            pr = np.array([c * pos[0] - s * pos[2], pos[1], s * pos[0] + c * pos[2]])
            # rotación de pelvis (K4): pies en el marco girado
            cy, sy = np.cos(-psi), np.sin(-psi)
            pr = np.array([cy * pr[0] - sy * pr[1], sy * pr[0] + cy * pr[1], pr[2]])
            pitch_pie = -lean
            roll_pie = 0.0
            if apoyo:
                pitch_pie += p["k_pitch"] * pitch + p["k_gp"] * wp
                roll_pie += p["k_roll"] * roll + p["k_gr"] * wr
            ang = self.piernas[lado].ik_planta(pr, yaw=-psi + giro[lado], pitch_pie=pitch_pie, roll_pie=roll_pie)
            ang[1] += p["k_hr"] * roll * (1 if apoyo else 0)
            if p.get("k_peso") and self.tipo in CICLICAS:
                # compensar el peso: el servo cede par/kp bajo carga, así que la orden se adelanta esa cantidad
                r = p["r"]
                s = u / (1 - r) if apoyo else 0.0
                parte = np.clip(min(s, 1 - s) / 0.12, 0, 1) if apoyo else 0.0
                arriba = np.array([-np.sin(pitch), np.cos(pitch) * np.sin(roll), np.cos(pitch) * np.cos(roll)])
                par = piezas_reales.par_apoyo(self.piernas[lado], ang, parte * PESO_SOBRE_PIERNA, arriba)
                ang = ang + p["k_peso"] * par / servo.STS3215.kp
            for n, v in zip(ARTIC_PIERNA, ang):
                q[f"{n}_{lado}"] = np.degrees(v)
        # brazos
        A_b = p.get("A_brazo", 0.0) if self.tipo in ("K3", "K4") else 0.0
        osc = np.cos(2 * np.pi * self.fase) if self.tipo in CICLICAS else 0.0
        q["hombro_pitch_izq"] = -A_b * osc
        q["hombro_pitch_der"] = A_b * osc
        q["hombro_roll_izq"] = q["hombro_roll_der"] = p["brazo"]
        q["codo_izq"] = q["codo_der"] = p.get("codo", 15.0)
        return q


# --------------------------------------------------------------------------------------------
# Evaluación
# --------------------------------------------------------------------------------------------
HF_DIR = "/tmp/adoquin_marcha"
# "adoquin": el terreno brusco del informe 03 (juntas 5–15 mm, 5–10 mm de hondo, desnivel ±5 mm, inclinación 1,5°).
# "adoquin_suave": adoquín bien colocado y algo gastado (juntas 3–8 mm, 2–4 mm de hondo, desnivel ±2 mm, 0,75°).
TERRENOS = {
    "adoquin": dict(),
    "adoquin_suave": dict(junta=(0.003, 0.008), prof=(0.002, 0.004), desnivel=0.002, incl_max=0.75),
}


def hfield(semilla, suelo="adoquin"):
    os.makedirs(HF_DIR, exist_ok=True)
    pref = "adoquin" if suelo == "adoquin" else suelo
    ruta = f"{HF_DIR}/{pref}_{semilla}.bin"
    tam_ruta = ruta + ".tam"
    if not os.path.exists(tam_ruta):
        H = terreno.generar(lado=4.0, semilla=semilla, **TERRENOS[suelo])
        tam = terreno.guardar(H, ruta + ".tmp")
        os.replace(ruta + ".tmp", ruta)
        with open(tam_ruta, "w") as f:
            f.write(" ".join(map(str, tam)))
    tam = tuple(float(v) for v in open(tam_ruta).read().split())
    return ruta, tam


def ubicar_en_adoquin(rob, rng, x_ini, intentos=60):
    """Pone al robot de pie sobre el adoquín como lo haría una persona en la línea de salida:
    entre varias posiciones cercanas elige la que deja los dos pies más parejos, y lo apoya encima."""
    m, d = rob.m, rob.d
    nr, nc = m.hfield_nrow[0], m.hfield_ncol[0]
    sx, sy, elev, _ = m.hfield_size[0]
    H = m.hfield_data.reshape(nr, nc) * elev
    rel = {l: d.site(f"planta_{l}").xpos[:2] - d.qpos[:2] for l in ("izq", "der")}
    mejor = None
    for _ in range(intentos):
        x, y = x_ini + rng.uniform(-0.1, 0.1), rng.uniform(-0.2, 0.2)
        alturas = []
        for l in ("izq", "der"):
            cx, cy = np.array([x, y]) + rel[l]
            i0 = int((cy - 0.035 + sy) / (2 * sy) * (nr - 1)); i1 = int((cy + 0.035 + sy) / (2 * sy) * (nr - 1))
            j0 = int((cx - 0.06 + sx) / (2 * sx) * (nc - 1)); j1 = int((cx + 0.06 + sx) / (2 * sx) * (nc - 1))
            alturas.append(H[i0:i1 + 1, j0:j1 + 1])
        tope = max(a.max() for a in alturas)
        disp = sum(np.percentile(a, 90) - np.percentile(a, 10) for a in alturas)
        if mejor is None or disp < mejor[0]:
            mejor = (disp, x, y, tope)
    _, x, y, tope = mejor
    d.qpos[0], d.qpos[1] = x, y
    mujoco.mj_forward(m, d)
    zmin = min(d.site(f"planta_{l}").xpos[2] for l in ("izq", "der"))
    d.qpos[2] += tope - zmin + 0.002
    mujoco.mj_forward(m, d)


def mecanismo_rodilla(rob, n=1.4, k_res=0.0, q_res_grados=0.0):
    """Punto 3: biela que multiplica la fuerza del servo de rodilla por n (y divide su velocidad por n),
    más un resorte paralelo de un solo lado que ayuda a extender la rodilla cuando pasa de q_res.
    Vista desde la articulación: par ×n, velocidad sin carga ÷n, ganancias e inercia del rotor ×n²,
    fricción ×n (supuesto: la biela no agrega pérdidas propias)."""
    m = rob.m
    idx = np.array([rob.idx("rodilla_izq"), rob.idx("rodilla_der")])
    rob.tau_b[idx] *= n
    rob.tau_n[idx] *= n
    rob.w0[idx] /= n
    rob.kp[idx] *= n * n
    rob.kd[idx] *= n * n
    for i in idx:
        dof = rob.vadr[i]
        m.dof_armature[dof] *= n * n
        m.dof_damping[dof] *= n * n
        m.dof_frictionloss[dof] *= n
    if k_res > 0:
        rob.resorte = (idx, k_res, np.radians(q_res_grados))


def _ids_pie(m, lado):
    ids = set()
    for b in range(m.nbody):
        n = m.body(b).name
        if n in (f"pie_{lado}", f"dedo_{lado}"):
            ids.add(b)
    return ids


def correr(tipo, prm=None, pie="P0", suelo="plano", semilla=0, duracion=8.0, empujon=None, registrar=False,
           specs=None, al_paso=None, real=None, mallas=""):
    """Corre una marcha y devuelve métricas. al_paso(rob, t) se llama en cada paso de control (para grabar).
    real: condiciones de las piezas reales (real.condiciones()); None deja el modelo de los informes 09 y 10.
    mallas: carpeta con las mallas del CAD, solo para dibujar."""
    prm = prm or {}
    es_ado = suelo.startswith("adoquin")
    mp_kw = dict(candidato="R1", pie=pie, suelo="adoquin" if es_ado else suelo)
    if prm.get("torsion_pie"):
        mp_kw["torsion_pie"] = float(prm["torsion_pie"])
    if real:
        mp_kw.update(piezas_reales.params_modelo(real), mallas=mallas)
        specs = specs or piezas_reales.specs(real)
    x_ini = 0.0
    if es_ado:
        ruta, tam = hfield(semilla, suelo)
        mp_kw.update(hfield_archivo=ruta, hfield_tam=tam)
        x_ini = -1.7
    mp = modelos.Params(**mp_kw)
    rob = servo.Robot(modelos.generar(mp), specs=specs)
    if prm.get("mejora_rodilla"):
        mecanismo_rodilla(rob, prm.get("n_rod", 1.4), prm.get("k_res", 0.0), prm.get("q_res", 0.0))
    m, d = rob.m, rob.d
    rob.recortar = bool(real and real["servos"])
    if real:
        piezas_reales.ajustar_servos(rob, real)
        if prm.get("kd_servo"):          # ganancia D del servo, que se puede configurar
            rob.kd[~rob.pasiva] = prm["kd_servo"]
    ctl = Controlador(tipo, {**prm, "sep": mp.sep_cadera}, mp, duracion)
    rng = np.random.default_rng(semilla)
    # pose inicial
    q0 = ctl.objetivos(0.0, (0, 0, 0, 0), {"izq": 10, "der": 10})
    ctl.fase = 0.0
    rob.fijar_pose(q0)
    if es_ado:
        ubicar_en_adoquin(rob, rng, x_ini)
    else:
        d.qpos[0] = x_ini
        mujoco.mj_forward(m, d)
    rob.paso(250)
    ids = {l: _ids_pie(m, l) for l in ("izq", "der")}
    n_sub = int(round(DT_CONTROL / m.opt.timestep))
    sensores = None
    if real and real["sensores"]:
        sensores = piezas_reales.Sensores(rob, mp, np.random.default_rng([semilla, 7]), DT_CONTROL, real["retardo"])
    peso = m.body_subtreemass[1] * G
    pico, sobre, tau2 = (np.zeros(len(rob.nombres)) for _ in range(3))   # por servo
    t = 0.0
    x0 = d.subtree_com[1][0]
    i_rod = [rob.idx("rodilla_izq"), rob.idx("rodilla_der")]
    i_cp = [rob.idx("cadera_pitch_izq"), rob.idx("cadera_pitch_der")]
    activos = ~rob.pasiva
    pico_rod, sobre_nom, i2t, yaw_osc = 0.0, 0.0, 0.0, []
    desliz = 0.0
    t_aire, n_ctl = 0, 0
    id_pie = {l: m.body(f"pie_{l}").id for l in ("izq", "der")}
    hist = []
    cayo, t_caida = False, None
    x_medida = None
    f = np.zeros(6)
    while t < duracion:
        # sensores
        R = d.xmat[rob.id_torso].reshape(3, 3)
        roll = np.arctan2(R[2, 1], R[2, 2])
        pitch = np.arctan2(-R[2, 0], np.hypot(R[2, 1], R[2, 2]))
        w = d.qvel[3:6]
        cont = {"izq": 0.0, "der": 0.0}
        for k in range(d.ncon):
            c = d.contact[k]
            for lado in ("izq", "der"):
                if m.geom_bodyid[c.geom1] in ids[lado] or m.geom_bodyid[c.geom2] in ids[lado]:
                    mujoco.mj_contactForce(m, d, k, f)
                    cont[lado] += abs(f[0])
        rumbo = np.arctan2(R[1, 0], R[0, 0])   # en el robot: integrando el giróscopo de la IMU
        if sensores is not None:
            imu, toca, vel_est, rumbo_est = sensores.medir(rob, roll, pitch, rumbo, w[:2], cont)
            q = ctl.objetivos(t, imu, toca, vel=vel_est, rumbo=rumbo_est)
        else:
            q = ctl.objetivos(t, (roll, pitch, w[0], w[1]), cont, vel=d.qvel[0:2], rumbo=rumbo)
        rob.poner_objetivo(q)
        if empujon is not None and abs(t - empujon[0]) < 0.1:
            d.xfrc_applied[rob.id_torso, :3] = empujon[1]
        else:
            d.xfrc_applied[rob.id_torso, :3] = 0
        for _ in range(n_sub):
            rob.paso()
            a = np.abs(rob.tau)
            pico = np.maximum(pico, a)
            sobre += (a > rob.tau_n) * m.opt.timestep
            tau2 += a * a * m.opt.timestep
            pico_rod = max(pico_rod, a[i_rod].max())
            sobre_nom += np.sum(a[i_rod] > rob.tau_n[i_rod]) * m.opt.timestep / 2
            i2t += np.sum((a[activos] / rob.tau_b[activos]) ** 2) * m.opt.timestep
        t += DT_CONTROL
        for lado in ("izq", "der"):
            if cont[lado] > 0.5 * peso:
                vel = np.zeros(6)
                mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, id_pie[lado], vel, 0)
                desliz += np.hypot(vel[3], vel[4]) * DT_CONTROL
        n_ctl += 1
        if t > 3.0 and cont["izq"] < 0.5 and cont["der"] < 0.5:
            t_aire += 1
        if al_paso is not None:
            al_paso(rob, t)
        yaw = np.arctan2(R[1, 0], R[0, 0])
        if t >= 3.0 and x_medida is None:
            x_medida = (d.subtree_com[1][0], t)
        if t >= 3.0:
            yaw_osc.append(yaw)
        if registrar:
            hist.append(dict(t=t, x=float(d.subtree_com[1][0]), y=float(d.subtree_com[1][1]),
                             z=float(d.subtree_com[1][2]), roll=float(roll), pitch=float(pitch), yaw=float(yaw),
                             ci=cont["izq"], cd=cont["der"], qpos=d.qpos.copy()))
        if R[2, 2] < 0.5 or d.subtree_com[1][2] < 0.10:
            cayo, t_caida = True, t
            break
    xf = d.subtree_com[1][0]
    if x_medida is not None and t > x_medida[1] + 0.5:
        v_media = (xf - x_medida[0]) / (t - x_medida[1])
    else:
        v_media = 0.0
    yaw_osc = np.array(yaw_osc) if yaw_osc else np.zeros(1)
    return dict(cayo=cayo, t_caida=t_caida, t=t, distancia=float(xf - x0), v_media=float(v_media),
                deriva_y=float(d.subtree_com[1][1]), rumbo_final=float(np.degrees(yaw_osc[-1])),
                oscil_rumbo=float(np.degrees(np.std(np.diff(yaw_osc)) * 100) if len(yaw_osc) > 2 else 0.0),
                deslizamiento=float(desliz), frac_vuelo=float(t_aire / max(n_ctl - 300, 1)), pico_rodilla=float(pico_rod), t_rodilla_sobre_nominal=float(sobre_nom), i2t=float(i2t / max(t, 1e-3)),
                protecciones=int(rob.n_protecciones.sum()), pico_por_servo=dict(zip(rob.nombres, pico.round(3).tolist())),
                sobre_nominal_por_servo=dict(zip(rob.nombres, (sobre / max(t, 1e-3)).round(3).tolist())),
                rms_por_servo=dict(zip(rob.nombres, np.sqrt(tau2 / max(t, 1e-3)).round(3).tolist())),
                hist=hist if registrar else None)
