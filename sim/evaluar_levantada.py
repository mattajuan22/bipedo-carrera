"""Empujón -> caída -> levantarse con las piezas reales, en caídas que no se usaron al ajustar (informe 13).

Uso: python evaluar_levantada.py salida.json [n]
"""
import json
import sys
from multiprocessing import Pool
import numpy as np
import mujoco
import levantarse2 as L2
import real
import servo
import supervisor

CASOS = [("plano", "plano", {}), ("adoquín suave", "adoquin_suave", {}), ("adoquín brusco", "adoquin", {}),
         ("agarre 0,5", "adoquin_suave", dict(agarre=0.5)), ("agarre 0,9", "adoquin_suave", dict(agarre=0.9)),
         ("batería baja", "adoquin_suave", dict(bateria_baja=True))]


class ConChoques(servo.Robot):
    """Anota la mayor fuerza entre las dos piernas, por si se golpean al rodar."""
    choque, _k = 0.0, 0

    def paso(self, n=1):
        for _ in range(n):
            super().paso()
            self._k += 1
            if self._k % 5 == 0:
                f = np.zeros(6)
                for i in range(self.d.ncon):
                    c = self.d.contact[i]
                    if {self.m.geom_contype[c.geom1], self.m.geom_contype[c.geom2]} == {4, 8}:
                        mujoco.mj_contactForce(self.m, self.d, i, f)
                        self.choque = max(self.choque, abs(f[0]))


def _uno(a):
    suelo, cond, sd = a
    L2.REAL = real.condiciones(**cond)
    robots = []

    class R(ConChoques):
        def __init__(self, *x, **k):
            super().__init__(*x, **k)
            robots.append(self)
    original, servo.Robot = servo.Robot, R
    try:
        r = supervisor.caida_y_levantarse((suelo, sd))
    finally:
        servo.Robot = original
    return {**r, "choque_piernas_N": float(robots[-1].choque)}


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    L2.preparar_suelos()
    with Pool(4) as pool:
        res = pool.map(_uno, [(su, c, 9000 + i) for _, su, c in CASOS for i in range(n)], chunksize=1)
    out = []
    for i, (nombre, *_r) in enumerate(CASOS):
        x = [r for r in res[i * n:(i + 1) * n] if r["cayo"]]
        por = {}
        for r in x:
            por.setdefault(r["caida"], [0, 0])
            por[r["caida"]][0] += r["exito"]
            por[r["caida"]][1] += 1
        ok = [r for r in x if r["exito"]]
        out.append(dict(caso=nombre, n=len(x), exitos=len(ok), al_primer_intento=sum(r["intentos"] == 1 for r in ok),
                        tiempo_mediano=float(np.median([r["tiempo"] for r in ok])), por_postura=por,
                        pico_rodilla=[float(f([r["pico_rodilla"] for r in x if r["pico_rodilla"]])) for f in (np.median, np.max)],
                        choque_piernas_N=[float(f([r["choque_piernas_N"] for r in x])) for f in (np.median, np.max)],
                        protecciones=sum(r["protecciones"] for r in x), corridas=x))
        print({k: v for k, v in out[-1].items() if k != "corridas"}, flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
