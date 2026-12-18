"""Estudio: ¿cuánto influye el largo del brazo en levantarse boca abajo (R1)?"""
import os, sys, json
os.environ.setdefault("MUJOCO_GL", "egl")
import levantarse as L, terreno

if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), L.HF)
    postura = sys.argv[1] if len(sys.argv) > 1 else "boca abajo"
    out = {}
    for b, a in ((0.08, 0.09), (0.11, 0.13)):
        L.AJUSTES.clear(); L.AJUSTES.update(brazo=b, antebrazo=a)
        claves, f = L.optimizar("R1", postura, gens=80, popsize=24, reinicios=1)
        ev = L.evaluar("R1", postura, claves, n=30)
        out[f"brazo {b + a:.2f} m"] = {"costo": f, "evaluacion": ev, "claves": claves}
        print(b + a, f, json.dumps(ev), flush=True)
        json.dump(out, open(f"resultados/estudio_brazo_{postura.replace(' ', '_')}.json", "w"), indent=1)
