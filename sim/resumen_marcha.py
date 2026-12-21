"""Tabla Markdown con todas las evaluaciones de marcha (resultados/marcha/eval_*.json)."""
import glob
import json

filas = []
for ruta in sorted(glob.glob("resultados/marcha/eval_*.json")):
    e = json.load(open(ruta))
    a, p = e["adoquin"], e["plano"]
    filas.append((e["tipo"], e["pie"], e.get("v_fija"), e["params"]["v"], p["caidas"], p["n"], p["v_media"],
                  a["caidas"], a["n"], a["v_media"], a["v_min"], a["frac_rodilla_sobre_nominal"], a["frac_vuelo"],
                  e["empujon_max_N"]["frontal"], e["empujon_max_N"]["lateral"], ruta.split("/")[-1]))

print("| Marcha | Pie | v pedida | Plano: caídas | Plano: v real | Adoquín: caídas | Adoquín: v real (mín) | Rodilla sobre nominal | Vuelo | Empujón máx. (frontal / lateral) | Archivo |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for f in filas:
    print(f"| {f[0]} | {f[1]} | {f[3]:.2f} | {f[4]}/{f[5]} | {f[6]:.2f} | {f[7]}/{f[8]} | {f[9]:.2f} ({f[10]:.2f}) | "
          f"{100*f[11]:.0f} % | {100*f[12]:.0f} % | {f[13]:.1f} / {f[14]:.1f} N | `{f[15]}` |")
