"""Piezas imprimibles de la pierna izquierda. Cada una en su marco:

base, soporte_cadera, cruceta_cadera, muslo: origen en el centro de la cadera (cruce roll/pitch).
tibia: origen en el eje de la rodilla. cruceta_tobillo, pie, suela, dedo: origen en el centro del tobillo.
"""
import math
import cadquery as cq
from parametros import *
import servo
from servo import _caja, _cil, jaula, oreja, agujeros_oreja, poner, SITIO

Y0 = S_DISCO + HOLGURA_DISCO       # cara interior de las orejas
Y1 = Y0 + OREJA_E


def _en_sitio(obj, art):
    _, o, x, n = SITIO[art]
    return poner(obj, o, x, n)


def _prisma(pts, y0, y1):
    """Polígono (x, z) extruido entre y0 e y1."""
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)


def _orejas_en(art, origen=None, recorte=None):
    _, o, x, n = SITIO[art]
    o = o if origen is None else origen
    s = poner(oreja(1, recorte), o, x, n).union(poner(oreja(-1, recorte), o, x, n))
    h = poner(agujeros_oreja(1, 8), o, x, n).union(poner(agujeros_oreja(-1, 8), o, x, n))
    return s, h


def soporte_cadera():
    """Une el disco del yaw (arriba) con la carcasa del servo de roll (atrás)."""
    s = _en_sitio(jaula(3.0), "cadera_roll")
    z0 = S_LARGO - S_FRENTE + HOLGURA
    x0, x1 = X_ROLL - 17.8, 3.0
    s = s.union(_caja((x0, x1), (-15.1, 15.1), (z0, z0 + 6)))
    # cuña por debajo, en el hueco que dejan libre el muslo y la cruceta
    s = s.union(_prisma([(X_ROLL + Y0 - 0.9, z0 + 1), (11, 40), (11, 38), (3, 29), (-9, 27), (X_ROLL + Y0 - 0.9, 25)], -15.35, 15.35))
    # nervios laterales
    for y in ((-15.35, -10.35), (10.35, 15.35)):
        s = s.union(_prisma([(x0, z0), (x1, z0), (x1, 47), (-24, 47), (-29, 52), (-46, 52), (x0, 44)], *y))
    # apoyo del rodamiento y eje hueco; el cono deja pasar el muslo a 140 grados
    eje = (cq.Workplane("XZ").polyline([(0, 38), (11, 38), (14.8, 42.5), (14.8, 48), (ROD_DI / 2 - 0.05, 48),
                                        (ROD_DI / 2 - 0.05, Z_DISCO_YAW - HOLGURA_DISCO), (0, Z_DISCO_YAW - HOLGURA_DISCO)])
           .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    s = s.union(eje)
    _, o, x, n = SITIO["cadera_yaw"]
    return s.cut(poner(agujeros_oreja(1, 40, AGARRE_YAW), o, x, n))


def base():
    """Media pelvis para el banco: lleva el servo de yaw y el rodamiento 6805. Cuatro agujeros M4."""
    s = _en_sitio(jaula(3.0), "cadera_yaw")
    zp = Z_DISCO_YAW + S_DISCO - S_CARA - HOLGURA / 2 - PLACA
    s = s.union(_caja((-56, 20), (-40, 40), (zp - 1.7, zp + PLACA)).edges("|Z").fillet(6))
    alojo = (cq.Workplane("XZ").polyline([(0, 48), (20.3, 48), (25, 54), (25, zp + PLACA), (0, zp + PLACA)])
             .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    s = s.union(alojo)
    s = s.cut(_cil(ROD_DE / 2 + 0.08, 40, 48 + ROD_A + 0.05)).cut(_cil(16.0, 40, 57)).cut(_cil(11.2, 50, 61.2))
    # el servo de yaw vuelve a quedar libre tras unir la placa
    m, c = S_ANCHO / 2 + HOLGURA, S_CARA + HOLGURA / 2
    zc = Z_DISCO_YAW + S_DISCO
    s = s.cut(_caja((S_FRENTE - S_LARGO - HOLGURA, 30), (-m, m), (zc - c, zc + c)))
    s = s.cut(_caja((-33.7, 0), (-8.9, 8.9), (zp - 0.0, zc)))
    k = agujeros_m2_cara_disco()
    s = s.cut(k)
    for x in (-48, 12):
        for y in (-32, 32):
            s = s.cut(_cil(2.25, 40, 70, x, y))
    return s


def agujeros_m2_cara_disco():
    """Acceso desde abajo a los dos M2 de la cara del disco en la base."""
    s = None
    zp = Z_DISCO_YAW + S_DISCO - S_CARA - HOLGURA / 2
    for y in (-S_AGUJ_Y, S_AGUJ_Y):
        a = _cil(1.15, 40, zp + 1, S_AGUJ_CERCA, y).union(_cil(2.1, 40, zp - 1.9, S_AGUJ_CERCA, y))
        s = a if s is None else s.union(a)
    return s


def _frente_cruceta(brazo_int, brazo_ext, z_placa, recorte=None):
    """Orejas del pitch + dos brazos + placa delantera del roll. Los brazos (zmin, zmax) son tangentes a la oreja
    donde el giro lo permite: en un ensayo de esfuerzos, el escalón entre brazo y oreja era lo primero en romperse."""
    s, h = _orejas_en("cadera_pitch", (0, 0, 0))
    if recorte:
        s = s.intersect(_caja((-60, 60), (-40, 40), recorte))
    xa, xb = X_ROLL + Y0, X_ROLL + Y1            # placa delantera
    for y, z in (((-Y1, -Y0), brazo_int), ((Y0, Y1), brazo_ext)):
        s = s.union(_caja((xa, 0), y, z))
    s = s.union(_caja((xa, xb), (-Y1, Y1), z_placa))
    return s, h


def cruceta_cadera():
    """Marco rígido entre el roll (dos discos, atrás) y el pitch (dos discos, a los lados)."""
    s, h = _frente_cruceta((-7, OREJA_R_LOCO), (-11, OREJA_R), (-11, 10))
    r, hr = _orejas_en("cadera_roll")
    s = s.union(r)
    xt0, xt1 = X_ROLL - Y1, X_ROLL - Y0
    s = s.union(_caja((xt0, xt1), (-Y1, Y1), (-11.5, 2.5)))
    for y in ((-Y1, -Y0), (Y0, Y1)):
        s = s.union(_caja((xt0, X_ROLL + Y1), y, (-12, 0)))
    return s.cut(h).cut(hr)


def cruceta_tobillo():
    """Como la de la cadera, pero solo con el brazo interior: por fuera sale la carcasa del servo."""
    s, h = _frente_cruceta((-9, 4.5), (-9, OREJA_R), (-9, 9), recorte=(-9, 20))
    r, hr = _orejas_en("tobillo_roll")
    s = s.union(r.intersect(_caja((-90, 0), (-40, 40), (-9, 9))))
    xt0, xt1 = X_ROLL - Y1, X_ROLL - Y0
    s = s.union(_caja((xt0, xt1), (-Y1, 0), (-8, 8)))
    s = s.union(_caja((xt0, X_ROLL + Y1), (-Y1, -Y0), (-6.5, 8)))
    return s.cut(h).cut(hr)


def _puente(z0, z1, ventana_afuera=True):
    """Tramo hueco entre jaulas: dos paredes laterales unidas por las placas de los extremos."""
    m, c = S_ANCHO / 2 + HOLGURA + PARED, S_CARA + HOLGURA / 2 + PLACA
    s = _caja((-m, m), (-c, c), (z0, z1))
    alto, zc = z1 - z0 - 6, (z0 + z1) / 2
    s = s.cut(cq.Workplane("YZ", origin=(-30, 0, zc)).rect(2 * c - 9, alto).extrude(60).edges("|X").fillet(4))
    y = 30 if ventana_afuera else 0
    s = s.cut(cq.Workplane("XZ", origin=(0, y, zc)).rect(17, alto - 2).extrude(y + 30).edges("|Y").fillet(5))
    return s


def muslo():
    """Lleva las carcasas de los servos de pitch de cadera y de rodilla."""
    f = S_LARGO - S_FRENTE + HOLGURA
    s = _en_sitio(jaula(3.0), "cadera_pitch").union(_en_sitio(jaula(3.0), "rodilla"))
    return s.union(_puente(-MUSLO + f, -f))


def tibia():
    """Orejas en la rodilla y carcasa del servo de pitch del tobillo abajo."""
    f = S_LARGO - S_FRENTE + HOLGURA
    s, h = _orejas_en("rodilla", (0, 0, 0))
    # cuellos: por dentro el borde trasero se recorta para no tocar los conectores del servo al doblar la rodilla.
    # El de afuera lleva todo el par (el disco loco gira libre) y baja como refuerzo por el costado de la caja.
    s = s.union(_prisma([(OREJA_R_LOCO, 0), (13, -20), (13, -30), (8, -42), (-8, -42), (-11, -30), (-5.5, -20), (-5.5, -11), (-8.5, -5.5), (0, 0)], -Y1, -Y0))
    s = s.union(_prisma([(OREJA_R, 0), (13, -20), (13, -32), (9, -58), (-9, -58), (-13, -32), (-OREJA_R, 0)], Y0, Y1)
                .cut(cq.Workplane("YZ", origin=(-30, 0, 0)).polyline([(Y1, -34), (Y0, -58), (Y0, -70), (40, -70), (40, -34)]).close().extrude(60)))
    # travesaño y transición a la caja
    m, c = S_ANCHO / 2 + HOLGURA + PARED, S_CARA + HOLGURA / 2 + PLACA
    s = s.union(_prisma([(13, -19), (13, -31), (-9, -31), (-5.5, -22), (-5.5, -19)], -Y1, Y1))
    s = s.union(_caja((-12, 13), (-c, c), (-37, -30))).union(_puente(-TIBIA + f, -36.5, ventana_afuera=False))
    # los refuerzos se unen a la caja, que es más angosta
    s = s.union(_prisma([(11, -28), (8, -42), (-8, -42), (-10, -30)], -Y1 + 1, -c + 1))
    s = s.union(_prisma([(11, -28), (9, -58), (-9, -58), (-10, -30)], c - 1, Y0 + 0.01))
    s = s.union(_en_sitio(jaula(3.0), "tobillo_pitch"))
    # paso de cables por el centro del travesaño
    s = s.cut(cq.Workplane("XY", origin=(4, 0, -45)).rect(9, 20).extrude(40).edges("|Z").fillet(3))
    return s.cut(h)


# --- Pie P2 ----------------------------------------------------------------------------------
def fondo_suela(x):
    a, b = PIE_PLANO
    if x < a:
        return -ALTO_TOBILLO + R_TALON - math.sqrt(R_TALON ** 2 - (a - x) ** 2)
    if x > b:
        return -ALTO_TOBILLO + R_PUNTA - math.sqrt(R_PUNTA ** 2 - (x - b) ** 2)
    return -ALTO_TOBILLO


def techo_suela(x):
    return max(-ALTO_TOBILLO + SUELA, fondo_suela(x) + SUELA_MIN)


def _lista(x0, x1, paso=2.5):
    """Puntos de una malla común a la suela y las placas, para que sus superficies coincidan."""
    k = math.floor(x0 / paso) + 1
    medio = []
    while k * paso < x1 - 1e-6:
        medio.append(k * paso)
        k += 1
    return [x0] + medio + [x1]


def _contorno_pie():
    x0, x1 = PIE_X
    return (_caja((x0, x1), (-PIE_ANCHO / 2, PIE_ANCHO / 2), (-60, 60)).edges("|Z").fillet(12))


TORNILLOS_SUELA = [(-8, -31), (-8, 31), (28, -31), (28, 31), (-34, -30), (62, -18), (62, 18)]


def suela():
    """TPU 95A de una pieza. En x = 45 se adelgaza y forma la bisagra del dedo."""
    xs = _lista(*PIE_X)
    s = _prisma([(x, fondo_suela(x)) for x in xs] + [(x, techo_suela(x)) for x in reversed(xs)],
                -PIE_ANCHO / 2, PIE_ANCHO / 2).intersect(_contorno_pie())
    a, b = X_DEDO - BISAGRA_LARGO / 2, X_DEDO + BISAGRA_LARGO / 2
    t = BISAGRA_ESPESOR
    s = s.cut(_prisma([(a, fondo_suela(a) + t), (b, fondo_suela(b) + t), (b, 0), (a, 0)], -50, 50))
    for x, y in TORNILLOS_SUELA:
        s = s.cut(_cil(1.7, -40, 0, x, y)).cut(_cil(3.6, -40, techo_suela(x) - 1.6, x, y))
    return s


def _placa_pie(x0, x1):
    xs = _lista(x0, x1)
    s = _prisma([(x, techo_suela(x)) for x in xs] + [(x, techo_suela(x) + PLACA_PIE) for x in reversed(xs)],
                -PIE_ANCHO / 2, PIE_ANCHO / 2).intersect(_contorno_pie())
    for x, y in TORNILLOS_SUELA:
        if x0 < x < x1:
            zt = techo_suela(x)
            s = s.union(_cil(3.8, zt - 1, zt + 6, x, y))
    return s.cut(_prisma([(x0, -60), (x1, -60)] + [(x, techo_suela(x)) for x in reversed(xs)], -60, 60))


def _roscas_pie(s, x0, x1):
    for x, y in TORNILLOS_SUELA:
        if x0 < x < x1:
            s = s.cut(_cil(1.25, techo_suela(x) - 1, techo_suela(x) + 5.2, x, y))
    return s


def dedo():
    a = X_DEDO + BISAGRA_LARGO / 2
    s = _placa_pie(a, PIE_X[1])
    return _roscas_pie(s, a, PIE_X[1])


def pie():
    """Placa rígida del pie con la jaula del servo de roll del tobillo en el talón (cuerpo hacia afuera)."""
    b = X_DEDO - BISAGRA_LARGO / 2
    s = _placa_pie(PIE_X[0], b)
    j = _en_sitio(jaula(3.0), "tobillo_roll")
    # la jaula baja hasta la placa
    m, c = S_ANCHO / 2 + HOLGURA, S_CARA + HOLGURA / 2 + PLACA
    zt = -ALTO_TOBILLO + SUELA
    xa, xb = X_ROLL - c, X_ROLL + c
    zapata = _caja((xa, xb), (4, S_LARGO - S_FRENTE + HOLGURA + 3), (zt, -m))
    # no invadir el volumen de la suela curva del talón
    xs = [xa - 1] + _lista(PIE_X[0], PIE_PLANO[0])
    zapata = zapata.cut(_prisma([(x, -60) for x in (xa - 1, PIE_PLANO[0])] +
                                [(x, techo_suela(max(x, PIE_X[0]))) for x in reversed(xs)], -60, 60))
    s = s.union(zapata).union(j)
    # refuerzo del talón, bajo la cruceta
    techo = (cq.Workplane("YZ", origin=(-80, 0, 0)).polyline([(-17, zt), (-17, -18.4), (-4.3, -13), (4.3, -13), (17, -18.4), (17, zt)])
             .close().extrude(90))
    s = s.union(_prisma([(PIE_X[0] + 3, zt + 1), (-8, zt + 1), (-8, -15.8), (-11, -13), (PIE_X[0] + 3, -13)], -17, 17).intersect(techo)
                .cut(_prisma([(-70, -60), (PIE_PLANO[0], -60)] +
                             [(x, techo_suela(x)) for x in reversed(_lista(PIE_X[0], PIE_PLANO[0]))] + [(-70, 0)], -60, 60)))
    # umbral entre la carcasa y la cruceta: evita la esquina viva donde empieza la jaula
    s = s.union(_caja((xb - 3.2, xb - 0.4), (-9, 6), (zt, -10.9)))
    # nervios que llevan el par del tobillo a la zona delantera; quedan por fuera del giro de la cruceta (|y| < 27)
    s = s.union(_prisma([(xb - 3, zt + 1), (b, zt + 1), (b, zt + 5), (0, zt + 17), (xb + 2, m + 1), (xb - 3, m + 1)], 28, 34.5))
    s = s.union(_prisma([(-30, zt + 1), (b, zt + 1), (b, zt + 5), (0, zt + 15), (-18, zt + 15), (-30, zt + 6)], -34.5, -28.5))
    s = s.cut(_en_sitio(servo.carcasa().union(_caja((-32, 0), (-9, 9), (0, S_RESALTE + 0.6))), "tobillo_roll"))
    s = _roscas_pie(s, PIE_X[0], b)
    # interruptores táctiles de 6 x 6 mm bajo la placa: talón y punta
    for x, y in ((-22, -18), (22, 0)):
        s = s.cut(_caja((x - 3.2, x + 3.2), (y - 3.2, y + 3.2), (-40, zt + 8)))
    return s


PIEZAS = {
    "base": (base, "PETG"),
    "soporte_cadera": (soporte_cadera, "PETG"),
    "cruceta_cadera": (cruceta_cadera, "PETG"),
    "muslo": (muslo, "PETG"),
    "tibia": (tibia, "PETG"),
    "cruceta_tobillo": (cruceta_tobillo, "PETG"),
    "pie": (pie, "PETG"),
    "dedo": (dedo, "PETG"),
    "suela": (suela, "TPU"),
}
