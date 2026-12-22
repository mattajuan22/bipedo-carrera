"""Graba un video de una marcha y, a la vez, guarda el ángulo y el par de la rodilla derecha (servo y resorte).

Uso: MUJOCO_GL=egl python grabar_con_rodilla.py opt.json salida.mp4 [plano|adoquin|adoquin_suave] [semilla]
Escribe además salida.json con t, ángulo de rodilla (grados), par del servo visto en la rodilla y par del resorte (N·m).
"""
import json
import os
import sys
os.environ.setdefault("MUJOCO_GL", "egl")
import grabar_marcha

if __name__ == "__main__":
    ruta, salida = sys.argv[1], sys.argv[2]
    suelo = sys.argv[3] if len(sys.argv) > 3 else "plano"
    sem = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    registro = dict(t=[], q=[], tau_servo=[], tau_resorte=[], contacto=[])
    import numpy as np

    def extra(rob, t):
        i = rob.idx("rodilla_der")
        registro["t"].append(round(t, 3))
        registro["q"].append(float(np.degrees(rob.q()[i])))
        registro["tau_servo"].append(float(rob.tau[i]))
        registro["tau_resorte"].append(float(rob.tau_resorte[i]))

    r = grabar_marcha.grabar(ruta, salida, suelo, sem, extra=extra)
    json.dump(registro, open(salida.replace(".mp4", ".json"), "w"))
    print({k: v for k, v in r.items() if k != "hist"})
