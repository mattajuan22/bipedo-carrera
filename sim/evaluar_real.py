"""Evalúa una marcha con las piezas reales en adoquines que no se usaron al optimizar (informe 13).

Uso: python evaluar_real.py resultados/marcha/opt_X.json salida.json [n]
"""
import json
import sys
from multiprocessing import Pool
import numpy as np
import marcha
import real

CASOS = [   # (nombre, suelo, condiciones)
    ("agarre 0,7", "adoquin_suave", {}),
    ("agarre 0,5", "adoquin_suave", dict(agarre=0.5)),
    ("agarre 0,9", "adoquin_suave", dict(agarre=0.9)),
    ("batería baja", "adoquin_suave", dict(bateria_baja=True)),
    ("2,3 kg", "adoquin_suave", dict(masa=2.3)),
    ("rodilla STS3250", "adoquin_suave", dict(rodilla="STS3250")),
    ("atraso de 10 ms", "adoquin_suave", dict(retardo=1)),
    ("rotor con 2,8 veces más inercia", "adoquin_suave", dict(inercia=0.028)),   # caso pesimista, supuesto
    ("adoquín brusco", "adoquin", {}),
    ("plano", "plano", {}),
]


def _uno(a):
    o, suelo, cond, sem = a
    r = marcha.correr(o["tipo"], o["params"], pie=o["pie"], suelo=suelo, semilla=sem, duracion=7.0, real=cond)
    r.pop("hist")
    return r


def resumen(nombre, rs):
    ok = [r for r in rs if not r["cayo"]]
    media = lambda f, x: float(np.mean([f(r) for r in x])) if x else None
    peor = lambda k: {a: max(max(r[k][f"{a}_{l}"] for l in ("izq", "der")) for r in rs) for a in marcha.ARTIC_PIERNA}
    prom = lambda k: {a: float(np.mean([r[k][f"{a}_{l}"] for r in rs for l in ("izq", "der")])) for a in marcha.ARTIC_PIERNA}
    return dict(caso=nombre, n=len(rs), caidas=len(rs) - len(ok), t_caidas=[round(r["t"], 1) for r in rs if r["cayo"]],
                v_media=media(lambda r: r["v_media"], ok), v_min=min((r["v_media"] for r in ok), default=None),
                desvio_lateral_medio=media(lambda r: abs(r["deriva_y"]), ok),
                desvio_lateral_max=max((abs(r["deriva_y"]) for r in ok), default=None),
                protecciones=sum(r["protecciones"] for r in rs),
                sobre_nominal=prom("sobre_nominal_por_servo"), rms=prom("rms_por_servo"), pico=peor("pico_por_servo"),
                corridas=[dict(semilla=s, cayo=r["cayo"], t=round(r["t"], 2), v=round(r["v_media"], 4)) for s, r in enumerate(rs, 100)])


def evaluar(ruta, n=30, rodilla="STS3215"):
    o = json.load(open(ruta))
    semillas = range(100, 100 + n)
    tareas = [(o, su, real.condiciones(**{"rodilla": rodilla, **c}), s) for _, su, c in CASOS for s in semillas]
    with Pool(4) as pool:
        pool.starmap(marcha.hfield, [(s, su) for su in ("adoquin_suave", "adoquin") for s in semillas])
        res = pool.map(_uno, tareas, chunksize=2)
    return [resumen(c[0], res[i * n:(i + 1) * n]) for i, c in enumerate(CASOS)]


def imprimir(e):
    for r in e:
        print(f"{r['caso']:18s} caídas {r['caidas']:2d}/{r['n']}  v {r['v_media'] or 0:.3f} (mín {r['v_min'] or 0:.3f})  "
              f"desvío {100 * (r['desvio_lateral_medio'] or 0):.0f} cm (máx {100 * (r['desvio_lateral_max'] or 0):.0f})  "
              f"rodilla: sobre nominal {r['sobre_nominal']['rodilla']:.0%}, rms {r['rms']['rodilla']:.2f}, "
              f"pico {r['pico']['rodilla']:.2f} N·m  protecciones {r['protecciones']}")


if __name__ == "__main__":
    e = evaluar(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 30)
    json.dump(e, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    imprimir(e)
