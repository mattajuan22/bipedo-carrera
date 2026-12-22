"""Optimiza los parámetros de una marcha (K1–K4) con un pie dado, con CMA-ES, en plano y adoquín.

Uso: python optimizar_marcha.py K2 P0 [generaciones] [json_de_partida]
Costo por episodio (menor es mejor), siguiendo "estabilidad antes que velocidad":
  -velocidad media
  + 1 + fracción del tiempo perdido si se cae
  + 0,3 · fracción del tiempo con la rodilla sobre su par nominal
  + 0,3 · deriva lateral / distancia
  + (K3) 2 · falta de fase de vuelo bajo el 5 %, para que el trote sea trote
"""
import json
import os
import sys
import time
from multiprocessing import Pool
import numpy as np
import cma
import marcha
import real

RANGOS = {
    "comun": dict(ancho=(-0.005, 0.03), z0=(0.22, 0.29), h=(0.008, 0.035), x_off=(-0.02, 0.02), lean=(-5, 12),
                  k_pitch=(-2, 2), k_roll=(-2, 2), k_gp=(-0.25, 0.25), k_gr=(-0.25, 0.25), k_hr=(-2, 2)),
    "K1": dict(T=(0.3, 0.7), ds=(0.1, 0.4), v=(0.1, 0.45), zc=(0.18, 0.30)),
    "K2": dict(k_sx=(-0.15, 0.15), k_sxd=(-0.03, 0.03), k_sy=(-0.15, 0.15), k_syd=(-0.03, 0.03), T=(0.15, 0.35), v=(0.15, 0.6), A_y=(0.0, 0.025), fase_y=(-0.25, 0.25)),
    "K3": dict(k_sx=(-0.15, 0.15), k_sxd=(-0.03, 0.03), k_sy=(-0.15, 0.15), k_syd=(-0.03, 0.03), T=(0.12, 0.30), r=(0.52, 0.70), v=(0.2, 0.9), A_y=(0.0, 0.025), fase_y=(-0.25, 0.25),
               empuje=(0.0, 0.02), A_brazo=(0, 40)),
    "K4": dict(k_sx=(-0.15, 0.15), k_sxd=(-0.03, 0.03), k_sy=(-0.15, 0.15), k_syd=(-0.03, 0.03), T=(0.15, 0.35), v=(0.15, 0.6), A_y=(0.0, 0.025), fase_y=(-0.25, 0.25), psi=(0, 15),
               A_brazo=(0, 40), codo=(0, 60), k_acc=(0, 2)),
}
SEMILLAS_ENTRENO = list(range(12))
DURACION = 7.0
OUT = "resultados/marcha"


V_FIJA = None   # si se da, la velocidad comandada no se optimiza

# Terreno de adoquín ("adoquin" brusco o "adoquin_suave") y variante de mejoras del informe 10.
SUELO_ADO = os.environ.get("SUELO_ADO", "adoquin")
VARIANTE = os.environ.get("VARIANTE", "")
MEJORAS = {   # variante -> (rangos extra, banderas fijas)
    "": ({}, {}),
    "base": ({}, {}),
    "control": (dict(k_cp=(0.0, 1.5), k_cpy=(0.0, 1.5), k_t=(0.0, 0.8)), dict(mejora_control=1.0)),
    "estirada": (dict(z0=(0.262, 0.278)), {}),
    "rodilla": (dict(k_res=(0.0, 1.2), q_res=(0.0, 45.0)), dict(mejora_rodilla=1.0, n_rod=1.4)),
}
MEJORAS["control_rodilla"] = ({**MEJORAS["control"][0], **MEJORAS["rodilla"][0]},
                              {**MEJORAS["control"][1], **MEJORAS["rodilla"][1]})
MEJORAS["todo"] = ({**MEJORAS["control"][0], **MEJORAS["estirada"][0], **MEJORAS["rodilla"][0]},
                   {**MEJORAS["control"][1], **MEJORAS["rodilla"][1]})
# Piezas reales (informe 13): control de equilibrio y de rumbo, servo directo en la rodilla. x_off llega más atrás
# porque los servos de roll corren el centro de masa hacia atrás.
MEJORAS["real"] = ({**MEJORAS["control"][0], **dict(x_off=(-0.04, 0.02), k_rumbo=(0.0, 2.0), k_y=(0.0, 4.0),
                                               kd_servo=(0.3, 1.5), k_peso=(0.0, 1.0), t_pred=(0.0, 0.04))},
                   dict(mejora_control=1.0, mejora_rumbo=1.0, modo_rumbo="yaw", k_t=0.0))
FIJOS_REAL = ("psi", "codo", "k_acc", "k_t")     # casi no influyen: se quedan en el valor de partida
SIGMA = float(os.environ.get("SIGMA", "0.15"))
RODILLA = os.environ.get("RODILLA", "STS3215")
SEMILLA_CMA = int(os.environ.get("SEMILLA_CMA", "1"))


def condiciones_al_azar(suelo, semilla):
    """En la variante "real" cada episodio cambia un poco el robot, para no ajustar la marcha a un caso exacto."""
    if VARIANTE != "real":
        return None
    rng = np.random.default_rng([semilla, len(suelo)])
    return real.condiciones(rodilla=RODILLA, agarre=float(rng.uniform(0.5, 0.9)), masa=float(rng.uniform(2.1, 2.3)),
                            holgura=float(rng.uniform(0.5, 1.0)), bateria_baja=bool(rng.random() < 0.3),
                            retardo=int(rng.integers(1, 3)))


