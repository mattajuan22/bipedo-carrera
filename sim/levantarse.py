"""Prueba 3: rutinas de levantarse por candidato, optimizadas con CMA-ES.

Cada rutina son 4 poses clave simétricas (izquierda = derecha) más la pose de pie final.
Cada pose clave tiene sus ángulos y su duración. Se parte de una propuesta hecha a mano
(inspirada en las rutinas de RoboCup KidSize) y CMA-ES la ajusta para:
  - terminar de pie y estable 1,5 s después de la última pose,
  - usar poco par por encima del nominal del servo (se calienta y se desgasta),
  - tardar poco.
Luego la rutina se evalúa con perturbaciones en suelo plano y en adoquín.
"""
import sys, json, time
import numpy as np
import mujoco
import cma
from multiprocessing import Pool
import modelos, servo, poses, terreno

ARTIC = {
    "R1": ["cadera_pitch", "rodilla", "tobillo_pitch", "hombro_pitch", "hombro_roll", "codo"],
    "R2": ["cadera_pitch", "rodilla", "tobillo_pitch", "hombro_pitch", "codo"],
    "R3": ["cadera_pitch", "rodilla", "tobillo_pitch", "palanca_del", "palanca_tras"],
}

# Propuestas iniciales (grados; última columna = duración en s)
INICIAL = {
    ("R1", "boca abajo"): [
        [0, 0, 0, 100, 10, 0, 0.6],       # flexión de brazos: levanta el pecho
        [120, 0, 0, 110, 10, 0, 0.9],     # "mesa": cadera a 120°, piernas rectas, pies planos
        [120, 150, -85, 60, 10, 0, 0.5],  # cuclillas profundas con el torso inclinado; brazos empujan
        [90, 150, -85, 0, 10, 0, 0.6],    # torso a ~25° de inclinación: centro de masa sobre los pies
    ],
    ("R1", "boca arriba"): [
        [0, 0, 0, -60, 10, 0, 0.6],       # brazos atrás contra el suelo
        [90, 0, 0, -100, 10, 0, 0.8],     # sentarse
        [120, 145, -50, -130, 10, 0, 0.8],# pies bajo la cadera
        [80, 140, -60, 60, 10, 0, 0.6],   # lanzar brazos adelante para pasar el peso a los pies
    ],
    ("R2", "boca abajo"): [
        [0, 0, 0, 90, 0, 0.6],
        [50, 120, 60, 90, 0, 0.8],
        [-40, 140, 90, 130, 0, 0.8],
        [-80, 130, 50, 20, 0, 0.8],
    ],
    ("R2", "boca arriba"): [
        [0, 0, 0, -60, 0, 0.6],
        [50, 0, 0, -100, 0, 0.8],
        [40, 140, 70, -130, 0, 0.8],
        [-60, 140, 70, 60, 0, 0.6],
    ],
    ("R3", "boca abajo"): [
        [0, 0, 0, 100, 0, 0.6],           # palanca delantera empuja el pecho
        [100, 130, -40, 100, 0, 0.8],
        [120, 145, -60, 150, 0, 0.8],
        [70, 130, -60, 0, 0, 0.8],
    ],
    ("R3", "boca arriba"): [
        [0, 0, 0, 0, 100, 0.6],           # palanca trasera empuja la espalda
        [90, 0, 0, 0, 130, 0.8],
        [120, 145, -50, 0, 170, 0.8],
        [80, 140, -60, 0, 0, 0.6],
    ],
}

HF = "/tmp/adoquin_levantarse.bin"


AJUSTES = {}  # cambios de diseño para comparar (por ejemplo largo de brazo)


def nuevo_robot(cand, suelo="plano"):
    p = modelos.Params(candidato=cand, suelo=suelo, hfield_archivo=HF, **AJUSTES)
    return servo.Robot(modelos.generar(p))


