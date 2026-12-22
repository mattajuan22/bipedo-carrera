#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-22 03:01 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_rxm7dr2hy95xx21x1n7tg002fp · succeeded · bash — left out: not python, it cannot run in this interpreter ──

# ── cell 2 · run_4eap2p37yrgkth6h2rsxwygp7p · succeeded · bash — left out: not python, it cannot run in this interpreter ──

# ── cell 3 · run_kkapg6a353mb4htbsdd1spdmj7 · succeeded · bash — left out: not python, it cannot run in this interpreter ──

# ── cell 4 · run_zvgece4gp56j9cycavd7a6qcg3 · succeeded · bash — left out: not python, it cannot run in this interpreter ──

# ── cell 5 · run_yq2rs207ww1pp5zgh3s6pc3rxe · succeeded · bash — left out: not python, it cannot run in this interpreter ──

# ── cell 6 · run_xc2kcj2mnqq1fqnrpxj7ccj436 · succeeded ─────────────────────────────────────────────
import os, json, numpy as np, pandas as pd
from scipy.stats import wilcoxon
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt

R = "/home/user/bipedo-carrera/sim/resultados/marcha"
var = [("ref", "eval_K4_P2_v25_en_adoquin_suave.json", "Ayer, sin reoptimizar"),
       ("base", "eval_K4_P2_base_suave.json", "Base reoptimizada"),
       ("control", "eval_K4_P2_control_suave.json", "1. Control"),
       ("estirada", "eval_K4_P2_estirada_suave.json", "2. Pierna estirada"),
       ("rodilla", "eval_K4_P2_rodilla_suave.json", "3. Biela + resorte"),
       ("todo", "eval_K4_P2_todo_suave.json", "1 + 2 + 3"),
       ("control_rodilla", "eval_K4_P2_control_rodilla_suave.json", "1 + 3"),
       ("cr_desde", "eval_K4_P2_control_rodilla_suave_desde_control.json", "1 + 3, desde el mejor 1")]
filas, corr = [], {}
for k, f, nombre in var:
    d = json.load(open(f"{R}/{f}")); a = d["adoquin"]; p = d["params"]
    corr[k] = d["por_corrida_adoquin"]
    v = np.array([r["v_media"] for r in corr[k]])
    filas.append(dict(clave=k, variante=nombre, caidas=a["caidas"], v_ado_media=a["v_media"], v_ado_mediana=float(np.median(v)),
                      v_ado_min=a["v_min"], v_plano=d["plano"]["v_media"], rodilla_sobre_nominal=a["frac_rodilla_sobre_nominal"],
                      pico_rodilla=a["pico_rodilla"], empujon_frontal=d["empujon_max_N"]["frontal"],
                      empujon_lateral=d["empujon_max_N"]["lateral"], v_pedida=p["v"], T=p["T"],
                      paso_cm=100 * a["v_media"] * p["T"], z0=p["z0"]))
tab = pd.DataFrame(filas)
vb = np.array([r["v_media"] for r in corr["base"]])
for k in tab.clave:
    vk = np.array([r["v_media"] for r in corr[k]])
    tab.loc[tab.clave == k, "dif_mediana_vs_base"] = float(np.median(vk - vb))
    tab.loc[tab.clave == k, "p_wilcoxon_vs_base"] = np.nan if k == "base" else float(wilcoxon(vk, vb).pvalue)
os.makedirs("informe10", exist_ok=True)
tab.drop(columns=["clave"]).round(4).to_csv("informe10/comparacion_variantes.csv", index=False)
print(tab.drop(columns=["clave"]).round(3).to_string(index=False))

