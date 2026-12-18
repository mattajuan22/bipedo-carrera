"""Afinado local de una rutina con CMA-ES en condiciones aleatorias (plano y adoquín)."""
import os, sys, json, copy
os.environ.setdefault("MUJOCO_GL", "egl")
from multiprocessing import Pool
import numpy as np
import cma
import levantarse as L, levantarse2 as L2, terreno, rutinas


def aplanar(rut):
    return np.array([v for pose, d in rut for v in list(pose.values()) + [d]], dtype=float)


def armar(rut, x):
    out, i = [], 0
    for pose, d in rut:
        p = {}
        for k in pose:
            p[k] = float(x[i]); i += 1
        out.append((p, max(0.2, float(x[i])))); i += 1
    return out


def _costo(args):
    x, base, cand, postura, semillas, ajustes = args
    L2.AJUSTES.update(ajustes)
    rut = armar(base, x)
    c = 0.0
    for sd, suelo in semillas:
        r = L2.nuevo(cand, suelo)
        L.acostar(r, cand, postura, np.random.default_rng(sd), suelo)
        m = L2.ejecutar(r, rut)
        c += (0 if m["exito"] else 1.0) - 0.3 * m["progreso"] + 0.05 * max(0, m["pico_rodilla"] - 0.98) + 0.01 * m["tiempo"]
    return c / len(semillas)


def afinar(cand, postura, nombre, gens=30, popsize=16, ajustes=None):
    ajustes = ajustes or {}
    base = getattr(rutinas, nombre)
    x0 = aplanar(base)
    sig = np.array([8.0 if j % 1 == 0 else 0.1 for j in range(len(x0))])
    j = 0
    for pose, d in base:
        j += len(pose); sig[j] = 0.1; j += 1
    es = cma.CMAEvolutionStrategy(x0, 1.0, {"CMA_stds": sig, "popsize": popsize, "verbose": -9, "seed": 3})
    with Pool(4) as pool:
        for g in range(gens):
            rng = np.random.default_rng(g)
            semillas = [(int(s), su) for s, su in zip(rng.integers(0, 10**6, 6), ["plano"] * 3 + ["adoquin"] * 3)]
            X = es.ask()
            f = pool.map(_costo, [(x, base, cand, postura, semillas, ajustes) for x in X])
            es.tell(X, f)
            if g % 5 == 0:
                print(f"  gen {g} mejor {min(f):.3f}", flush=True)
    return armar(base, es.result.xfavorite)


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), L.HF)
    cand, postura, nombre = sys.argv[1], sys.argv[2], sys.argv[3]
    ajustes = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    gens = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    rut = afinar(cand, postura, nombre, gens=gens, ajustes=ajustes)
    json.dump(rut, open(f"resultados/afinada_{nombre}.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(rut, ensure_ascii=False))