def acostar(r, cand, postura, rng=None, suelo="plano"):
    """Robot acostado boca abajo o boca arriba, extremidades estiradas, ya asentado."""
    base = {"hombro_roll": 10} if cand == "R1" else {}
    r.fijar_pose(base, altura=0.0)
    ang = 90 if postura == "boca abajo" else -90
    yaw = 0.0
    q = np.zeros(4)
    if rng is not None:
        ang += rng.uniform(-10, 10)
        yaw = rng.uniform(-180, 180)
        r.objetivo += np.deg2rad(rng.uniform(-8, 8, len(r.objetivo)))
        r.objetivo[:] = np.clip(r.objetivo, np.deg2rad(r.m.jnt_range[1:, 0]), np.deg2rad(r.m.jnt_range[1:, 1]))
        r.d.qpos[r.qadr] = r.objetivo
        r.d.qpos[0:2] = rng.uniform(-0.4, 0.4, 2) if suelo == "adoquin" else 0
    mujoco.mju_euler2Quat(q, np.deg2rad([0, ang, yaw]), "zyx") if False else None
    # rotación: primero pitch (acostar) y luego yaw (rumbo)
    q1 = np.zeros(4); mujoco.mju_axisAngle2Quat(q1, np.array([0, 1.0, 0]), np.deg2rad(ang))
    q2 = np.zeros(4); mujoco.mju_axisAngle2Quat(q2, np.array([0, 0, 1.0]), np.deg2rad(yaw))
    mujoco.mju_mulQuat(q, q2, q1)
    r.d.qpos[3:7] = q
    mujoco.mj_forward(r.m, r.d)
    zmin = min(r.d.geom_xpos[g][2] - r.m.geom_rbound[g] for g in range(1, r.m.ngeom))
    r.d.qpos[2] += 0.05 - zmin
    mujoco.mj_forward(r.m, r.d)
    r.limite[:] = 0.3
    r.paso(600)
    r.limite[:] = 1.0


def a_pose(cand, fila):
    return {n: v for n, v in zip(ARTIC[cand], fila)}


def ejecutar(r, cand, claves, registrar=False):
    """Interpola entre poses clave; devuelve métricas."""
    dt = r.m.opt.timestep
    secuencia = [(a_pose(cand, k[:-1]), max(0.15, k[-1])) for k in claves]
    secuencia.append((poses.DE_PIE[cand], 1.0))
    inicio = {n: np.degrees(r.q()[r.idx(n + "_izq")]) if (n + "_izq") in r.nombres else np.degrees(r.q()[r.idx(n)])
              for n in ARTIC[cand]}
    inicio = {n: v for n, v in inicio.items()}
    exceso, pico, pico_rod, progreso = 0.0, 0.0, 0.0, 0.0
    i_rod = [r.idx("rodilla_izq"), r.idx("rodilla_der")]
    anterior = inicio
    t_total = 0.0
    for objetivo, dur in secuencia:
        pasos = int(dur / dt)
        for k in range(pasos):
            s = (k + 1) / pasos
            s = s * s * (3 - 2 * s)
            r.poner_objetivo({n: anterior.get(n, objetivo.get(n, 0)) + s * (objetivo.get(n, anterior.get(n, 0)) - anterior.get(n, 0))
                              for n in set(anterior) | set(objetivo)})
            r.paso()
            a = np.abs(r.tau)
            exceso += np.sum(np.clip(a - r.tau_n, 0, None)) * dt
            pico = max(pico, np.max(a / r.tau_b))
            pico_rod = max(pico_rod, a[i_rod].max())
            _, _, ar = r.ejes_torso()
            progreso = max(progreso, max(ar[2], 0) * min(r.d.subtree_com[1][2], 0.25) / 0.25)
        anterior = {**anterior, **objetivo}
        t_total += dur
    r.paso(750)  # 1,5 s de pie
    _, _, arriba = r.ejes_torso()
    altura = r.d.subtree_com[1][2]
    exito = bool(arriba[2] > 0.9 and altura > 0.20)
    return {"exito": exito, "arriba": float(arriba[2]), "altura": float(altura), "exceso": float(exceso),
            "pico_frac": float(pico), "pico_rodilla": float(pico_rod), "tiempo": float(t_total),
            "progreso": float(progreso)}


