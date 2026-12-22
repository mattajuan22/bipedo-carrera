"""Convierte la pierna del CAD en datos para simular (sim/cad_pierna.json).

Lee medidas_pierna.json y las mallas que exporta cad/exportar.py y guarda, por eslabón, masa, centro, inercia y
un casco convexo de pocos vértices por pieza (para los choques). Unidades: m, kg. Solo la pierna izquierda.

Uso: python importar_cad.py <carpeta con medidas_pierna.json y malla/>
"""
import glob
import json
import os
import sys
import numpy as np
import trimesh

AQUI = os.path.dirname(os.path.abspath(__file__))
SIN_CHOQUE = ("suela", "dedo", "discos")   # la suela y el dedo se modelan con cápsulas (modelos._pie_balancin)


def casco(v, n=90):
    """Vértices extremos en n direcciones repartidas: casco convexo reducido (por dentro del real)."""
    i = np.arange(n) + 0.5
    phi, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** 0.5) * i
    dirs = np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]
    dirs = np.vstack([dirs, np.eye(3), -np.eye(3)])
    return v[np.unique((v @ dirs.T).argmax(axis=0))]


def importar(carpeta):
    med = json.load(open(os.path.join(carpeta, "medidas_pierna.json")))
    rango = {c["eslabon"]: c["rango_grados"] for c in med["cadena"] if c["rango_grados"]}
    out = dict(rango=rango, rigidez_dedo=med["rigidez_dedo_Nm_rad"], eslabones={})
    for nombre, e in med["eslabones"].items():
        cascos = {}
        for ruta in sorted(glob.glob(os.path.join(carpeta, "malla", f"{nombre}.*.stl"))):
            pieza = os.path.basename(ruta).split(".")[1]
            if not pieza.startswith(SIN_CHOQUE):
                v = casco(np.asarray(trimesh.load(ruta).convex_hull.vertices)) / 1000
                cascos[pieza] = np.round(v, 5).tolist()
        out["eslabones"][nombre] = dict(
            masa=e["masa_g"] / 1000, centro=[c / 1000 for c in e["centro_mm"]],
            inercia=[[x * 1e-9 for x in f] for f in e["inercia_g_mm2"]], cascos=cascos)
    out["masa_dedo"] = med["eslabones"]["tobillo_roll"]["partes"]["dedo"] / 1000
    return out


if __name__ == "__main__":
    d = importar(sys.argv[1])
    json.dump(d, open(os.path.join(AQUI, "cad_pierna.json"), "w"), separators=(",", ":"))
    for n, e in d["eslabones"].items():
        for p, v in e["cascos"].items():
            v = np.array(v) * 1000
            print(f"{n:14s}{p:22s}{len(v):4d} vértices  min {v.min(0).round(1)}  max {v.max(0).round(1)}")
