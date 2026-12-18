"""Busca con CMA-ES una rutina asimétrica para rodar de boca arriba (o de lado) a boca abajo.
Objetivo: terminar con el pecho hacia el suelo (adelante_z = -1), con poco par por encima del nominal."""
import os, sys, json
os.environ.setdefault("MUJOCO_GL", "egl")
from multiprocessing import Pool
import numpy as np
import mujoco
import cma
import levantarse as L, levantarse2 as L2, terreno, modelos

ARTS = ["hombro_pitch_izq", "hombro_roll_izq", "codo_izq", "hombro_pitch_der", "hombro_roll_der", "codo_der",
        "cadera_pitch_izq", "cadera_roll_izq", "cadera_yaw_izq", "rodilla_izq",
        "cadera_pitch_der", "cadera_roll_der", "cadera_yaw_der", "rodilla_der"]
NK = 3


def armar(x):
    x = np.asarray(x).reshape(NK, len(ARTS) + 1)
    return [({a: float(v) for a, v in zip(ARTS, f[:-1])}, max(0.2, float(f[-1]))) for f in x] + \
           [({a: 0.0 for a in ARTS} | {"hombro_roll": 10}, 0.6)]


def acostar_lado(r, lado, rng=None, suelo="plano"):
    """Acostado de lado (lado='izq' apoyado sobre el costado izquierdo)."""
    L.acostar(r, "R1", "boca arriba", rng, suelo)
    q = np.zeros(4)
    mujoco.mju_axisAngle2Quat(q, np.array([1.0, 0, 0]), np.deg2rad(90 if lado == "izq" else -90))
    r.d.qpos[3:7] = q
    r.d.qpos[2] = 0.2
    mujoco.mj_forward(r.m, r.d)
    r.limite[:] = 0.3
    r.paso(600)
    r.limite[:] = 1.0


def _costo(args):
    x, inicio, semillas, ajustes = args
    L2.AJUSTES.update(ajustes)
    rut = armar(x)
    c = 0.0
    for sd, suelo in semillas:
        r = L2.nuevo("R1", suelo)
        rng = np.random.default_rng(sd)
        if inicio == "boca arriba":
            L.acostar(r, "R1", "boca arriba", rng, suelo)
        else:
            acostar_lado(r, inicio, rng, suelo)
        m = L2.ejecutar(r, rut, final=False, sostener=1.0)
        adelante, _, _ = r.ejes_torso()
        c += adelante[2] + 0.02 * m["exceso"] + 0.02 * sum(d for _, d in rut)
    return c / len(semillas)


def buscar(inicio, gens=60, popsize=24, ajustes=None):
    ajustes = ajustes or {}
    x0 = np.tile([0.0] * len(ARTS) + [0.6], NK)
    sig = np.tile([40.0] * len(ARTS) + [0.2], NK)
    es = cma.CMAEvolutionStrategy(x0, 1.0, {"CMA_stds": sig, "popsize": popsize, "verbose": -9, "seed": 5})
    with Pool(4) as pool:
        for g in range(gens):
            rng = np.random.default_rng(1000 + g)
            semillas = [(int(s), su) for s, su in zip(rng.integers(0, 10**6, 4), ["plano", "plano", "adoquin", "adoquin"])]
            X = es.ask()
            f = pool.map(_costo, [(x, inicio, semillas, ajustes) for x in X])
            es.tell(X, f)
            if g % 10 == 0:
                print(f"  {inicio} gen {g} mejor {min(f):.3f}", flush=True)
    return armar(es.result.xfavorite)


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), L.HF)
    inicio = sys.argv[1]
    gens = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    rut = buscar(inicio, gens=gens, ajustes={"cadera_max": 140})
    json.dump(rut, open(f"resultados/rodar_{inicio.replace(' ', '_')}.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(rut, ensure_ascii=False))
