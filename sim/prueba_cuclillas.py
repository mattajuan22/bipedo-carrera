"""Prueba 2: par en rodilla, cadera y tobillo al agacharse (apoyo doble y apoyo simple).

Para cada flexión de rodilla se busca la flexión de cadera que deja el centro de masa sobre el
centro de los pies, con el pie plano. Luego se sostiene la pose 1,5 s con el modelo de servo y se
promedia el par. Es la fase más exigente de levantarse (subir desde cuclillas).
"""
import json
import numpy as np
import mujoco
from scipy.optimize import brentq
import modelos, servo

NOMINAL, BLOQUEO = 0.98, 2.94  # STS3215 12 V


def pose(cand, a, b):
    if cand == "R2":
        return {"cadera_pitch": a, "rodilla": b, "tobillo_pitch": a + b, "hombro_roll": 10}
    p = {"cadera_pitch": a, "rodilla": b, "tobillo_pitch": a - b}
    if cand == "R1":
        p["hombro_roll"] = 10
    return p


def error_com(r, cand, a, b):
    r.fijar_pose(pose(cand, a, b))
    pies = 0.5 * (r.d.site("planta_izq").xpos + r.d.site("planta_der").xpos)
    return r.d.subtree_com[1][0] - pies[0]


def medir(cand, b):
    r = servo.Robot(modelos.generar(modelos.Params(candidato=cand)))
    rango = (-10, 130) if cand != "R2" else (-130, 10)
    try:
        a = brentq(lambda a: error_com(r, cand, a, b), *rango, xtol=0.05)
    except ValueError:
        return None
    r.fijar_pose(pose(cand, a, b))
    taus = []
    for k in range(750):
        r.paso()
        if k > 500:
            taus.append(r.tau.copy())
    t = np.mean(taus, axis=0)
    i = {n: r.idx(n) for n in ("rodilla_izq", "cadera_pitch_izq", "tobillo_pitch_izq")}
    return {"cand": cand, "rodilla_deg": b, "cadera_deg": round(a, 1),
            "altura_cadera_cm": round(100 * r.d.xpos[r.m.body("muslo_izq").id][2], 1),
            "postura": r.postura(),
            "tau_rodilla": round(abs(t[i["rodilla_izq"]]), 3),
            "tau_cadera": round(abs(t[i["cadera_pitch_izq"]]), 3),
            "tau_tobillo": round(abs(t[i["tobillo_pitch_izq"]]), 3)}


if __name__ == "__main__":
    filas = []
    for cand in ("R1", "R2", "R3"):
        masa = servo.Robot(modelos.generar(modelos.Params(candidato=cand))).m.body_subtreemass[1]
        print(f"\n{cand}  masa {masa:.2f} kg")
        print("rodilla° cadera°  alt_cadera_cm  postura     tau_rod  tau_cad  tau_tob  (N·m, apoyo doble; apoyo simple ≈ 2x)")
        for b in range(20, 151, 10):
            f = medir(cand, b)
            if f is None:
                print(f"{b:7d}   sin equilibrio estático")
                continue
            f["masa"] = round(masa, 3)
            filas.append(f)
            print(f"{b:7d} {f['cadera_deg']:7.1f} {f['altura_cadera_cm']:10.1f}    {f['postura']:10s} "
                  f"{f['tau_rodilla']:7.2f} {f['tau_cadera']:8.2f} {f['tau_tobillo']:8.2f}")
    json.dump(filas, open("resultados/cuclillas.json", "w"), ensure_ascii=False, indent=1)
