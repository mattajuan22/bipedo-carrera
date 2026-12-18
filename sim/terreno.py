"""Generador de adoquín de ladrillo aleatorio como heightfield de MuJoCo.

Supuestos (ladrillo estándar, sin pista medida todavía):
- ladrillo de 22 x 11 cm (±1 cm), aparejo trabado (hiladas desplazadas media pieza)
- juntas de 5 a 15 mm de ancho y 5 a 10 mm de profundidad
- cada ladrillo con desnivel aleatorio de ±5 mm (hasta 10 mm entre vecinos) e inclinación de hasta 1,5°
"""
import numpy as np
import struct

RES = 0.0025  # m por celda


def generar(lado=2.0, junta=(0.005, 0.015), prof=(0.005, 0.010), desnivel=0.005, incl_max=1.5,
            largo=0.22, ancho=0.11, semilla=0):
    rng = np.random.default_rng(semilla)
    n = int(lado / RES)
    xs = (np.arange(n) + 0.5) * RES
    X, Y = np.meshgrid(xs, xs, indexing="xy")  # filas = y, columnas = x
    base = 0.015
    H = np.zeros((n, n))
    fila_y = 0.0
    while fila_y < lado:
        a = ancho + rng.uniform(-0.01, 0.01)
        j = rng.uniform(*junta)
        desplaz = rng.uniform(0, largo)
        x0 = -desplaz
        while x0 < lado:
            l = largo + rng.uniform(-0.01, 0.01)
            jx = rng.uniform(*junta)
            dz = rng.uniform(-desnivel, desnivel)
            tx, ty = np.tan(np.radians(rng.uniform(-incl_max, incl_max, 2)))
            cx, cy = x0 + l / 2, fila_y + a / 2
            m = (X >= x0) & (X < x0 + l - jx) & (Y >= fila_y) & (Y < fila_y + a - j)
            H[m] = base + dz + tx * (X[m] - cx) + ty * (Y[m] - cy)
            x0 += l
        fila_y += a
    # juntas: profundidad aleatoria por zona, suavizada
    juntas = H == 0
    H[juntas] = base - rng.uniform(*prof)
    H = np.clip(H, 0, None)
    return H


def guardar(H, ruta, elevacion=0.03):
    """Formato binario de MuJoCo: int32 filas, int32 columnas, float32 datos normalizados."""
    datos = (H / elevacion).astype(np.float32)
    with open(ruta, "wb") as f:
        f.write(struct.pack("ii", *H.shape))
        f.write(datos.tobytes())
    lado = H.shape[0] * RES
    return (lado / 2, lado / 2, elevacion, 0.01)  # tamaño para el MJCF


if __name__ == "__main__":
    H = generar()
    print("celdas", H.shape, "alto min/max mm", 1000 * H.min(), 1000 * H.max())
    print(guardar(H, "/tmp/adoquin.bin"))
