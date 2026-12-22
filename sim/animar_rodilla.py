"""Animación del mecanismo de rodilla propuesto (transmisión 20:28 = ×1,4 y resorte de un solo lado),
movida con el ángulo y los pares de rodilla registrados en la simulación (grabar_con_rodilla.py).

Uso: python animar_rodilla.py registro.json salida.mp4 [t_ini] [duracion] [camara_lenta] [k_res] [q_res_grados] [titulo]
Vista lateral derecha, el robot camina hacia la derecha; el muslo se dibuja fijo y vertical para ver la rodilla.
"""
import json
import subprocess
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch

R_PIN, R_CORONA = 0.010, 0.014          # módulo 1: piñón de 20 dientes y corona de 28 (radios primitivos, m)
N = R_CORONA / R_PIN                    # 1,4
MUSLO, TIBIA = 0.10, 0.10
R_PALANCA = 0.022                       # brazo del resorte en la tibia (dibujo; ver informe para medidas)
ANCLA = np.array([0.026, 0.085])        # anclaje del resorte en el muslo (m)

AZUL, NARANJA, GRIS, NEGRO = "#1F5FA8", "#C8641E", "#8A8A8A", "#222222"


def engranaje(ax, c, r, ang, dientes, color, z=3):
    """Dibuja un engranaje esquemático: círculo, dientes cortos y una marca para ver el giro."""
    arts = [Circle(c, r, fc="white", ec=color, lw=2.5, zorder=z)]
    for k in range(dientes):
        a = ang + 2 * np.pi * k / dientes
        p0 = np.array(c) + r * np.array([np.cos(a), np.sin(a)])
        p1 = np.array(c) + (r + 0.0018) * np.array([np.cos(a), np.sin(a)])
        arts.append(ax.plot(*zip(p0, p1), color=color, lw=2, zorder=z)[0])
    marca = np.array(c) + 0.8 * r * np.array([np.cos(ang), np.sin(ang)])
    arts.append(ax.plot(*zip(c, marca), color=color, lw=3, zorder=z + 1)[0])
    for a in arts[:1]:
        ax.add_patch(a)
    return arts


def resorte(p0, p1, vueltas=7, ancho=0.0035):
    d = np.asarray(p1) - np.asarray(p0)
    L = np.linalg.norm(d)
    u, n = d / L, np.array([-d[1], d[0]]) / L
    s = np.linspace(0, 1, 2 * vueltas + 3)
    off = np.zeros_like(s)
    off[2:-2] = ancho * np.where(np.arange(len(s) - 4) % 2 == 0, 1, -1)
    pts = np.asarray(p0)[None] + s[:, None] * d[None] + off[:, None] * n[None]
    return pts[:, 0], pts[:, 1]


