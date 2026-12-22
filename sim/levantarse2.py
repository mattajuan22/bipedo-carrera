"""Segunda ronda: rutinas de levantarse por etapas, con poses como diccionarios (permiten asimetría)
y choques internos activos. Ruta boca abajo inspirada en el informe 05 (mesa -> V invertida -> desplegar)."""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import mujoco
import modelos, servo, poses, terreno
import real as piezas_reales
from levantarse import acostar, HF

AJUSTES = {"cadera_max": 140.0}
REAL = None    # condiciones de las piezas reales (real.condiciones()); None deja el modelo de la segunda ronda


def archivo_suelo(suelo):
    """Mapa de alturas de cada terreno. "adoquin" es el brusco y "adoquin_suave" el del informe 10."""
    return HF if suelo in ("plano", "adoquin") else HF.replace(".bin", f"_{suelo}.bin")


def preparar_suelos(semilla=2, lado=1.0):
    import marcha
    for suelo, kw in marcha.TERRENOS.items():
        terreno.guardar(terreno.generar(semilla=semilla, lado=lado, **kw), archivo_suelo(suelo))


def nuevo(cand="R1", suelo="plano", **kw):
    ajustes, specs = {**AJUSTES, **kw}, None
    if REAL:
        ajustes = {**ajustes, "pie": "P2", **piezas_reales.params_modelo(REAL)}
        specs = piezas_reales.specs(REAL)
    p = modelos.Params(candidato=cand, suelo="plano" if suelo == "plano" else "adoquin",
                       hfield_archivo=archivo_suelo(suelo), **ajustes)
    r = servo.Robot(modelos.generar(p), specs=specs)
    r.recortar = bool(REAL and REAL["servos"])
    return r


def fuerzas_contacto(r):
    """Suma de fuerza normal por grupo: pies, manos, rodillas/otros."""
    out = {"pies": 0.0, "manos": 0.0, "otros": 0.0}
    f6 = np.zeros(6)
    for i in range(r.d.ncon):
        c = r.d.contact[i]
        if r.m.geom_bodyid[c.geom1] != 0 and r.m.geom_bodyid[c.geom2] != 0:
            continue
        g = c.geom2 if r.m.geom_bodyid[c.geom1] == 0 else c.geom1
        b = r.m.body(r.m.geom_bodyid[g]).name
        mujoco.mj_contactForce(r.m, r.d, i, f6)
        k = "pies" if b.startswith(("tobillo", "pie", "dedo")) else "manos" if b.startswith("antebrazo") else "otros"
        out[k] += f6[0]
    return out


class Equilibrio:
    """Corrige los tobillos con la IMU mientras el robot termina de pararse y se queda de pie.

    ganancias: k_pitch, k_gp (s), k_roll, k_gr (s) y pitch_ref (grados). Compara la inclinación del torso con la que
    espera la rutina (clave _pitch de cada pose, grados; pitch_ref se le suma). Mientras la rutina no da _pitch no
    corrige. Actúa del todo con menos de 20° de diferencia y nada con más de 40°.
    La IMU tiene error, ruido y 20 ms de atraso, como en real.Sensores."""

    def __init__(self, ganancias, semilla=0, retardo=2):
        self.g, self.rng = ganancias, np.random.default_rng([semilla, 11])
        self.sesgo = self.rng.normal(0, np.radians(1.0), 2)
        self.cola, self.n, self.corr = [], retardo + 1, (0.0, 0.0)
        self.esperado, self.w_esperado = None, 0.0     # inclinación (rad) y su velocidad (rad/s) según la rutina

    def medir(self, r):
        R = r.d.xmat[r.id_torso].reshape(3, 3)
        ang = np.array([np.arctan2(R[2, 1], R[2, 2]), np.arctan2(-R[2, 0], R[2, 2])])
        ang[0] = np.arctan2(R[2, 1], np.hypot(R[2, 0], R[2, 2]))     # con el torso muy inclinado, giro hacia un lado
        ang = ang + self.sesgo + self.rng.normal(0, np.radians(0.3), 2)
        w = r.d.qvel[3:5] + self.rng.normal(0, 0.02, 2)
        self.cola = (self.cola + [(ang, w)])[-self.n:]
        (roll, pitch), (wr, wp) = self.cola[0]
        g = self.g
        if self.esperado is None:
            self.corr = (0.0, 0.0)
            return
        pitch, wp = (pitch - self.esperado + np.pi) % (2 * np.pi) - np.pi, wp - self.w_esperado
        incl = np.degrees(np.hypot(roll, pitch))
        peso = np.clip((40 - incl) / 20, 0, 1)
        self.corr = (peso * (g["k_pitch"] * (pitch - np.radians(g["pitch_ref"])) + g["k_gp"] * wp),
                     peso * (g["k_roll"] * roll + g["k_gr"] * wr))

    def aplicar(self, r, base):
        r.objetivo[:] = base
        for l in ("izq", "der"):
            r.objetivo[r.idx(f"tobillo_pitch_{l}")] += self.corr[0]
            r.objetivo[r.idx(f"tobillo_roll_{l}")] += self.corr[1]
        if r.recortar:
            r.objetivo[:] = np.clip(r.objetivo, r.rango[:, 0], r.rango[:, 1])


