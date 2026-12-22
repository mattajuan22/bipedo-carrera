"""Supervisor de levantarse (R1): clasifica la postura con la IMU y encadena rutinas, con reintentos.
Prueba de extremo a extremo: empujón desde de pie -> caída con reflejo -> levantarse."""
import os, sys, json
os.environ.setdefault("MUJOCO_GL", "egl")
from multiprocessing import Pool
import numpy as np
import mujoco
import levantarse as L, levantarse2 as L2, rutinas, poses, terreno


def acomodar(r, segundos=0.6):
    """Relajar para que el cuerpo se asiente antes de clasificar."""
    r.poner_objetivo({"hombro_pitch": 0, "hombro_roll": 10, "codo": 0, "cadera_pitch": 0, "rodilla": 0,
                      "tobillo_pitch": 0, "cadera_roll": 0, "cadera_yaw": 0, "tobillo_roll": 0})
    r.limite[:] = 0.4
    r.paso(int(segundos / r.m.opt.timestep))
    r.limite[:] = 1.0


def _boca_abajo(r, semilla):
    """Rutina final. Con las piezas reales: despliegue lento con equilibrio (afinar_real.py); si no, la afinada."""
    if L2.REAL:
        import afinar_real
        p = {n: v[0] for n, v in afinar_real.PARAMS.items()}
        return afinar_real.correr(p, r, semilla)
    return L2.ejecutar(r, rutinas.R1_BOCA_ABAJO_AFINADA)


def levantarse(r, max_intentos=3, semilla=0):
    t0 = r.d.time
    registro = []
    for intento in range(max_intentos):
        acomodar(r)
        p = r.postura()
        if L2.REAL and p in ("erguido", "intermedia"):
            # quedó recostado sobre algo: encoger las piernas y soltarlas otra vez para que termine de caer
            L2.ejecutar(r, [(poses.RECOGIDO["R1"], 0.5)], final=False, sostener=0.3)
            acomodar(r)
            p = r.postura()
        if p == "de lado":
            _, izq, _ = r.ejes_torso()
            L2.ejecutar(r, rutinas.r1_de_lado("izq" if izq[2] < 0 else "der"), final=False, sostener=0.5)
            acomodar(r)
            p = r.postura()
        if p == "boca arriba":
            # con las piezas reales, cada reintento rueda hacia el otro lado
            otro = L2.REAL and intento % 2 == 1
            L2.ejecutar(r, rutinas.espejo(rutinas.R1_RODAR_BOCA_ARRIBA) if otro else rutinas.R1_RODAR_BOCA_ARRIBA,
                        final=False, sostener=0.5)
            acomodar(r)
            p = r.postura()
        registro.append(p)
        if p == "boca abajo":
            m = _boca_abajo(r, semilla)
            r.pico_levantarse = max(getattr(r, "pico_levantarse", 0.0), m["pico_rodilla"])
            if m["exito"]:
                return {"exito": True, "intentos": intento + 1, "tiempo": round(r.d.time - t0, 1), "registro": registro}
    return {"exito": False, "intentos": max_intentos, "tiempo": round(r.d.time - t0, 1), "registro": registro}


def caida_y_levantarse(args):
    suelo, sd = args
    rng = np.random.default_rng(sd)
    r = L2.nuevo("R1", suelo)
    r.fijar_pose(poses.DE_PIE["R1"])
    if suelo.startswith("adoquin"):
        r.d.qpos[0:2] = rng.uniform(-0.4, 0.4, 2)
        mujoco.mj_forward(r.m, r.d)
        for _ in range(50):
            r.d.qpos[2] += 0.002
            mujoco.mj_forward(r.m, r.d)
            if r.d.ncon == 0:
                break
    r.paso(250)
    ang = rng.uniform(0, 2 * np.pi)
    r.d.xfrc_applied[r.id_torso, :2] = rng.uniform(20, 40) * np.array([np.cos(ang), np.sin(ang)])
    cayo = False
    for k in range(1500):
        if k == 50:
            r.d.xfrc_applied[r.id_torso, :] = 0
        if not cayo and r.inclinacion() > 30:
            cayo = True
            r.poner_objetivo(poses.RECOGIDO["R1"])
            r.limite[:] = 0.3
        r.paso()
    if not cayo:
        return {"cayo": False}
    r.limite[:] = 1.0
    caida = r.postura()
    m = levantarse(r, semilla=sd)
    return {"cayo": True, "caida": caida, "pico_rodilla": getattr(r, "pico_levantarse", None),
            "protecciones": int(r.n_protecciones.sum()), **m}


if __name__ == "__main__":
    terreno.guardar(terreno.generar(semilla=2, lado=1.0), L.HF)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out = {}
    with Pool(4) as pool:
        for suelo in ("plano", "adoquin"):
            res = [x for x in pool.map(caida_y_levantarse, [(suelo, 7000 + i) for i in range(n)]) if x["cayo"]]
            ok = [x for x in res if x["exito"]]
            por = {}
            for x in res:
                por.setdefault(x["caida"], [0, 0]); por[x["caida"]][1] += 1; por[x["caida"]][0] += x["exito"]
            out[suelo] = {"exito": f"{len(ok)}/{len(res)}",
                          "al_primer_intento": sum(x["intentos"] == 1 for x in ok),
                          "tiempo_mediano_s": float(np.median([x["tiempo"] for x in ok])) if ok else None,
                          "por_postura": {k: f"{a}/{b}" for k, (a, b) in por.items()}}
            print(suelo, json.dumps(out[suelo], ensure_ascii=False), flush=True)
    json.dump(out, open("resultados/supervisor_R1.json", "w"), indent=1, ensure_ascii=False)