# --- figura ---
# Shows: Variantes de marcha K4 + P2 en adoquín suave: a) puntos de velocidad por corrida (30 terrenos) con mediana, caídas en círculo abierto; b) fracción de tiempo de la rodilla sobre su par nominal. 1. Control tiene la mayor mediana (0,29 m/s) sin caídas; la rodilla va de 0,26 a 0,46.
# Methods:
# 1. Cada variante de K4 + pie P2 se reoptimizó con CMA-ES (20 generaciones, población 16) desde el mismo punto, en adoquín suave simulado en MuJoCo.
# 2. Se evaluó en los mismos 30 adoquines suaves nuevos (semillas 100–129), 7 s cada corrida; velocidad media desde t = 3 s.
# 3. Panel a: un punto por corrida; las corridas con caída, en círculo abierto con su velocidad hasta caer; raya vertical = mediana.
# 4. Panel b: fracción del tiempo con el servo de rodilla sobre su par nominal, promedio de las 30 corridas.
# 5. "1 + 3, desde el mejor 1" partió del óptimo de la variante 1 en vez del punto común.
apply_figure_style(sizes=(9, 8, 7))
orden = list(tab.clave)[::-1]
y = {k: i for i, k in enumerate(orden)}
nombres = {k: n for k, _, n in var}
focal = "control"
gris = "#8A8A8A"; azul = "#1F5FA8"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True, gridspec_kw=dict(width_ratios=[2.3, 1], wspace=0.08))
rng = np.random.default_rng(0)
for k in orden:
    c = azul if k == focal else gris
    v = np.array([r["v_media"] for r in corr[k]]); cay = np.array([r["cayo"] for r in corr[k]])
    jit = rng.uniform(-0.18, 0.18, len(v))
    a1.scatter(v[~cay], y[k] + jit[~cay], s=10, color=c, alpha=0.6, lw=0, zorder=2)
    if cay.any():
        a1.scatter(v[cay], y[k] + jit[cay], s=16, facecolors="white", edgecolors="#B03A2E", lw=0.9, zorder=3)
    med = np.median(v)
    a1.plot([med, med], [y[k] - 0.32, y[k] + 0.32], color="black" if k != focal else azul, lw=2, zorder=4)
    n_c = int(cay.sum())
    a1.text(0.415, y[k], f"{n_c}/30", va="center", ha="right", fontsize=7, color="#6B6B6B")
a1.text(0.415, len(orden) - 0.35, "caídas", va="bottom", ha="right", fontsize=7, color="#6B6B6B")
a1.scatter([], [], s=16, facecolors="white", edgecolors="#B03A2E", lw=0.9, label="corrida con caída")
a1.legend(loc="lower left", bbox_to_anchor=(0.0, -0.02), fontsize=8)
a1.set_yticks(range(len(orden))); a1.set_yticklabels([nombres[k] for k in orden])
a1.get_yticklabels()[y[focal]].set_color(azul)
a1.set_xlim(-0.01, 0.42); a1.set_ylim(-0.6, len(orden) - 0.1)
a1.set_xlabel("Velocidad en adoquín suave (m/s)")
a1.set_title("Solo el control sube la velocidad sin caídas")
goodness_arrow(a1, text="más = mejor", axis="x", loc="upper left")
panel_letter(a1, "a", dx=-0.55)
for k in orden:
    val = float(tab.loc[tab.clave == k, "rodilla_sobre_nominal"].iloc[0])
    c = azul if k == focal else gris
    a2.plot([0, val], [y[k], y[k]], color="#C8C8C8", lw=1, zorder=1)
    a2.scatter([val], [y[k]], s=22, color=c, zorder=2)
    a2.text(val + 0.015, y[k], f"{100*val:.0f} %", va="center", fontsize=7)
a2.set_xlim(0, 0.6)
a2.set_xlabel("Tiempo con la rodilla\nsobre su par cómodo")
a2.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{100*x:.0f} %"))
a2.set_title("Carga de rodilla")
goodness_arrow(a2, text="menos = mejor", axis="x", loc="upper right")
panel_letter(a2, "b", dx=-0.1)
fig.savefig("informe10/10-figura-variantes.png")
check_figure(fig, "informe10/10-figura-variantes.png", final_width_in=7.2, min_pt=7)
plt.close(fig)