def costo(x, cand, postura, semillas=(0, 1)):
    claves = np.array(x).reshape(4, -1).tolist()
    total = 0.0
    for sd in semillas:
        r = nuevo_robot(cand)
        acostar(r, cand, postura, np.random.default_rng(sd))
        m = ejecutar(r, cand, claves)
        c = (-3.0 * m["arriba"] - 6.0 * min(m["altura"], 0.25) - 1.5 * m["progreso"]
             + 0.3 * m["exceso"] + 0.05 * m["tiempo"])
        if not m["exito"]:
            c += 3.0
        total += c
    return total / len(semillas)


def _eval(args):
    *a, ajustes = args
    AJUSTES.clear(); AJUSTES.update(ajustes)
    return costo(*a)


def optimizar(cand, postura, gens=150, popsize=24, reinicios=2):
    x0 = np.array(INICIAL[(cand, postura)], dtype=float).ravel()
    sig = np.tile([25.0] * len(ARTIC[cand]) + [0.25], 4)
    mejor, fmejor = x0, np.inf
    with Pool(4) as pool:
        for intento in range(reinicios + 1):
            inicio = x0 if intento == 0 else mejor
            es = cma.CMAEvolutionStrategy(inicio, 1.0, {"CMA_stds": sig, "popsize": popsize * (1 + intento),
                                                       "verbose": -9, "seed": 1 + intento})
            for g in range(gens):
                X = es.ask()
                f = pool.map(_eval, [(x, cand, postura, dict(AJUSTES)) for x in X])
                es.tell(X, f)
            if es.result.fbest < fmejor:
                mejor, fmejor = es.result.xbest, es.result.fbest
            print(f"  {cand} {postura} intento {intento}: costo {fmejor:.2f}", flush=True)
    return np.array(mejor).reshape(4, -1).tolist(), float(fmejor)


def _robustez(args):
    cand, postura, claves, suelo, sd, ajustes = args
    AJUSTES.clear(); AJUSTES.update(ajustes)
    r = nuevo_robot(cand, suelo)
    acostar(r, cand, postura, np.random.default_rng(100 + sd), suelo)
    return ejecutar(r, cand, claves)


def evaluar(cand, postura, claves, n=30):
    out = {}
    with Pool(4) as pool:
        for suelo in ("plano", "adoquin"):
            res = pool.map(_robustez, [(cand, postura, claves, suelo, i, dict(AJUSTES)) for i in range(n)])
            ok = [m for m in res if m["exito"]]
            out[suelo] = {"exito_pct": 100 * len(ok) / n,
                          "pico_rodilla_Nm": float(np.median([m["pico_rodilla"] for m in res])),
                          "pico_frac_bloqueo": float(np.median([m["pico_frac"] for m in res])),
                          "exceso_Nms": float(np.median([m["exceso"] for m in res])),
                          "tiempo_s": float(np.median([m["tiempo"] for m in res])) + 1.0}
    return out


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), HF)
    gens = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    sel = sys.argv[2:] or ["R1", "R2", "R3"]
    salida = {}
    for cand in sel:
        for postura in ("boca abajo", "boca arriba"):
            t0 = time.time()
            ini = evaluar(cand, postura, INICIAL[(cand, postura)], n=8)
            claves, f = optimizar(cand, postura, gens=gens)
            ev = evaluar(cand, postura, claves)
            salida[f"{cand} {postura}"] = {"inicial": ini, "optimizada": ev, "claves": claves}
            print(cand, postura, f"{time.time() - t0:.0f}s", "inicial:", ini["plano"]["exito_pct"],
                  "optimizada:", json.dumps(ev, ensure_ascii=False), flush=True)
            json.dump(salida, open(f"resultados/levantarse_{'_'.join(sel)}.json", "w"), ensure_ascii=False, indent=1)
