"""Exporta la pierna: python exportar.py [carpeta]   (por defecto cad/export)

  stl/        piezas de la pierna izquierda y su espejo derecho, ya giradas para imprimir
  step/       piezas izquierdas en su marco, y pierna_izquierda.step con los servos
  pierna_izquierda.xml + malla/   modelo MuJoCo de una pierna colgada de la base
  medidas_pierna.json             ejes, rangos, masas, centros e inercias para sim/
"""
import json
import os
import sys
import cadquery as cq
import numpy as np
from parametros import *
import ensamble as E
import piezas
import servo
from verificar import masas, rigidez_bisagra

# Giro (eje, grados) que deja cada pieza en su mejor postura de impresión
POSTURA = {
    "base": ((1, 0, 0), 0), "soporte_cadera": ((1, 0, 0), 90), "cruceta_cadera": ((1, 0, 0), 180),
    "muslo": ((0, 1, 0), 90), "tibia": ((0, 1, 0), 90), "cruceta_tobillo": ((1, 0, 0), 180),
    "pie": ((1, 0, 0), 0), "dedo": ((1, 0, 0), 0), "suela": ((1, 0, 0), 180),
}


def para_imprimir(nombre, forma):
    eje, g = POSTURA[nombre]
    f = forma.rotate(cq.Vector(0, 0, 0), cq.Vector(*eje), g) if g else forma
    b = f.BoundingBox()
    return f.translate(cq.Vector(-b.center.x, -b.center.y, -b.zmin))


def galga():
    """Tramo corto de jaula, para probar el ajuste de un servo antes de imprimir lo demás."""
    return servo.jaula(3.0)


def mjcf(ms):
    """Una pierna colgada de la base; unidades SI."""
    def inercial(d):
        I = np.array(d["inercia_g_mm2"]) * 1e-9
        c = np.array(d["centro_mm"]) * 1e-3
        return (f'<inertial pos="{c[0]:.5f} {c[1]:.5f} {c[2]:.5f}" mass="{d["masa_g"] / 1000:.4f}" fullinertia="'
                + " ".join(f"{v:.4e}" for v in (I[0, 0], I[1, 1], I[2, 2], I[0, 1], I[0, 2], I[1, 2])) + '"/>')
    mallas, cuerpo, cierre = [], "", ""
    for nombre, o, ps, carcasas, discos in E.ESLABONES:
        geoms = ""
        for n in E.solidos()[nombre]:
            mallas.append(f'<mesh name="{nombre}.{n}" file="{nombre}.{n}.stl" scale="0.001 0.001 0.001"/>')
            color = "0.2 0.2 0.22 1" if n.startswith("servo") else "0.7 0.7 0.72 1" if n.startswith("discos") else \
                "0.2 0.5 0.75 1" if n == "suela" else "0.95 0.6 0.2 1"
            geoms += f'<geom type="mesh" mesh="{nombre}.{n}" rgba="{color}" contype="0" conaffinity="0" mass="0"/>\n'
        art = ""
        if nombre in E.EJE:
            a, b = RANGO[nombre]
            art = (f'<joint name="{nombre}" axis="{" ".join(map(str, E.EJE[nombre]))}" range="{a} {b}" '
                   f'armature="0.01" damping="0.05" frictionloss="0.05"/>\n')
        cuerpo += (f'<body name="{nombre}" pos="{" ".join(f"{v / 1000:.4f}" for v in o)}">\n{art}'
                   f'{inercial(ms[nombre])}\n{geoms}')
        cierre += "</body>\n"
    planta = f'<site name="planta" pos="0.015 0 {-ALTO_TOBILLO / 1000}"/>\n'
    return (f'<mujoco model="pierna_izquierda_R1">\n<compiler angle="degree" autolimits="true" meshdir="malla"/>\n'
            f'<asset>\n' + "\n".join(mallas) + f'\n</asset>\n<worldbody>\n<light pos="0 0 2"/>\n{cuerpo}{planta}{cierre}'
            f'</worldbody>\n</mujoco>\n')


def main(dest):
    for d in ("stl", "step", "malla"):
        os.makedirs(os.path.join(dest, d), exist_ok=True)
    formas = {n: E.solidos()[e][n].val() for e, _, ps, *_ in E.ESLABONES for n in ps}
    for n, f in formas.items():
        cq.exporters.export(cq.Workplane(obj=f), f"{dest}/step/{n}.step")
        esp = f.mirror("XZ")
        for lado, g in (("izq", f), ("der", esp)):
            cq.exporters.export(cq.Workplane(obj=para_imprimir(n, g)), f"{dest}/stl/{n}_{lado}.stl",
                                tolerance=0.03, angularTolerance=0.15)
    g = galga().val()
    cq.exporters.export(cq.Workplane(obj=g.translate(cq.Vector(0, 0, -g.BoundingBox().zmin))),
                        f"{dest}/stl/0_prueba_de_ajuste_servo.stl", tolerance=0.03, angularTolerance=0.15)
    ens = cq.Assembly(name="pierna_izquierda")
    T = E.cinematica({})
    for e, s in E.solidos().items():
        for n, w in s.items():
            color = cq.Color(.2, .2, .22) if n.startswith("servo") else cq.Color(.7, .7, .72) if n.startswith("discos") \
                else cq.Color(.2, .5, .75) if n == "suela" else cq.Color(.95, .6, .2)
            ens.add(w, name=n, loc=cq.Location(cq.Vector(*T[e][1])), color=color)
            cq.exporters.export(w, f"{dest}/malla/{e}.{n}.stl", tolerance=0.1, angularTolerance=0.3)
    ens.export(f"{dest}/step/pierna_izquierda.step")
    ms = masas()
    med = dict(
        nota="Pierna izquierda; la derecha es el espejo en y. mm, g, g·mm2, grados. Marco de cada eslabón: su eje, "
             "con x adelante, y hacia afuera, z arriba. Las masas de impresión son estimadas (LLENADO en parametros.py).",
        cadena=[dict(eslabon=n, origen_en_anterior_mm=o, eje=E.EJE.get(n), rango_grados=RANGO.get(n)) for n, o, *_ in E.ESLABONES],
        muslo=MUSLO, tibia=TIBIA, alto_tobillo=ALTO_TOBILLO,
        cara_disco_yaw_sobre_cadera=Z_DISCO_YAW, tope_servo_yaw_sobre_cadera=Z_DISCO_YAW + S_DISCO + S_CARA,
        servo_roll_detras_del_eje=-X_ROLL, rigidez_dedo_Nm_rad=round(rigidez_bisagra(), 2), eslabones=ms)
    json.dump(med, open(f"{dest}/medidas_pierna.json", "w"), indent=1, ensure_ascii=False)
    open(f"{dest}/pierna_izquierda.xml", "w").write(mjcf(ms))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "export"))