# ── cell 7 · run_y57rxc5ejqek1h5kpky9x2jpbn · succeeded ─────────────────────────────────────────────
import os
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt
vmin_all = min(r["v_media"] for k in corr for r in corr[k]); print("v mínima de todas las corridas", round(vmin_all, 3))
# Shows: Variantes de marcha K4 + P2 en adoquín suave: a) puntos de velocidad por corrida (30 terrenos) con mediana, caídas en círculo abierto; b) fracción de tiempo de la rodilla sobre su par nominal. 1. Control tiene la mayor mediana (0,29 m/s) sin caídas; la rodilla va de 26 % a 46 %.
# Changed: ancho reducido para que el archivo mida el ancho de página, límite izquierdo que muestra todas las corridas, leyenda movida fuera de los puntos.
# Methods:
# 1. Cada variante de K4 + pie P2 se reoptimizó con CMA-ES (20 generaciones, población 16) desde el mismo punto, en adoquín suave simulado en MuJoCo.
# 2. Se evaluó en los mismos 30 adoquines suaves nuevos (semillas 100–129), 7 s cada corrida; velocidad media desde t = 3 s.
# 3. Panel a: un punto por corrida; las corridas con caída, en círculo abierto con su velocidad hasta caer; raya vertical = mediana.
# 4. Panel b: fracción del tiempo con el servo de rodilla sobre su par nominal, promedio de las 30 corridas.
# 5. "1 + 3, desde el mejor 1" partió del óptimo de la variante 1 en vez del punto común.
apply_figure_style(sizes=(9, 8, 7))
orden = list(tab.clave)[::-1]
y = {k: i for i, k in enumerate(orden)}
focal = "control"; gris = "#8A8A8A"; azul = "#1F5FA8"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.5), sharey=True, gridspec_kw=dict(width_ratios=[2.3, 1], wspace=0.08))
rng = np.random.default_rng(0)
xmin = min(-0.01, vmin_all - 0.012)
for k in orden:
    c = azul if k == focal else gris
    v = np.array([r["v_media"] for r in corr[k]]); cay = np.array([r["cayo"] for r in corr[k]])
    jit = rng.uniform(-0.18, 0.18, len(v))
    a1.scatter(v[~cay], y[k] + jit[~cay], s=10, color=c, alpha=0.6, lw=0, zorder=2)
    if cay.any():
        a1.scatter(v[cay], y[k] + jit[cay], s=16, facecolors="white", edgecolors="#B03A2E", lw=0.9, zorder=3)
    med = np.median(v)
    a1.plot([med, med], [y[k] - 0.32, y[k] + 0.32], color=azul if k == focal else "black", lw=2, zorder=4)
    a1.text(0.425, y[k], f"{int(cay.sum())}/30", va="center", ha="right", fontsize=7, color="#6B6B6B")
a1.text(0.425, len(orden) - 0.45, "caídas", va="bottom", ha="right", fontsize=7, color="#6B6B6B")
a1.scatter([], [], s=16, facecolors="white", edgecolors="#B03A2E", lw=0.9, label="corrida con caída")
a1.legend(loc="upper right", bbox_to_anchor=(0.86, 1.0), fontsize=8, handletextpad=0.2, borderaxespad=0.1)
a1.set_yticks(range(len(orden))); a1.set_yticklabels([nombres[k] for k in orden])
a1.get_yticklabels()[y[focal]].set_color(azul)
a1.set_xlim(xmin, 0.43); a1.set_ylim(-0.6, len(orden) + 0.2)
a1.set_xlabel("Velocidad en adoquín suave (m/s)")
a1.set_title("Solo el control sube la velocidad sin caídas")
goodness_arrow(a1, text="más = mejor", axis="x", loc="upper left")
panel_letter(a1, "a", dx=-0.5)
for k in orden:
    val = float(tab.loc[tab.clave == k, "rodilla_sobre_nominal"].iloc[0])
    a2.plot([0, val], [y[k], y[k]], color="#C8C8C8", lw=1, zorder=1)
    a2.scatter([val], [y[k]], s=22, color=azul if k == focal else gris, zorder=2)
    a2.text(val + 0.015, y[k], f"{100*val:.0f} %", va="center", fontsize=7)
a2.set_xlim(0, 0.62)
a2.set_xlabel("Tiempo con la rodilla\nsobre su par cómodo")
a2.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{100*x:.0f} %"))
a2.set_title("Carga de rodilla")
goodness_arrow(a2, text="menos = mejor", axis="x", loc="upper right")
panel_letter(a2, "b", dx=-0.1)
fig.savefig("informe10/10-figura-variantes.png")
check_figure(fig, "informe10/10-figura-variantes.png", final_width_in=7.2, min_pt=7)
plt.close(fig)

