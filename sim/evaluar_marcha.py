"""Evaluación final de una marcha optimizada (métricas del informe 06 §4.1).

Uso: python evaluar_marcha.py resultados/marcha/opt_K2_P0.json [n_adoquin]
- 10 corridas en plano y n (30 por defecto) en adoquines que NO se usaron al optimizar (semillas 100+).
- Robustez: empujón lateral y frontal creciente (0,5 a 4 N durante 0,1 s) hasta que se cae, en plano.
Guarda resultados/marcha/eval_<K>_<P>.json.
"""
import json
import os
import sys
from multiprocessing import Pool
import numpy as np
import marcha

DUR = 7.0


def _uno(args):
    tipo, prm, pie, suelo, sem, empujon = args
    r = marcha.correr(tipo, prm, pie=pie, suelo=suelo, semilla=sem, duracion=DUR, empujon=empujon)
    r.pop("hist", None)
    return r


def evaluar(ruta, n_ado=30):
    o = json.load(open(ruta))
    tipo, pie, prm = o["tipo"], o["pie"], o["params"]
    suelo_ado = os.environ.get("SUELO_ADO", o.get("suelo_adoquin", "adoquin"))
    for s in range(100, 100 + n_ado):
        marcha.hfield(s, suelo_ado)
    tareas = [(tipo, prm, pie, "plano", s, None) for s in range(10)] + \
             [(tipo, prm, pie, suelo_ado, s, None) for s in range(100, 100 + n_ado)]
    fuerzas = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
    for eje in (0, 1):
        for F in fuerzas:
            f = [0.0, 0.0, 0.0]
            f[eje] = F
            tareas.append((tipo, prm, pie, "plano", 0, (4.0, f)))
    with Pool(4) as pool:
        res = pool.map(_uno, tareas)
    plano, ado, emp = res[:10], res[10:10 + n_ado], res[10 + n_ado:]

    def resumen(rs):
        ok = [r for r in rs if not r["cayo"]]
        return dict(n=len(rs), caidas=sum(r["cayo"] for r in rs),
                    v_media=float(np.mean([r["v_media"] for r in ok])) if ok else 0.0,
                    v_min=float(np.min([r["v_media"] for r in ok])) if ok else 0.0,
                    deriva_y_media=float(np.mean([abs(r["deriva_y"]) for r in ok])) if ok else None,
                    pico_rodilla=float(np.max([r["pico_rodilla"] for r in rs])),
                    frac_rodilla_sobre_nominal=float(np.mean([r["t_rodilla_sobre_nominal"] / r["t"] for r in rs])),
                    i2t=float(np.mean([r["i2t"] for r in rs])),
                    frac_vuelo=float(np.mean([r["frac_vuelo"] for r in ok])) if ok else 0.0,
                    deslizamiento_por_m=float(np.mean([r["deslizamiento"] / max(r["distancia"], 0.1) for r in ok])) if ok else None)

    def max_empujon(eje):
        ok = 0.0
        for F, r in zip(fuerzas, emp[eje * len(fuerzas):(eje + 1) * len(fuerzas)]):
            if r["cayo"]:
                break
            ok = F
        return ok

    out = dict(tipo=tipo, pie=pie, params=prm, plano=resumen(plano), adoquin=resumen(ado),
               empujon_max_N=dict(frontal=max_empujon(0), lateral=max_empujon(1)))
    vf = o.get("v_fija")
    sufijo = f"_v{int(round(vf * 100)):02d}" if vf else ""
    out["v_fija"] = vf
    out["suelo_adoquin"] = suelo_ado
    out["variante"] = o.get("variante", "")
    out["por_corrida_adoquin"] = [dict(cayo=r["cayo"], v_media=r["v_media"], t=r["t"]) for r in ado]
    base = os.path.basename(ruta)
    if base.startswith("opt_"):
        nombre = "eval_" + base[4:]
        if suelo_ado != o.get("suelo_adoquin", "adoquin"):
            nombre = nombre.replace(".json", f"_en_{suelo_ado}.json")
    else:
        nombre = f"eval_{tipo}_{pie}{sufijo}.json"
    json.dump(out, open(f"resultados/marcha/{nombre}", "w"), indent=1)
    return out


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    print(json.dumps(evaluar(sys.argv[1], n), indent=1))
