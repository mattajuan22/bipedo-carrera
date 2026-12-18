"""Puente estático (ronda 2, investigación de levantarse).

Búsqueda estática: ¿existe una postura con pies planos y manos tocando el suelo
en la que el centro de masa ya esté sobre los pies? (puente estático manos->pies)
Si existe, el robot puede soltar las manos sin impulso. Uso: python puente_estatico.py
Nota: sin colisiones internas; la cadera a 130-140° debe verificarse en CAD."""
import sys, itertools, numpy as np, mujoco

import modelos

def evaluar(cand, cad_max=120, brazo=0.08, antebrazo=0.09, paso=10):
    p = modelos.Params(candidato=cand, brazo=brazo, antebrazo=antebrazo)
    xml = modelos.generar(p)
    if cad_max != 120:
        xml = xml.replace('range="-40 120"', f'range="-40 {cad_max}"')
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    J = lambda n: m.jnt_qposadr[m.joint(n).id]
    lados = ("izq", "der")
    mano = [m.body(f"antebrazo_{l}").id for l in lados] if cand!="R3" else [m.body("palanca_del").id]
    hand_geom = [g for g in range(m.ngeom) if m.geom_bodyid[g] in mano and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_SPHERE]
    pie_g = [g for g in range(m.ngeom) if int(m.geom_type[g]) in (2, 3) and m.geom_rgba[g][2]>0.85 and m.body(m.geom_bodyid[g]).name.startswith(("tobillo","pie"))]
    torso_g = [g for g in range(m.ngeom) if m.geom_bodyid[g]==1 and m.geom_contype[g]>0]
    W = m.body_subtreemass[1]*9.81
    sgn = -1 if cand == "R2" else 1
    mejores = []
    cad_rng = range(-40 if cand!="R2" else -120, (cad_max if cand!="R2" else 60)+1, paso)
    for fi in range(0, 91, 5):           # inclinación del torso hacia adelante (0 = vertical)
      for cad in cad_rng:
        for rod in range(0, 151, paso):
          for hp in range(0, 181 if cand!="R3" else 201, paso):
            for codo in (range(0, 141, 20) if cand!="R3" else (0,)):
              d.qpos[:] = 0; d.qpos[3:7] = [np.cos(np.radians(fi)/2), 0, np.sin(np.radians(fi)/2), 0]
              for l in lados:
                d.qpos[J(f"cadera_pitch_{l}")] = np.radians(cad)
                d.qpos[J(f"rodilla_{l}")] = np.radians(rod)
                if cand != "R3":
                  d.qpos[J(f"hombro_pitch_{l}")] = np.radians(hp); d.qpos[J(f"codo_{l}")] = np.radians(codo)
                else:
                  d.qpos[J("palanca_del")] = np.radians(hp); d.qpos[J("palanca_tras")] = np.radians(hp)
                if cand == "R1": d.qpos[J(f"hombro_roll_{l}")] = np.radians(10)
              # tobillo para pie plano: pitch del pie en el mundo = 0
              mujoco.mj_kinematics(m, d)
              # pie: eje x del cuerpo del tobillo
              b = m.body("tobillo_izq").id
              xa = d.xmat[b].reshape(3,3)[:,0]
              ang = np.degrees(np.arctan2(xa[2], xa[0]))  # punta arriba positivo
              tob = ang if cand != "R2" else -ang
              tob = -ang  # eje (0,1,0): positivo baja la punta? se corrige abajo
              for l in lados: d.qpos[J(f"tobillo_pitch_{l}")] = np.radians(tob)
              mujoco.mj_kinematics(m, d)
              xa = d.xmat[b].reshape(3,3)[:,0]
              if abs(xa[2]) > 0.02:
                for l in lados: d.qpos[J(f"tobillo_pitch_{l}")] = np.radians(-tob)
                mujoco.mj_kinematics(m, d); xa = d.xmat[b].reshape(3,3)[:,0]
                tob = -tob
              if abs(tob) > 90 or abs(xa[2]) > 0.02: continue
              mujoco.mj_comPos(m, d)
              zp = min(d.geom_xpos[g][2]-m.geom_size[g][0] for g in pie_g)
              d.qpos[2] -= zp; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
              zh = min(d.geom_xpos[g][2]-m.geom_size[g][0] for g in hand_geom)
              if abs(zh) > 0.006: continue
              if min(d.geom_xpos[g][2] for g in torso_g) < 0.04: continue
              # el torso no debe tocar el suelo
              xs = [d.geom_xpos[g][0] for g in pie_g]
              heel, toe = min(xs), max(xs)
              com = d.subtree_com[1][0]
              hx = np.mean([d.geom_xpos[g][0] for g in hand_geom])
              # margen: distancia del CoM al borde delantero del pie (positivo = dentro)
              margen = min(com-heel, toe-com)
              # par de rodilla estático si todo el peso pasa a los pies (2 piernas)
              kx = d.xpos[m.body("tibia_izq").id][0]
              tau_k = W/2*abs(com-kx)
              mejores.append((margen, fi, cad, rod, tob, hp, codo, com-toe, hx-toe, tau_k))
    mejores.sort(reverse=True)
    return mejores

if __name__ == "__main__":
    casos = ([("R1", h, b/2, b/2) for h in (120, 130, 140) for b in (0.17, 0.20, 0.22)]
             + [("R2", 120, 0.085, 0.085), ("R2", 120, 0.11, 0.11), ("R3", 120, 0.08, 0.09), ("R3", 140, 0.08, 0.09)])
    for c in casos:
        r = evaluar(*c)
        print(c, "posturas con manos en el suelo:", len(r))
        dentro = [x for x in r if x[0] > 0.005]
        print("  con CoM dentro del pie (margen>5mm):", len(dentro))
        for x in r[:3]:
            print("  margen %.3f fi %d cad %d rod %d tob %.0f hombro %d codo %d | CoM-punta %.3f mano-punta %.3f | rodilla %.2f Nm" % x)