def espacio(tipo):
    r = {**RANGOS["comun"], **RANGOS[tipo], **MEJORAS[VARIANTE][0]}
    if V_FIJA is not None:
        r.pop("v", None)
    if VARIANTE == "real":
        for k in FIJOS_REAL:
            r.pop(k, None)
    return list(r), np.array([r[k] for k in r], float)


FIJADOS = {}     # valores de FIJOS_REAL tomados del json de partida


def a_params(tipo, z):
    nombres, lim = espacio(tipo)
    z = np.clip(z, 0, 1)
    prm = {n: float(lo + zi * (hi - lo)) for n, (lo, hi), zi in zip(nombres, lim, z)}
    if V_FIJA is not None:
        prm["v"] = V_FIJA
    prm.update(MEJORAS[VARIANTE][1])
    if VARIANTE == "real":
        prm.update({k: FIJADOS[k] for k in FIJOS_REAL if k in FIJADOS})
    return prm


def a_z(tipo, prm):
    nombres, lim = espacio(tipo)
    base = {**marcha.DEFECTO[tipo], **dict(k_cp=0.0, k_cpy=0.0, k_t=0.0, k_res=0.0, q_res=0.0, k_rumbo=1.0, k_y=2.0,
                                          kd_servo=0.8, k_peso=0.0, t_pred=0.0), **prm}
    return np.array([(base[n] - lo) / (hi - lo) for n, (lo, hi) in zip(nombres, lim)]).clip(0, 1)


def costo_episodio(tipo, res):
    c = -res["v_media"]
    if res["cayo"]:
        c += 1.0 + (DURACION - res["t"]) / DURACION
    c += 0.3 * res["t_rodilla_sobre_nominal"] / max(res["t"], 0.1)
    c += 0.3 * abs(res["deriva_y"]) / max(abs(res["distancia"]), 0.5)
    if tipo == "K3":
        c += 2.0 * max(0.0, 0.05 - res["frac_vuelo"])
    return c


def _eval(args):
    global V_FIJA
    tipo, pie, z, episodios, V_FIJA = args
    prm = a_params(tipo, z)
    cs = []
    for suelo, sem in episodios:
        try:
            res = marcha.correr(tipo, prm, pie=pie, suelo=suelo, semilla=sem, duracion=DURACION,
                                real=condiciones_al_azar(suelo, sem))
            cs.append(costo_episodio(tipo, res))
        except Exception as e:
            print("episodio con error:", repr(e), flush=True)
            cs.append(5.0)
    return float(np.mean(cs))


def optimizar(tipo, pie, gens=40, popsize=16, inicio=None, sigma=0.15, semilla=1):
    for s in SEMILLAS_ENTRENO:
        marcha.hfield(s, SUELO_ADO)
    FIJADOS.update({k: v for k, v in (inicio or {}).items() if k in FIJOS_REAL})
    z0 = a_z(tipo, inicio or {})
    es = cma.CMAEvolutionStrategy(z0, sigma, {"bounds": [0, 1], "popsize": popsize, "verbose": -9, "seed": semilla,
                                              "CMA_diagonal": 15 if VARIANTE == "real" else 0})
    log = []
    t0 = time.time()
    with Pool(4) as pool:
        for g in range(gens):
            rng = np.random.default_rng(1000 + g)
            ep = [("plano", int(s)) for s in rng.integers(0, 10**6, 1)] + \
                 [(SUELO_ADO, int(s)) for s in rng.choice(SEMILLAS_ENTRENO, 6, replace=False)]
            X = es.ask()
            f = pool.map(_eval, [(tipo, pie, x, ep, V_FIJA) for x in X])
            es.tell(X, f)
            log.append(dict(gen=g, mejor=float(min(f)), media=float(np.mean(f)), seg=round(time.time() - t0, 1)))
            if os.environ.get("PARCIAL"):     # guarda el mejor punto de cada generación, por si se interrumpe
                json.dump(dict(tipo=tipo, pie=pie, params=a_params(tipo, es.result.xfavorite), log=log),
                          open(os.environ["PARCIAL"], "w"))
            print(f"{tipo} {pie} gen {g} mejor {min(f):.3f} media {np.mean(f):.3f} ({time.time()-t0:.0f}s)", flush=True)
    return a_params(tipo, es.result.xfavorite), log


if __name__ == "__main__":
    # Uso: python optimizar_marcha.py K2 P0 [gens] [json_inicio|-] [v_fija]
    tipo, pie = sys.argv[1], sys.argv[2]
    gens = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    inicio = json.load(open(sys.argv[4]))["params"] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    if len(sys.argv) > 5:
        V_FIJA = float(sys.argv[5])
    os.makedirs(OUT, exist_ok=True)
    prm, log = optimizar(tipo, pie, gens, inicio=inicio, semilla=SEMILLA_CMA, sigma=SIGMA)
    sufijo = f"_v{int(round(V_FIJA * 100)):02d}" if V_FIJA is not None else ""
    if len(sys.argv) > 6:
        sufijo += sys.argv[6]
    if VARIANTE:
        sufijo += f"_{VARIANTE}"
    if SUELO_ADO != "adoquin":
        sufijo += "_suave"
    if VARIANTE == "real":
        sufijo += f"_{RODILLA}"
    sufijo += os.environ.get("SUFIJO", "")
    json.dump(dict(tipo=tipo, pie=pie, v_fija=V_FIJA, variante=VARIANTE, suelo_adoquin=SUELO_ADO, params=prm, log=log,
                   rodilla=RODILLA if VARIANTE == "real" else None),
              open(f"{OUT}/opt_{tipo}_{pie}{sufijo}.json", "w"), indent=1)
    print(json.dumps(prm))
