"""Desde la postura puente (manos y pies en el suelo, CoM sobre los pies) hasta de pie:
interpolación lineal de articulaciones con pies planos. Revisa margen del CoM y par estático."""
import sys, numpy as np, mujoco
import modelos
def run(cad_max, br, a, ini, fin):
    xml = modelos.generar(modelos.Params(candidato="R1", brazo=br, antebrazo=a))
    xml = xml.replace('range="-40 120"', f'range="-40 {cad_max}"')
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    J = lambda n: m.jnt_qposadr[m.joint(n).id]
    pie_g = [g for g in range(m.ngeom) if int(m.geom_type[g])==2 and m.body(m.geom_bodyid[g]).name.startswith("pie")]
    W = m.body_subtreemass[1]*9.81
    peor = (1, 0, 0)
    for t in np.linspace(0, 1, 41):
        cad, rod, hp, codo = [(1-t)*i + t*f for i, f in zip(ini[1:], fin[1:])]
        # pitch del torso: se elige para dejar el pie plano con tobillo = -(cad - rod) aprox; buscamos fi que centre el CoM
        mejor = None
        for fi in np.arange(-10, 95, 1.0):
            d.qpos[:] = 0; d.qpos[3:7] = [np.cos(np.radians(fi)/2), 0, np.sin(np.radians(fi)/2), 0]
            for l in ("izq","der"):
                d.qpos[J(f"cadera_pitch_{l}")] = np.radians(cad); d.qpos[J(f"rodilla_{l}")] = np.radians(rod)
                d.qpos[J(f"hombro_pitch_{l}")] = np.radians(hp); d.qpos[J(f"codo_{l}")] = np.radians(codo)
                d.qpos[J(f"hombro_roll_{l}")] = np.radians(10)
                d.qpos[J(f"tobillo_pitch_{l}")] = np.radians(cad - rod - fi)  # tobillo que deja el pie plano
            mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
            xa = d.xmat[m.body("pie_izq").id].reshape(3,3)[:,0]
            tob = cad - rod - fi
            if abs(xa[2]) > 0.02 or abs(tob) > 90: continue
            xs = [d.geom_xpos[g][0] for g in pie_g]; heel, toe = min(xs), max(xs)
            com = d.subtree_com[1][0]
            marg = min(com-heel, toe-com)
            kx = d.xpos[m.body("tibia_izq").id][0]; hx = d.xpos[m.body("muslo_izq").id][0]
            # par estático aproximado (peso total en los pies, repartido en 2 piernas)
            up = m.body_subtreemass[1] - sum(m.body_subtreemass[m.body(f"muslo_{l}").id] for l in ("izq","der"))
            com_up = (d.subtree_com[1]*m.body_subtreemass[1] - sum(d.subtree_com[m.body(f"muslo_{l}").id]*m.body_subtreemass[m.body(f"muslo_{l}").id] for l in ("izq","der")))/up
            tk = W/2*abs(com-kx); th = up*9.81/2*abs(com_up[0]-hx)
            if mejor is None or marg > mejor[0]: mejor = (marg, fi, tob, tk, th)
        if mejor is None: print("t=%.2f sin solución" % t); continue
        peor = min(peor, (mejor[0], t, mejor))
        print("t=%.2f cad %5.1f rod %5.1f tronco %4.0f° tob %4.0f margen %5.3f  rodilla %.2f  cadera %.2f N·m" % (t, cad, rod, mejor[1], mejor[2], mejor[0], mejor[3], mejor[4]))
    print("peor margen", peor[0], "en t", peor[1])
if __name__ == "__main__":
    # ini/fin: (fi, cad, rod, hombro, codo); final = de pie
    run(140, 0.085, 0.085, (90,140,30,90,0), (0,20,40,0,0))
