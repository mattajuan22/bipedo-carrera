"""Servo STS3215: volumen para el ensamble y para comprobar choques, y las dos formas de sujetarlo."""
import cadquery as cq
from parametros import *


def _caja(x, y, z):
    return (cq.Workplane("XY").box(x[1] - x[0], y[1] - y[0], z[1] - z[0], centered=False)
            .translate((x[0], y[0], z[0])))


def _cil(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(r).extrude(z1 - z0)


def carcasa():
    """Parte fija: carcasa, resaltes y conectores enchufados."""
    m = S_ANCHO / 2
    s = _caja((S_FRENTE - S_LARGO, S_FRENTE), (-m, m), (-S_CARA, S_CARA)).edges("|Z").fillet(2)
    s = s.union(_caja((-31.3, -13.0), (-8.5, 8.5), (S_CARA, S_RESALTE)))
    s = s.union(_caja((-31.3, -21.0), (-8.5, 8.5), (-S_RESALTE, -S_CARA)))
    return s.union(_caja(S_ENCHUFE_X, (-S_ENCHUFE_Y, S_ENCHUFE_Y), (-S_CARA - S_ENCHUFE_ALTO, -S_CARA)))


def discos():
    """Parte que gira: disco principal (+z) y disco loco (-z)."""
    s = _cil(S_DISCO_D / 2, S_CARA + 1.9, S_DISCO).union(_cil(S_DISCO_D / 2, -S_DISCO, -S_CARA - 1.9))
    return s.union(_cil(4, -S_CARA - 2, S_CARA + 2))


def jaula(fondo=3.0):
    """Jaula que recibe la carcasa. El servo entra por el extremo del eje (+x), antes de ponerle los discos,
    y se fija con 6 tornillos M2x6: dos en la cara del disco principal y cuatro en la del disco loco."""
    x_int = S_FRENTE - S_LARGO - HOLGURA
    m = S_ANCHO / 2 + HOLGURA
    c = S_CARA + HOLGURA / 2
    x_pared = -22.0
    s = _caja((x_int - fondo, x_pared), (-m - PARED, m + PARED), (-c - PLACA, c + PLACA))
    s = s.union(_caja((x_pared - 1, -4.8), (-14.0, 14.0), (-c - PLACA, c + PLACA)))
    s = s.cut(_caja((x_int, 5), (-m, m), (-c, c)))
    s = s.cut(_caja((x_pared, 5), (-20, 20), (-c, c)))
    # ranuras por donde pasan los resaltes al deslizar el servo, y ventana de los conectores
    s = s.cut(_caja((x_int + 1.5, 5), (-8.9, 8.9), (-30, 30)))
    s = s.cut(_caja((S_ENCHUFE_X[0] - 1.5, S_ENCHUFE_X[1] + 0.2), (-S_ENCHUFE_Y - 0.6, S_ENCHUFE_Y + 0.6), (-30, -c)))
    for lado in (-1, 1):
        y = lado * S_AGUJ_Y
        for x, sz in ((S_AGUJ_CERCA, 1), (S_AGUJ_CERCA, -1), (S_AGUJ_LEJOS_LOCO, -1)):
            ext = c + PLACA
            z = sorted((sz * c, sz * (ext + 1)))
            s = s.cut(_cil(1.15, z[0], z[1], x, y))
            z = sorted((sz * (ext - 1.35), sz * (ext + 1)))
            s = s.cut(_cil(2.1, z[0], z[1], x, y))
    return s


def oreja(signo, recorte=None):
    """Oreja que se atornilla a un disco (signo +1 principal, -1 loco). recorte = (ymin, ymax) la aplana."""
    a = S_DISCO + HOLGURA_DISCO
    z = sorted((signo * a, signo * (a + OREJA_E)))
    s = _cil(OREJA_R if signo > 0 else OREJA_R_LOCO, z[0], z[1])
    if recorte:
        s = s.intersect(_caja((-20, 20), recorte, (-40, 40)))
    return s


def agujeros_oreja(signo, largo_cabeza=30.0, agarre=OREJA_AGARRE):
    """Herramienta de corte: 4 pasos M3 con avellanado recto y el acceso al tornillo central."""
    a = S_DISCO + HOLGURA_DISCO
    def tramo(r, d0, d1, x=0, y=0):
        z = sorted((signo * (a + d0), signo * (a + d1)))
        return _cil(r, z[0], z[1], x, y)
    k = S_DISCO_PCD / 2 * 2 ** -0.5
    s = tramo(3.2, -1, largo_cabeza)
    for x in (-k, k):
        for y in (-k, k):
            s = s.union(tramo(1.65, -1, largo_cabeza, x, y)).union(tramo(2.9, agarre, largo_cabeza, x, y))
    return s


def poner(obj, origen, xdir, normal):
    """Lleva un sólido del marco del servo a su sitio en la pieza."""
    return cq.Workplane(obj=obj.val().moved(cq.Plane(origin=origen, xDir=xdir, normal=normal).location))


# Orientación de cada servo en su pieza: (pieza que lleva la carcasa, origen, xdir, normal).
# xdir apunta del cuerpo hacia el extremo corto; normal, hacia el disco principal.
SITIO = {
    "cadera_yaw": ("base", (0, 0, Z_DISCO_YAW + S_DISCO), (1, 0, 0), (0, 0, -1)),
    "cadera_roll": ("soporte_cadera", (X_ROLL, 0, 0), (0, 0, -1), (1, 0, 0)),
    "cadera_pitch": ("muslo", (0, 0, 0), (0, 0, 1), (0, 1, 0)),
    "rodilla": ("muslo", (0, 0, -MUSLO), (0, 0, -1), (0, 1, 0)),
    "tobillo_pitch": ("tibia", (0, 0, -TIBIA), (0, 0, -1), (0, 1, 0)),
    "tobillo_roll": ("pie", (X_ROLL, 0, 0), (0, -1, 0), (1, 0, 0)),
}
