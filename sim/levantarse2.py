"""Segunda ronda: rutinas de levantarse por etapas, con poses como diccionarios (permiten asimetría)
y choques internos activos. Ruta boca abajo inspirada en el informe 05 (mesa -> V invertida -> desplegar)."""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import mujoco
import modelos, servo, poses, terreno
from levantarse import acostar, HF

AJUSTES = {"cadera_max": 140.0}


def nuevo(cand="R1", suelo="plano", **kw):
    p = modelos.Params(candidato=cand, suelo=suelo, hfield_archivo=HF, **{**AJUSTES, **kw})
    return servo.Robot(modelos.generar(p))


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
        k = "pies" if b.startswith(("tobillo", "pie")) else "manos" if b.startswith("antebrazo") else "otros"
        out[k] += f6[0]
    return out


def ejecutar(r, secuencia, cam=None, cada=0.25, final=True, sostener=1.5):
    """secuencia: lista de (pose_dict, duración). Interpola suave entre poses."""
    dt = r.m.opt.timestep
    exceso, pico_rod, progreso = 0.0, 0.0, 0.0
    i_rod = [r.idx("rodilla_izq"), r.idx("rodilla_der")]
    paso_total = [0]
    k_foto = int(cada / dt)

    def un_paso():
        r.paso()
        paso_total[0] += 1
        if cam is not None and paso_total[0] % k_foto == 0:
            _, _, ar = r.ejes_torso()
            cam.foto(f"{paso_total[0] * dt:.2f}s")

    seq = list(secuencia) + ([(poses.DE_PIE[r_cand(r)], 1.0)] if final else [])
    for pose, dur in seq:
        ini = r.objetivo.copy()
        r.poner_objetivo(pose)
        fin = r.objetivo.copy()
        n = max(1, int(dur / dt))
        for k in range(n):
            s = (k + 1) / n
            s = s * s * (3 - 2 * s)
            r.objetivo[:] = ini + s * (fin - ini)
            un_paso()
            a = np.abs(r.tau)
            exceso += np.sum(np.clip(a - r.tau_n, 0, None)) * dt
            pico_rod = max(pico_rod, a[i_rod].max())
            _, _, ar = r.ejes_torso()
            progreso = max(progreso, max(ar[2], 0) * min(r.d.subtree_com[1][2], 0.25) / 0.25)
    for _ in range(int(sostener / dt)):
        un_paso()
    _, _, arriba = r.ejes_torso()
    altura = r.d.subtree_com[1][2]
    return {"exito": bool(arriba[2] > 0.9 and altura > 0.20), "arriba": round(float(arriba[2]), 2),
            "altura": round(float(altura), 3), "exceso": round(float(exceso), 2),
            "pico_rodilla": round(float(pico_rod), 2), "progreso": round(float(progreso), 2),
            "tiempo": round(sum(d for _, d in seq), 2)}


def r_cand(r):
    return "R1" if "hombro_roll_izq" in r.nombres else ("R2" if "hombro_pitch_izq" in r.nombres else "R3")