def main():
    reg = json.load(open(sys.argv[1]))
    salida = sys.argv[2]
    t_ini = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
    dur = float(sys.argv[4]) if len(sys.argv) > 4 else 1.4
    lenta = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
    k_res = float(sys.argv[6]) if len(sys.argv) > 6 else 0.29
    q_res = float(sys.argv[7]) if len(sys.argv) > 7 else 13.3
    titulo = sys.argv[8] if len(sys.argv) > 8 else "Rodilla derecha en la simulación"
    t = np.array(reg["t"]); q = np.array(reg["q"])
    ext_servo = -np.array(reg["tau_servo"])          # + = par que extiende la rodilla (sostiene el peso)
    ext_res = -np.array(reg["tau_resorte"])
    sel = (t >= t_ini) & (t <= t_ini + dur)
    fps = 25
    tf = np.arange(t_ini, t_ini + dur, lenta / fps)

    plt.rcParams.update({"font.size": 15, "axes.titlesize": 16, "axes.labelsize": 15, "xtick.labelsize": 13,
                         "ytick.labelsize": 13, "legend.fontsize": 13, "axes.spines.top": False,
                         "axes.spines.right": False, "legend.frameon": False})
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0.02, 0.06, 0.44, 0.84])
    a1 = fig.add_axes([0.56, 0.56, 0.41, 0.33])
    a2 = fig.add_axes([0.56, 0.15, 0.41, 0.31], sharex=a1)

    a1.plot(t[sel], q[sel], color=NEGRO, lw=2)
    a1.axhline(q_res, color=NARANJA, lw=1, ls=":")
    a1.text(t_ini + dur, q_res + 2, f"el resorte empieza a {q_res:.0f}°", ha="right", va="bottom", fontsize=13, color=NARANJA)
    a1.set_ylabel("Flexión de rodilla (°)")
    a1.set_title(titulo, loc="left")
    plt.setp(a1.get_xticklabels(), visible=False)
    a2.plot(t[sel], ext_servo[sel], color=AZUL, lw=2, label="servo (con transmisión)")
    a2.plot(t[sel], ext_res[sel], color=NARANJA, lw=2, label="resorte")
    a2.axhline(0.98 * N, color=AZUL, lw=1, ls="--", label="par cómodo (1,37 N·m)")
    a2.axhline(0, color="#CCCCCC", lw=0.8, zorder=0)
    a2.set_ylabel("Par que extiende\nla rodilla (N·m)")
    a2.set_xlabel("Tiempo de simulación (s)")
    a2.legend(loc="lower left", bbox_to_anchor=(0.0, 0.98), ncol=2, columnspacing=1.0, handlelength=1.5)
    lin1 = a1.axvline(t_ini, color=GRIS, lw=1.5)
    lin2 = a2.axvline(t_ini, color=GRIS, lw=1.5)

    ax.set_aspect("equal")
    ax.set_xlim(-0.115, 0.065); ax.set_ylim(-0.115, 0.11)
    ax.axis("off")
    ax.set_title(f"Transmisión 20 : 28 dientes (par ×{N:.1f}) + resorte".replace(".", ","), loc="left")
    fig.text(0.02, 0.012, f"Vista lateral, camina hacia la derecha. Cámara lenta ×{1/lenta:.0f}. "
             "El muslo se dibuja quieto para ver la rodilla.", fontsize=13, color="#555555")

    ffm = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1280x720",
                            "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", salida],
                           stdin=subprocess.PIPE)
    dinam = []
    for tk in tf:
        for a in dinam:
            a.remove()
        dinam = []
        qk = np.radians(np.interp(tk, t, q))
        rot = np.array([[np.cos(-qk), -np.sin(-qk)], [np.sin(-qk), np.cos(-qk)]])   # flexión = giro horario
        # muslo y servo (fijos)
        dinam.append(ax.add_patch(FancyBboxPatch((-0.009, 0.0), 0.018, MUSLO, boxstyle="round,pad=0.002",
                                                 fc="#E6E6E6", ec=GRIS, lw=1.5, zorder=1)))
        c_pin = np.array([0.0, R_PIN + R_CORONA])
        dinam.append(ax.add_patch(Rectangle(c_pin + np.array([-0.012, -0.006]), 0.024, 0.045, fc="#BBD0EA", ec=AZUL,
                                            lw=1.5, zorder=2)))
        dinam.append(ax.text(-0.016, c_pin[1] + 0.025, "servo\nSTS3215", ha="right", va="center", fontsize=13, color=AZUL, zorder=3))
        dinam.append(ax.text(0.024, -0.03, "rueda de\n28 dientes\n(en la tibia)", ha="left", va="top", fontsize=12, color=NEGRO, zorder=3))
        dinam.append(ax.text(0.0, 0.104, "cadera", ha="center", va="bottom", fontsize=12, color=GRIS))
        # tibia (gira con la rodilla)
        pie = rot @ np.array([0.0, -TIBIA])
        dinam.append(ax.plot([0, pie[0]], [0, pie[1]], color=GRIS, lw=14, solid_capstyle="round", zorder=1)[0])
        # engranajes: la corona va fija a la tibia; el piñón gira 1,4 veces más y en sentido contrario
        dinam += engranaje(ax, (0.0, 0.0), R_CORONA, -np.pi / 2 - qk, 28, NEGRO)
        dinam += engranaje(ax, tuple(c_pin), R_PIN, -np.pi / 2 + N * qk, 20, AZUL)
        # resorte: del muslo a una palanca de la tibia; flojo hasta q_res
        P = rot @ np.array([R_PALANCA, 0.0])
        tenso = np.degrees(qk) > q_res
        x, y = resorte(ANCLA, P)
        dinam.append(ax.plot(x, y, color=NARANJA if tenso else GRIS, lw=2.2, zorder=4)[0])
        dinam.append(ax.add_patch(Circle(ANCLA, 0.0018, color=NEGRO, zorder=5)))
        dinam.append(ax.add_patch(Circle(P, 0.0018, color=NEGRO, zorder=5)))
        dinam.append(ax.text(0.034, 0.05, "resorte\n" + ("tenso" if tenso else "flojo"), fontsize=14,
                             color=NARANJA if tenso else GRIS))
        dinam.append(ax.text(-0.11, -0.112, f"rodilla {np.degrees(qk):4.0f}°   servo {N*np.degrees(qk):4.0f}°", fontsize=14,
                             family="monospace"))
        lin1.set_xdata([tk, tk]); lin2.set_xdata([tk, tk])
        fig.canvas.draw()
        ffm.stdin.write(np.asarray(fig.canvas.buffer_rgba()).tobytes())
    ffm.stdin.close()
    ffm.wait()
    print("cuadros", len(tf), "par de extensión máx. servo", round(float(ext_servo[sel].max()), 2),
          "resorte", round(float(ext_res[sel].max()), 2))


if __name__ == "__main__":
    main()
