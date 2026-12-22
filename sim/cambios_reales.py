"""Cuánto daña cada cambio "de modelo a pieza real" a una marcha, uno por uno y acumulados (informe 13).

Uso: python cambios_reales.py resultados/marcha/opt_X.json salida.json [n_adoquines]
"""
import json
import sys
from multiprocessing import Pool
import numpy as np
import marcha
import real

IDEAL = dict(pierna="simple", masa=None, masa_tornillos=0.0, holgura=0.0, agarre=None, servos=False,
             rodilla="STS3215", bateria_baja=False, sensores=False, retardo=0)
R = real.REAL
CAMBIOS = [   # (nombre, condiciones que cambia, parámetros de la marcha que cambia)
    ("rodilla sin engranajes ni resorte", {}, dict(mejora_rodilla=0.0)),
    ("servo real (4,7 rad/s, protección, recorridos)", dict(servos=True), {}),
    ("piernas del CAD y 2,2 kg", dict(pierna="cad", masa=R["masa"], masa_tornillos=R["masa_tornillos"]), {}),
    ("holgura de 0,8°", dict(holgura=R["holgura"]), {}),
    ("agarre 0,7", dict(agarre=0.7), {}),
    ("sensores reales y 20 ms de retardo", dict(sensores=True, retardo=R["retardo"]), {}),
]


def _uno(a):
    o, cond, prm, sem = a
    r = marcha.correr(o["tipo"], prm, pie=o["pie"], suelo="adoquin_suave", semilla=sem, duracion=7.0, real=cond)
    return r["cayo"], r["t"], r["v_media"], r["t_rodilla_sobre_nominal"] / r["t"]


def main(ruta, salida, n):
    o = json.load(open(ruta))
    base = o["params"]
    casos = [("modelo anterior", dict(IDEAL), dict(base))]
    for nombre, c, p in CAMBIOS:
        # la holgura solo existe en la pierna del CAD
        extra = CAMBIOS[2][1] if "holgura" in c else {}
        casos.append((f"solo {nombre}", {**IDEAL, **extra, **c}, {**base, **p}))
    ac, ap = dict(IDEAL), dict(base)
    for nombre, c, p in CAMBIOS:
        ac, ap = {**ac, **c}, {**ap, **p}
        casos.append((f"+ {nombre}", dict(ac), dict(ap)))
    semillas = range(100, 100 + n)
    with Pool(4) as pool:
        pool.starmap(marcha.hfield, [(s, "adoquin_suave") for s in semillas])
        res = pool.map(_uno, [(o, c, p, s) for _, c, p in casos for s in semillas], chunksize=2)
    out = []
    for i, (nombre, c, p) in enumerate(casos):
        r = np.array(res[i * n:(i + 1) * n], float)
        ok = r[:, 0] == 0
        out.append(dict(caso=nombre, n=n, caidas=int((~ok).sum()), v=float(r[ok, 2].mean()) if ok.any() else None,
                        t_mediano=float(np.median(r[:, 1])), rodilla=float(r[:, 3].mean())))
        print(f"{nombre:62s} caídas {out[-1]['caidas']:2d}/{n}  v {out[-1]['v'] or 0:.3f}  t {out[-1]['t_mediano']:.1f} s  "
              f"rodilla {out[-1]['rodilla']:.0%}", flush=True)
    json.dump(out, open(salida, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20)
