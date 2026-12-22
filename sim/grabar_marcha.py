"""Graba un video MP4 de una marcha optimizada (vista lateral que sigue al robot).

Uso: MUJOCO_GL=egl python grabar_marcha.py resultados/marcha/opt_K2_P0.json salida.mp4 [plano|adoquin] [semilla] [carpeta_mallas_cad]
"""
import os
import subprocess
import sys
import json
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import mujoco
import marcha

FPS = "33.333"


def grabar(ruta_json, salida, suelo="plano", semilla=100, duracion=7.0, ancho=640, alto=360, texto="", extra=None,
           real=None, mallas=""):
    o = json.load(open(ruta_json))
    estado = {}

    def cb(rob, t):
        if extra is not None:
            extra(rob, t)
        if "ren" not in estado:
            estado["ren"] = mujoco.Renderer(rob.m, alto, ancho)
            cam = mujoco.MjvCamera()
            cam.azimuth, cam.elevation, cam.distance = 120, -12, 0.9
            estado["cam"] = cam
            estado["ff"] = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ancho}x{alto}",
                 "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "23", salida],
                stdin=subprocess.PIPE)
            estado["k"] = 0
        estado["k"] += 1
        if estado["k"] % 3:   # 100 Hz de control -> un cuadro cada 3 pasos (33,3 cuadros/s, tiempo real)
            return
        cam = estado["cam"]
        cam.lookat[:] = rob.d.subtree_com[1] * np.array([1, 1, 0]) + np.array([0, 0, 0.17])
        estado["ren"].update_scene(rob.d, cam)
        estado["ff"].stdin.write(estado["ren"].render().tobytes())

    res = marcha.correr(o["tipo"], o["params"], pie=o["pie"], suelo=suelo, semilla=semilla, duracion=duracion, al_paso=cb,
                        real=real, mallas=mallas)
    estado["ff"].stdin.close()
    estado["ff"].wait()
    return res


if __name__ == "__main__":
    suelo = sys.argv[3] if len(sys.argv) > 3 else "plano"
    sem = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    cond = None
    if len(sys.argv) > 5:       # carpeta con las mallas del CAD: graba con las piezas reales (informe 13)
        import real
        cond = real.condiciones(rodilla=json.load(open(sys.argv[1])).get("rodilla") or "STS3215")
    r = grabar(sys.argv[1], sys.argv[2], suelo, sem, real=cond, mallas=sys.argv[5] if cond else "")
    print({k: v for k, v in r.items() if k != "hist"})
