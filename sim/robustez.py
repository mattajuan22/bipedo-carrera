"""Robustez de una rutina: perturbaciones aleatorias en la postura inicial, rumbo, suelo plano y adoquín."""
import os, sys, json
os.environ.setdefault("MUJOCO_GL", "egl")
from multiprocessing import Pool
import numpy as np
import levantarse as L, levantarse2 as L2, terreno, rutinas


def una(args):
    cand, postura, nombre, suelo, sd, ajustes = args
    L2.AJUSTES.update(ajustes)
    r = L2.nuevo(cand, suelo)
    L.acostar(r, cand, postura, np.random.default_rng(500 + sd), suelo)
    if r.postura() != postura:
        return {"valida": False}
    partes = nombre.split("+")
    for p in partes[:-1]:
        L2.ejecutar(r, getattr(rutinas, p), final=False, sostener=0.8)
    m = L2.ejecutar(r, getattr(rutinas, partes[-1]))
    m["valida"] = True
    return m


def evaluar(cand, postura, nombre, n=30, ajustes=None):
    ajustes = ajustes or {}
    out = {}
    with Pool(4) as pool:
        for suelo in ("plano", "adoquin"):
            res = [x for x in pool.map(una, [(cand, postura, nombre, suelo, i, ajustes) for i in range(n)]) if x["valida"]]
            ok = sum(x["exito"] for x in res)
            out[suelo] = {"exito": f"{ok}/{len(res)}",
                          "pico_rodilla_mediana": float(np.median([x["pico_rodilla"] for x in res])),
                          "pico_rodilla_max": float(np.max([x["pico_rodilla"] for x in res]))}
    return out


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), L.HF)
    cand, postura, nombre = sys.argv[1], sys.argv[2], sys.argv[3]
    ajustes = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    print(cand, postura, nombre, ajustes, json.dumps(evaluar(cand, postura, nombre, ajustes=ajustes)))