def ejecutar(r, secuencia, cam=None, cada=0.25, final=True, sostener=1.5, equilibrio=None, de_pie=None):
    """secuencia: lista de (pose_dict, duración). Interpola suave entre poses.
    equilibrio: Equilibrio que corrige los tobillos (None = lazo abierto, como en la segunda ronda).
    de_pie: pose final (por defecto poses.DE_PIE)."""
    dt = r.m.opt.timestep
    exceso, pico_rod, progreso = 0.0, 0.0, 0.0
    i_rod = [r.idx("rodilla_izq"), r.idx("rodilla_der")]
    paso_total = [0]
    k_foto = int(cada / dt)

    def un_paso(base=None):
        if equilibrio is not None and base is not None:
            if paso_total[0] % 5 == 0:         # 100 Hz
                equilibrio.medir(r)
            equilibrio.aplicar(r, base)
        r.paso()
        paso_total[0] += 1
        if cam is not None and paso_total[0] % k_foto == 0:
            _, _, ar = r.ejes_torso()
            cam.foto(f"{paso_total[0] * dt:.2f}s")

    seq = list(secuencia) + ([(de_pie or poses.DE_PIE[r_cand(r)], 1.0)] if final else [])
    fin = r.objetivo.copy()
    pitch_fin = None
    for pose, dur in seq:
        pitch_ini, pitch_fin = pitch_fin, pose.get("_pitch")
        ini = fin if equilibrio is not None else r.objetivo.copy()
        r.objetivo[:] = ini
        r.poner_objetivo(pose)
        fin = r.objetivo.copy()
        n = max(1, int(dur / dt))
        for k in range(n):
            s = (k + 1) / n
            if not pose.get("_lineal"):
                s = s * s * (3 - 2 * s)
            r.objetivo[:] = ini + s * (fin - ini)
            if equilibrio is not None:
                if pitch_fin is None or pitch_ini is None:
                    equilibrio.esperado, equilibrio.w_esperado = None, 0.0
                else:
                    equilibrio.esperado = np.radians(pitch_ini + s * (pitch_fin - pitch_ini))
                    equilibrio.w_esperado = np.radians(pitch_fin - pitch_ini) / dur if pose.get("_lineal") else 0.0
            un_paso(r.objetivo.copy())
            a = np.abs(r.tau)
            exceso += np.sum(np.clip(a - r.tau_n, 0, None)) * dt
            pico_rod = max(pico_rod, a[i_rod].max())
            _, _, ar = r.ejes_torso()
            progreso = max(progreso, max(ar[2], 0) * min(r.d.subtree_com[1][2], 0.25) / 0.25)
    if equilibrio is not None:
        equilibrio.w_esperado = 0.0
    for _ in range(int(sostener / dt)):
        un_paso(fin)
    _, _, arriba = r.ejes_torso()
    altura = r.d.subtree_com[1][2]
    return {"exito": bool(arriba[2] > 0.9 and altura > 0.20), "arriba": round(float(arriba[2]), 2),
            "altura": round(float(altura), 3), "exceso": round(float(exceso), 2),
            "pico_rodilla": round(float(pico_rod), 2), "protecciones": int(r.n_protecciones.sum()), "progreso": round(float(progreso), 2),
            "tiempo": round(sum(d for _, d in seq), 2)}


def r_cand(r):
    return "R1" if "hombro_roll_izq" in r.nombres else ("R2" if "hombro_pitch_izq" in r.nombres else "R3")
