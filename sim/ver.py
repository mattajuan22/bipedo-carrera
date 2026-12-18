"""Renderiza una rutina de levantarse como hoja de cuadros. Uso: python ver.py R1 "boca abajo" [archivo.json] [salida.png]"""
import os, sys, json
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import levantarse as L, render


def hoja(c, p, claves, salida, cada=0.3, suelo="plano", semilla=None):
    r = L.nuevo_robot(c, suelo)
    L.acostar(r, c, p, None if semilla is None else np.random.default_rng(semilla), suelo)
    cam = render.Camara(r, dist=0.7)
    orig = r.paso; cont = [0]; k = int(cada / r.m.opt.timestep)

    def paso(n=1):
        for _ in range(n):
            orig(); cont[0] += 1
            if cont[0] % k == 0:
                cam.foto(f"{cont[0] * r.m.opt.timestep:.1f}s")
    cam.foto("0.0s"); r.paso = paso
    m = L.ejecutar(r, c, claves)
    cam.guardar(salida, columnas=8)
    return m


if __name__ == "__main__":
    c, p = sys.argv[1], sys.argv[2]
    claves = json.load(open(sys.argv[3]))[f"{c} {p}"]["claves"] if len(sys.argv) > 3 else L.INICIAL[(c, p)]
    print(hoja(c, p, claves, sys.argv[4] if len(sys.argv) > 4 else "/tmp/hoja.png"))
