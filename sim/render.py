"""Hojas de cuadros (PNG) para ver las rutinas sin pantalla. Requiere MUJOCO_GL=egl."""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import mujoco
from PIL import Image, ImageDraw


class Camara:
    def __init__(self, r, ancho=320, alto=240, azimut=90, elev=-12, dist=0.8):
        self.r = r
        self.ren = mujoco.Renderer(r.m, alto, ancho)
        self.cam = mujoco.MjvCamera()
        self.cam.azimuth, self.cam.elevation, self.cam.distance = azimut, elev, dist
        self.cuadros = []

    def foto(self, texto=""):
        self.cam.lookat[:] = self.r.d.subtree_com[1] * np.array([1, 1, 0]) + np.array([0, 0, 0.16])
        self.ren.update_scene(self.r.d, self.cam)
        im = Image.fromarray(self.ren.render())
        if texto:
            ImageDraw.Draw(im).text((6, 6), texto, fill=(0, 0, 0))
        self.cuadros.append(im)

    def guardar(self, ruta, columnas=6):
        n = len(self.cuadros)
        if not n:
            return
        w, h = self.cuadros[0].size
        filas = (n + columnas - 1) // columnas
        hoja = Image.new("RGB", (w * min(n, columnas), h * filas), "white")
        for i, im in enumerate(self.cuadros):
            hoja.paste(im, ((i % columnas) * w, (i // columnas) * h))
        hoja.save(ruta)
