"""Camino para pararse sin impulso: de la V invertida a de pie con el centro de masa siempre sobre la suela.

Para cada inclinación del torso (de adelante a vertical) busca la flexión de cadera que deja el centro de masa `c`
metros por delante del tobillo, con los pies planos y dentro de los recorridos del CAD.
"""
import functools
import numpy as np
import mujoco
import modelos
import real

CMIN = 0.0075     # centro de la zona plana de la suela, medido desde el tobillo (m)


@functools.lru_cache(None)
def _modelo():
    m = mujoco.MjModel.from_xml_string(modelos.generar(modelos.Params(pie="P2", **real.params_modelo(real.REAL))))
    return m, mujoco.MjData(m), {m.joint(i).name: m.jnt_qposadr[i] for i in range(1, m.njnt)}


def com_x(phi, cad, rod, hombro):
    """Centro de masa menos tobillo (m, hacia adelante) con el pie plano. Ángulos en grados."""
    m, d, adr = _modelo()
    d.qpos[:] = 0
    d.qpos[3], d.qpos[5] = np.cos(np.radians(phi) / 2), np.sin(np.radians(phi) / 2)
    for l in ("izq", "der"):
        for a, v in (("cadera_pitch", cad), ("rodilla", rod), ("tobillo_pitch", cad - rod - phi),
                     ("hombro_pitch", hombro), ("hombro_roll", 10)):
            d.qpos[adr[f"{a}_{l}"]] = np.radians(v)
    mujoco.mj_kinematics(m, d)
    mujoco.mj_comPos(m, d)
    return d.subtree_com[1][0] - d.body("pie_izq").xpos[0]


def cadera(phi, rod, hombro, c=CMIN):
    """Flexión de cadera que equilibra, o None si se sale del recorrido."""
    a, b = -14.0, 139.0
    fa, fb = com_x(phi, a, rod, hombro) - c, com_x(phi, b, rod, hombro) - c
    if fa * fb > 0:
        return None
    for _ in range(40):
        x = (a + b) / 2
        fx = com_x(phi, x, rod, hombro) - c
        a, b, fa = (x, b, fx) if fa * fx > 0 else (a, x, fa)
    ok = -81 <= x - rod - phi <= 24
    return x if ok else None


def camino(phi0, rod0, rod1=40.0, hombro0=60.0, phi1=0.0, c=CMIN, n=8):
    """Lista de poses de phi0 a phi1; la clave _pitch es la inclinación esperada del torso, para el equilibrio."""
    out = []
    for s in np.linspace(0, 1, n):
        phi, rod, h = phi0 + s * (phi1 - phi0), rod0 + s * (rod1 - rod0), hombro0 * (1 - s)
        cad = cadera(phi, rod, h, c)
        if cad is None:
            return None
        out.append({"cadera_pitch": cad, "rodilla": rod, "tobillo_pitch": cad - rod - phi, "hombro_pitch": h,
                    "hombro_roll": 10, "_pitch": phi})
    return out


if __name__ == "__main__":
    for rod in (15, 30, 45, 60, 75, 90):
        print(rod, [(phi, round(x) if (x := cadera(phi, rod, phi)) is not None else None, round(x - rod - phi) if x else None)
                    for phi in range(0, 111, 10)])
