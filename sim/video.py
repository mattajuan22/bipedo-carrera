"""Graba un video (mp4) de una caída por empujón y el robot levantándose solo.
Uso: MUJOCO_GL=egl python video.py <plano|adoquin> <semilla> <salida.mp4> [carpeta_mallas_cad]"""
import os, sys, subprocess, tempfile
os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np
import mujoco
from PIL import Image, ImageDraw
import levantarse as L, levantarse2 as L2, supervisor, poses, terreno, servo

FPS = 30


def grabar(suelo, semilla, salida, empuje=30.0, mallas=""):
    if mallas:                  # con las piezas reales (informe 13)
        import real
        L2.REAL = real.condiciones()
    L2.preparar_suelos()
    rng = np.random.default_rng(semilla)
    r = L2.nuevo("R1", suelo, mallas=mallas)
    ren = mujoco.Renderer(r.m, 540, 960)
    cam = mujoco.MjvCamera()
    cam.azimuth, cam.elevation, cam.distance = 135, -18, 0.95
    tmp = tempfile.mkdtemp()
    n = [0]
    cada = int(round(1 / (FPS * r.m.opt.timestep)))
    estado = ["De pie"]
    pasos = [0]
    original = servo.Robot.paso

    def paso(self, k=1):
        for _ in range(k):
            original(self)
            pasos[0] += 1
            if pasos[0] % cada == 0:
                cam.lookat[:] = self.d.subtree_com[1] * np.array([1, 1, 0]) + np.array([0, 0, 0.15])
                ren.update_scene(self.d, cam)
                im = Image.fromarray(ren.render())
                d = ImageDraw.Draw(im)
                d.text((16, 14), f"Robot R1 - {suelo.replace(chr(95), chr(32))} - t = {self.d.time:4.1f} s", fill=(255, 255, 255))
                d.text((16, 32), estado[0], fill=(255, 220, 120))
                im.save(f"{tmp}/{n[0]:05d}.png")
                n[0] += 1

    servo.Robot.paso = paso
    r.fijar_pose(poses.DE_PIE["R1"])
    if suelo.startswith("adoquin"):
        for _ in range(50):
            r.d.qpos[2] += 0.002
            mujoco.mj_forward(r.m, r.d)
            if r.d.ncon == 0:
                break
    r.paso(400)
    estado[0] = "Empujon"
    ang = rng.uniform(0, 2 * np.pi)
    r.d.xfrc_applied[r.id_torso, :2] = empuje * np.array([np.cos(ang), np.sin(ang)])
    cayo = False
    for k in range(1200):
        if k == 50:
            r.d.xfrc_applied[r.id_torso, :] = 0
        if not cayo and r.inclinacion() > 30:
            cayo = True
            estado[0] = "Caida detectada: reflejo (recoge brazos y piernas, baja el par)"
            r.poner_objetivo(poses.RECOGIDO["R1"])
            r.limite[:] = 0.3
        r.paso()
    r.limite[:] = 1.0
    caida = r.postura()
    estado[0] = f"Quedo {caida}. Levantandose..."
    res = supervisor.levantarse(r, semilla=semilla)
    estado[0] = "De pie" if res["exito"] else "No logro levantarse"
    r.paso(int(1.5 / r.m.opt.timestep))
    servo.Robot.paso = original
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", salida], check=True)
    return caida, res


if __name__ == "__main__":
    print(grabar(sys.argv[1], int(sys.argv[2]), sys.argv[3], mallas=sys.argv[4] if len(sys.argv) > 4 else ""))
