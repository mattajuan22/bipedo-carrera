"""Comprobaciones del CAD: ajustes, rangos, choques en las posturas simuladas y masas.

python verificar.py        (unos 40 s; sale con error si algo choca)
poses_simuladas.csv: posturas de las dos piernas sacadas de la marcha K4 + P2 con control y de la rutina de
levantarse. En la pierna derecha, yaw y roll ya tienen el signo de su espejo.
"""
import csv
import os
import itertools
import json
import math
import sys
from multiprocessing import Pool
import numpy as np
from parametros import *
import ensamble as E

UMBRAL = 0.5            # mm3; por debajo es error de la malla
SEP_CADERA = 45.0
ORDEN = [e[0] for e in E.ESLABONES]


def _pareja_propia(a, b):
    """Los discos giran dentro de su propia carcasa: ese solape es el eje del servo."""
    return a.split("_", 1)[-1] == b.split("_", 1)[-1] and {a.split("_")[0], b.split("_")[0]} == {"servo", "discos"}


def _en_mundo(q):
    T = E.cinematica(q)
    return {e: {n: E.ubicar(m, *T[e]) for n, m in s.items()} for e, s in E.manifolds().items()}


def _solape(a, b):
    A, B = a.bounding_box(), b.bounding_box()
    if any(A[i] > B[i + 3] or B[i] > A[i + 3] for i in range(3)):
        return 0.0
    return (a ^ b).volume()


def choques(q, W=None):
    W = W or _en_mundo(q)
    out = []
    for e1, e2 in itertools.combinations(ORDEN, 2):
        for a, b in itertools.product(W[e1], W[e2]):
            if not _pareja_propia(a, b):
                v = _solape(W[e1][a], W[e2][b])
                if v > UMBRAL:
                    out.append((a, b, round(v, 1)))
    return out


def ajustes_fijos():
    out = []
    for s in E.manifolds().values():
        for a, b in itertools.combinations(s, 2):
            v = _solape(s[a], s[b])
            if v > UMBRAL:
                out.append((a, b, round(v, 1)))
    return out


def _rango(j):
    """Recorre el rango de un eje con los demás en cero; la rodilla, con la cadera a 45°, porque con la pierna
    recta hacia atrás el talón llega antes al soporte de la cadera (ver _rodilla_recta)."""
    a, b = RANGO[j]
    otros = {"cadera_pitch": 45.0} if j == "rodilla" else {}
    return j, [(round(float(v)), c) for v in np.linspace(a, b, 12) if (c := choques({**otros, j: v}))]


def _rodilla_recta():
    """Mayor flexión de rodilla sin choque con la cadera y el tobillo en cero."""
    v = 80
    while v < RANGO["rodilla"][1] and not choques({"rodilla": v + 1}):
        v += 1
    return v


def _pose(fila):
    origen, izq, der = fila
    Wi, Wd = _en_mundo(izq), _en_mundo(der)
    c = choques(izq, Wi) + choques(der, Wd)
    # pierna contra pierna: la derecha es el espejo en y; caderas a ±45 mm
    # (la base no cuenta: es el soporte de banco, no la pelvis)
    adentro = [min(m.bounding_box()[1] for e in ORDEN[1:] for m in W[e].values()) for W in (Wi, Wd)]
    if sum(adentro) + 2 * SEP_CADERA > 0:
        return origen, izq, der, c
    for e1, e2 in itertools.product(ORDEN[1:], ORDEN[1:]):
        for a, A in Wi[e1].items():
            A = A.translate((0, SEP_CADERA, 0))
            for b, B in Wd[e2].items():
                v = _solape(A, B.mirror((0, 1, 0)).translate((0, -SEP_CADERA, 0)))
                if v > UMBRAL:
                    c.append((a + "|izq", b + "|der", round(v, 1)))
    return origen, izq, der, c


def leer_poses():
    filas = []
    for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poses_simuladas.csv"))):
        filas.append((r["origen"], *({j: float(r[f"{l}_{j}"]) for j in E.ARTIC} for l in ("izq", "der"))))
    return filas


def masas():
    """Masa, centro de masa (mm) e inercia (g·mm2, en el centro de masa) de cada eslabón, en su marco."""
    import piezas
    out = {}
    for nombre, *_ in E.ESLABONES:
        partes = []
        for n, w in E.solidos()[nombre].items():
            if n.startswith("discos"):
                continue                       # su masa ya está en la del servo
            v = w.val()
            if n.startswith("servo"):
                m = S_MASA
            else:
                mat = piezas.PIEZAS[n][1]
                m = v.Volume() * DENSIDAD[mat] * LLENADO[mat]
            c = np.array(v.Center().toTuple())
            I = np.array(v.matrixOfInertia(v)) * m / v.Volume()
            partes.append((n, m, c, I))
        M = sum(p[1] for p in partes)
        if not M:
            continue
        c = sum(p[1] * p[2] for p in partes) / M
        I = sum(p[3] + p[1] * (np.dot(p[2] - c, p[2] - c) * np.eye(3) - np.outer(p[2] - c, p[2] - c)) for p in partes)
        out[nombre] = dict(masa_g=round(M, 1), centro_mm=[round(float(x), 1) for x in c],
                           inercia_g_mm2=[[round(float(x)) for x in f] for f in I],
                           partes={p[0]: round(p[1], 1) for p in partes})
    return out


def rigidez_bisagra(E_mpa=60.0):
    """Rigidez de giro de la bisagra de TPU como lámina a flexión, N·m/rad. E es un supuesto."""
    I = PIE_ANCHO * BISAGRA_ESPESOR ** 3 / 12
    return E_mpa * I / BISAGRA_LARGO / 1000


if __name__ == "__main__":
    mal = False
    fijos = ajustes_fijos()
    print("Solapes entre piezas del mismo eslabón:", fijos or "ninguno")
    mal |= bool(fijos)
    with Pool(4) as pool:                      # hereda las mallas ya calculadas
        for j, r in pool.imap(_rango, RANGO):
            print(f"{j:14s} {RANGO[j]}: {r or 'libre'}")
            mal |= bool(r)
        recta = pool.apply_async(_rodilla_recta)
        res = pool.map(_pose, leer_poses(), chunksize=8)
        print("Rodilla con la cadera recta: hasta", recta.get(), "grados")
    for origen in ("marcha", "levantarse"):
        rs = [r for r in res if r[0] == origen]
        con = [r for r in rs if r[3]]
        entre = sum(all("|" in a for a, *_ in r[3]) for r in con)
        print(f"Posturas de {origen}: {len(rs)}, con choque {len(con)} ({entre} solo entre los dos pies o piernas)")
        pares = {}
        for r in con:
            for a, b, v in r[3]:
                n, m, _ = pares.get((a, b), (0, 0, None))
                pares[a, b] = (n + 1, max(m, v), r[1:3] if v > m else pares[a, b][2])
        for (a, b), (n, v, q) in sorted(pares.items(), key=lambda t: -t[1][1]):
            print(f"   {a} / {b}: {n} posturas, hasta {v} mm3")
        mal |= len(con) > entre            # el roce entre piernas se informa, no invalida la pieza
    ms = masas()
    for e, d in ms.items():
        print(f"{e:14s} {d['masa_g']:6.1f} g  centro {d['centro_mm']}  {d['partes']}")
    print(f"Pierna sin la base: {sum(d['masa_g'] for e, d in ms.items() if e != 'base'):.0f} g")
    print(f"Bisagra del dedo: {rigidez_bisagra():.2f} N·m/rad (objetivo 0,8)")
    sys.exit(mal)
