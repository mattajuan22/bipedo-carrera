"""Ensamble de la pierna izquierda: qué va en cada eslabón, cinemática directa y mallas."""
import functools
import cadquery as cq
import manifold3d
import numpy as np
from parametros import *
import piezas
import servo

ARTIC = ("cadera_yaw", "cadera_roll", "cadera_pitch", "rodilla", "tobillo_pitch", "tobillo_roll")
EJE = {"cadera_yaw": (0, 0, 1), "cadera_roll": (1, 0, 0), "cadera_pitch": (0, -1, 0),
       "rodilla": (0, 1, 0), "tobillo_pitch": (0, 1, 0), "tobillo_roll": (1, 0, 0)}

# eslabón: (origen en el marco del anterior, piezas, carcasas que lleva, discos que lleva)
ESLABONES = [
    ("base", (0, 0, 0), ["base"], ["cadera_yaw"], []),
    ("cadera_yaw", (0, 0, 0), ["soporte_cadera"], ["cadera_roll"], ["cadera_yaw"]),
    ("cadera_roll", (0, 0, 0), ["cruceta_cadera"], [], ["cadera_roll", "cadera_pitch"]),
    ("cadera_pitch", (0, 0, 0), ["muslo"], ["cadera_pitch", "rodilla"], []),
    ("rodilla", (0, 0, -MUSLO), ["tibia"], ["tobillo_pitch"], ["rodilla"]),
    ("tobillo_pitch", (0, 0, -TIBIA), ["cruceta_tobillo"], [], ["tobillo_pitch", "tobillo_roll"]),
    ("tobillo_roll", (0, 0, 0), ["pie", "suela", "dedo"], ["tobillo_roll"], []),
]


def _malla(forma, tol=0.05, ang=0.15):
    v, t = forma.tessellate(tol, ang)
    return np.array([p.toTuple() for p in v]), np.array(t)


def _manifold(wp):
    v, t = _malla(wp.val())
    # unir vértices repetidos entre caras y quitar triángulos degenerados
    _, i, inv = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True)
    t = inv.reshape(-1)[t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    r = manifold3d.Manifold(manifold3d.Mesh(np.asarray(v[i], np.float32), np.asarray(t, np.uint32)))
    assert r.status() == manifold3d.Error.NoError, r.status()
    return r


def sitio_en_eslabon(art, eslabon):
    """Origen, xdir y normal del servo de `art` en el marco de `eslabon`."""
    _, o, x, n = servo.SITIO[art]
    if eslabon == art and art in ("rodilla", "tobillo_pitch"):
        o = (0, 0, 0)                 # discos en el origen del eslabón que mueven (rodilla, tobillo)
    return o, x, n


@functools.lru_cache(None)
def solidos():
    """{eslabón: {nombre: Workplane}} con piezas y servos, cada uno en el marco de su eslabón."""
    c, d = servo.carcasa(), servo.discos()
    out = {}
    for nombre, _, ps, carcasas, discos in ESLABONES:
        e = {p: piezas.PIEZAS[p][0]() for p in ps}
        for a in carcasas:
            e[f"servo_{a}"] = servo.poner(c, *sitio_en_eslabon(a, nombre))
        for a in discos:
            e[f"discos_{a}"] = servo.poner(d, *sitio_en_eslabon(a, nombre))
        out[nombre] = e
    return out


@functools.lru_cache(None)
def manifolds():
    return {e: {n: _manifold(w) for n, w in s.items()} for e, s in solidos().items()}


def _rot(eje, grados):
    a = np.radians(grados)
    x, y, z = eje
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def cinematica(q):
    """q: grados por articulación. Devuelve {eslabón: (R, p)} en el marco de la cadera."""
    R, p, out = np.eye(3), np.zeros(3), {}
    for nombre, o, *_ in ESLABONES:
        p = p + R @ np.array(o, float)
        if nombre in EJE:
            R = R @ _rot(EJE[nombre], q.get(nombre, 0.0))
        out[nombre] = (R, p)
    return out


def ubicar(m, R, p):
    return m.transform(np.hstack([R, p.reshape(3, 1)]))
