"""Estimaciones para el informe 07 (brazos, torso, cuarta marcha) y 08 (pies).

Usa el modelo cinemático de limite_marcha.py. Son cotas y órdenes de magnitud, no simulación dinámica.
"""
import numpy as np
import limite_marcha as lm

G = 9.81
W0, TS = lm.SERVOS["STS3215"]
MARCHAS = {"A": (0.40, 0.020), "B": (0.50, 0.015), "C": (0.65, 0.015)}
SEP_CADERAS = 0.09        # distancia entre caderas (2 x sep_cadera de modelos.py)
MASA_BRAZO = 0.155        # servos de roll de hombro y codo, eslabones y mano
Y_HOMBRO = 0.08           # distancia lateral del hombro al centro
R_BRAZO = 0.08            # distancia del hombro al CdM del brazo estirado
MASA = 1.88
I_TORSO = 1.2 * (0.13**2 + 0.07**2) / 12 + 2 * MASA_BRAZO * Y_HOMBRO**2


def v_max_pelvis(r, despeje, psi_grados):
    """Velocidad máxima si la cadera yaw gira la pelvis ±psi en cada paso."""
    psi = np.radians(psi_grados)
    extra = SEP_CADERAS * np.sin(psi)
    mejor = (0.0, None)
    for f in np.arange(1, 6.01, 0.25):
        for v in np.linspace(0.01, 2, 800):
            v_ef = max(v - extra * f, 0.001)
            d = lm.demanda(v_ef, f, r, despeje)
            if d is None:
                break
            w_yaw = psi * 2 * np.pi * f / 2 * 2
            ok = (d["w_cadera"] <= 0.8 * W0 * (1 - d["par_cadera"] / TS) and d["w_rodilla"] <= 0.8 * W0
                  and v_ef / lm.L <= 0.8 * W0 * (1 - 0.4 / TS) and w_yaw <= 0.8 * W0)
            if ok and v > mejor[0]:
                mejor = (v, f)
    return mejor


def momento_giro_piernas(v, r):
    v_vuelo = 1.875 * v * (1 - r) / r
    return lm.M_PIERNA * (SEP_CADERAS / 2) * (lm.R_CM / lm.L) * (v_vuelo + v)


if __name__ == "__main__":
    for psi in (0, 10, 15, 20):
        res = {k: v_max_pelvis(r, c, psi)[0] for k, (r, c) in MARCHAS.items()}
        print(f"pelvis ±{psi}°: " + ", ".join(f"{k} {v:.3f} m/s" for k, v in res.items()))
    r_eq = (2 / 3) * np.sqrt(0.12 * 0.07 / np.pi)
    print(f"par de fricción de giro de un pie (mu 0,8): {0.8 * MASA * G * r_eq:.2f} N·m")
    for k, (v, f) in zip(MARCHAS, [(0.25, 1.75), (0.38, 2.5), (0.70, 3.5)]):
        r = MARCHAS[k][0]
        H = momento_giro_piernas(v, r)
        T = 2 / f
        dH = H * 2 * np.pi / T
        t_vuelo = max(0, 2 * r - 1) * T / 2
        giro = np.degrees(dH * t_vuelo**2 / 2 / I_TORSO)
        w_hombro = H / (2 * MASA_BRAZO * Y_HOMBRO) / R_BRAZO
        print(f"{k}: momento de giro {dH:.3f} N·m, vuelo {t_vuelo*1000:.0f} ms, giro del torso en vuelo {giro:.1f}°, "
              f"hombro para cancelar todo {w_hombro:.2f} rad/s (útil {0.8*W0:.2f})")
    for ang in (45, 90):
        dx = 2 * MASA_BRAZO * R_BRAZO * np.sin(np.radians(ang)) / MASA
        print(f"brazos {ang}° adelante: el CdM avanza {100*dx:.2f} cm")
    for vt, ta in ((0.38, 0.5), (0.38, 1.0), (0.70, 0.5)):
        a = vt / ta
        print(f"0 a {vt} m/s en {ta} s: inclinación {np.degrees(np.arctan(a/G)):.1f}°, CdM {100*a*0.25/G:.1f} cm delante del CoP")
    for nombre, f_mg in (("caminar", 1.0), ("trotar", 2.24)):
        Fv = f_mg * MASA * G
        print(f"{nombre}: el tobillo mueve el CoP hasta {100*0.98/Fv:.1f} cm (nominal) / {100*2.94/Fv:.1f} cm (bloqueo)")
