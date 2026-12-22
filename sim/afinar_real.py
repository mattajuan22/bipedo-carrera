"""Levantarse boca abajo con las piezas reales y el pie P2 (informe 13): brazos -> mesa -> V invertida -> desplegar
despacio con el centro de masa sobre la suela (desplegar.py), corrigiendo los tobillos con la IMU.

Uso: python afinar_real.py [generaciones] [json_de_partida]     Guarda resultados/real/levantarse_real.json
"""
import json
import os
import sys
import time
from multiprocessing import Pool
import numpy as np
import cma
import desplegar
import levantarse as L
import levantarse2 as L2
import real

SALIDA = "resultados/real/levantarse_real.json"
CEROS = {"cadera_roll": 0, "cadera_yaw": 0, "tobillo_roll": 0, "codo": 0}
# nombre: (valor inicial, desviación inicial, mínimo, máximo)
PARAMS = dict(
    empuje_hombro=(98, 8, 60, 130), abre=(22, 6, 5, 45), t_empuje=(0.4, 0.1, 0.25, 1.0),
    mesa_cadera=(118, 6, 95, 138), mesa_hombro=(101, 6, 80, 125), t_mesa=(0.8, 0.1, 0.4, 1.5),
    phi0=(92, 4, 75, 100), rod0=(20, 4, 5, 35), v_hombro=(85, 6, 60, 110), t_v=(1.0, 0.1, 0.5, 2.0),
    t_despliegue=(2.0, 0.3, 0.8, 4.0), rod1=(40, 4, 25, 60), phi1=(2, 2, -3, 12), c=(0.0075, 0.003, -0.01, 0.025),
    k_pitch=(0.8, 0.3, 0, 2.5), k_gp=(0.08, 0.03, 0, 0.3), k_roll=(0.8, 0.3, 0, 2.5), k_gr=(0.08, 0.03, 0, 0.3),
    pitch_ref=(0.0, 1.5, -6, 6),
)


def a_dict(x):
    return {n: float(np.clip(v, p[2], p[3])) for (n, p), v in zip(PARAMS.items(), x)}


def rutina(p, n=8):
    """Secuencia para levantarse2.ejecutar, o None si el despliegue se sale de los recorridos."""
    cam = desplegar.camino(p["phi0"], p["rod0"], p["rod1"], p["v_hombro"], p["phi1"], p["c"], n)
    if cam is None:
        return None
    return [({**CEROS, "hombro_pitch": p["empuje_hombro"], "hombro_roll": p["abre"]}, p["t_empuje"]),
            ({"cadera_pitch": p["mesa_cadera"], "hombro_pitch": p["mesa_hombro"]}, p["t_mesa"]),
            ({**cam[0], "hombro_roll": p["abre"]}, p["t_v"])] + \
           [({**q, "_lineal": True}, p["t_despliegue"] / (n - 1)) for q in cam[1:]]


def correr(p, r, semilla, sostener=2.0, **kw):
    return L2.ejecutar(r, rutina(p), equilibrio=L2.Equilibrio(p, semilla), final=False, sostener=sostener, **kw)


def al_azar(semilla):
    """Piezas reales con agarre, masa, holgura y batería que cambian en cada intento."""
    g = np.random.default_rng([semilla, 3])
    return real.condiciones(agarre=float(g.uniform(0.5, 0.9)), masa=float(g.uniform(2.1, 2.3)),
                            holgura=float(g.uniform(0.5, 1.0)), bateria_baja=bool(g.random() < 0.3))


def intento(args):
    p, suelo, sd = args
    if rutina(p) is None:
        return 2.0, False, 0.0
    L2.REAL = al_azar(sd)
    r = L2.nuevo("R1", suelo)
    L.acostar(r, "R1", "boca abajo", np.random.default_rng(sd), suelo)
    m = correr(p, r, sd)
    return ((0 if m["exito"] else 1.0) - 0.3 * m["progreso"] - 0.2 * max(m["arriba"], 0)
            + 0.05 * max(0, m["pico_rodilla"] - 0.98) + 0.01 * m["tiempo"]), m["exito"], m["pico_rodilla"]


def probar(p, n=12, base=500):
    """Éxitos por suelo con perturbaciones que no se usan al afinar."""
    with Pool(4) as pool:
        out = {}
        for su in ("plano", "adoquin_suave", "adoquin"):
            r = pool.map(intento, [(p, su, base + i) for i in range(n)], chunksize=1)
            out[su] = (sum(bool(x[1]) for x in r), n, round(float(np.median([x[2] for x in r])), 2))
    return out


def afinar(gens, p0, popsize=16):
    x0 = np.array([p0[n] for n in PARAMS])
    sig = np.array([v[1] for v in PARAMS.values()])
    lim = [[v[2] for v in PARAMS.values()], [v[3] for v in PARAMS.values()]]
    es = cma.CMAEvolutionStrategy(x0, 1.0, {"CMA_stds": sig, "bounds": lim, "popsize": popsize, "verbose": -9, "seed": 3})
    t0 = time.time()
    with Pool(4) as pool:
        for g in range(gens):
            rng = np.random.default_rng(g)
            ep = [(su, int(s)) for s, su in zip(rng.integers(0, 10**6, 7), ["plano"] + ["adoquin_suave"] * 4 + ["adoquin"] * 2)]
            X = es.ask()
            r = pool.map(intento, [(a_dict(x), *e) for x in X for e in ep], chunksize=2)
            c = np.array(r, float).reshape(len(X), len(ep), 3)
            es.tell(X, c[..., 0].mean(1).tolist())
            print(f"gen {g} mejor {c[..., 0].mean(1).min():.3f} media {c[..., 0].mean():.3f} éxito {c[..., 1].mean():.0%} "
                  f"({time.time() - t0:.0f}s)", flush=True)
            json.dump(a_dict(es.result.xfavorite), open(SALIDA, "w"), indent=1)
    return a_dict(es.result.xfavorite)


if __name__ == "__main__":
    L2.preparar_suelos()
    p0 = {n: v[0] for n, v in PARAMS.items()}
    if len(sys.argv) > 2:
        p0.update(json.load(open(sys.argv[2])))
    print(probar(afinar(int(sys.argv[1]) if len(sys.argv) > 1 else 25, p0)))
