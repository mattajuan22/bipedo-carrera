"""Prueba 1: ¿en qué posición queda cada candidato después de caer?

Dos protocolos:
- empujon: de pie, empujón horizontal en dirección aleatoria; al pasar 30° de inclinación activa
  el reflejo (recoger extremidades y limitar el par al 30 %), como recomienda la investigación.
- soltar: se suelta desde 15 cm con orientación totalmente aleatoria, ya recogido.
Se mide la postura final después de 3 s.
"""
import sys, json, itertools
from collections import Counter
from multiprocessing import Pool
import numpy as np
import mujoco
import modelos, servo, terreno, poses

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
HF = "/tmp/adoquin_caidas.bin"


def una(args):
    cand, torso, suelo, protocolo, semilla = args
    rng = np.random.default_rng(semilla)
    p = modelos.Params(candidato=cand, torso=torso, suelo=suelo, hfield_archivo=HF)
    if suelo == "adoquin":
        p.hfield_tam = (1.0, 1.0, 0.03, 0.01)
    r = servo.Robot(modelos.generar(p))
    if protocolo == "empujon":
        r.fijar_pose(poses.DE_PIE[cand])
        if suelo == "adoquin":
            r.d.qpos[0:2] = rng.uniform(-0.5, 0.5, 2)
            mujoco.mj_forward(r.m, r.d)
            # apoyar sobre el terreno
            for _ in range(50):
                r.d.qpos[2] += 0.002
                mujoco.mj_forward(r.m, r.d)
                if r.d.ncon == 0:
                    break
        r.paso(250)
        ang = rng.uniform(0, 2 * np.pi)
        F = rng.uniform(15, 40)
        r.d.xfrc_applied[r.id_torso, :2] = F * np.array([np.cos(ang), np.sin(ang)])
        reflejo = False
        for k in range(2000):
            if k == 50:
                r.d.xfrc_applied[r.id_torso, :] = 0
            if not reflejo and r.inclinacion() > 30:
                reflejo = True
                r.poner_objetivo(poses.RECOGIDO[cand])
                r.limite[:] = 0.3
            r.paso()
        extra = {"angulo": float(np.degrees(ang)), "fuerza": float(F), "cayo": reflejo}
    else:
        r.fijar_pose(poses.RECOGIDO[cand], altura=0.0)
        r.limite[:] = 0.3
        quat = rng.normal(size=4); quat /= np.linalg.norm(quat)
        r.d.qpos[3:7] = quat
        r.d.qpos[0:2] = rng.uniform(-0.5, 0.5, 2) if suelo == "adoquin" else 0
        mujoco.mj_forward(r.m, r.d)
        zmin = min(r.d.geom_xpos[g][2] - r.m.geom_rbound[g] for g in range(1, r.m.ngeom))
        r.d.qpos[2] += 0.15 + 0.03 - zmin
        mujoco.mj_forward(r.m, r.d)
        r.paso(1500)
        extra = {}
    return {"cand": cand, "torso": torso, "suelo": suelo, "protocolo": protocolo,
            "postura": r.postura(), **extra}


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=1), HF)
    casos = [(c, t, s, pr, 1000 * i + j)
             for i, (c, t, s, pr) in enumerate(itertools.product(("R1", "R2", "R3"), ("caja", "lente"),
                                                                ("plano", "adoquin"), ("empujon", "soltar")))
             for j in range(N)]
    with Pool(4) as pool:
        res = pool.map(una, casos, chunksize=8)
    json.dump(res, open("resultados/caidas.json", "w"), ensure_ascii=False, indent=0)
    tabla = {}
    for r in res:
        if r["protocolo"] == "empujon" and not r["cayo"]:
            continue
        k = (r["cand"], r["torso"], r["suelo"], r["protocolo"])
        tabla.setdefault(k, Counter())[r["postura"]] += 1
    for k in sorted(tabla):
        c = tabla[k]; n = sum(c.values())
        print(" | ".join(map(str, k)), "| n=", n, "|", ", ".join(f"{p} {100*v/n:.0f}%" for p, v in c.most_common()))
