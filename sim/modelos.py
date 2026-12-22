"""Generador paramétrico de modelos MJCF para los tres candidatos.

R1: clásico reforzado. Pierna de 6 ejes, rodilla humana, brazos de 3 ejes (18 servos).
R2: tipo ave. Pierna de 5 ejes sin tobillo lateral, rodilla invertida, suela curva, brazos de 2 ejes (14 servos).
R3: patas de apoyo. Pierna de 5 ejes sin tobillo lateral, rodilla humana, dos palancas
    (delantera y trasera) en vez de brazos (12 servos).

Convenciones: x adelante, y izquierda, z arriba. Ángulos positivos:
  cadera_pitch = flexión (muslo hacia adelante), rodilla = flexión, tobillo_pitch = punta hacia arriba,
  hombro_pitch = brazo hacia adelante, hombro_roll = brazo hacia afuera, codo = flexión.

Todas las masas y medidas son supuestos de diseño, no medidas. Se reemplazan con las del CAD real.
"""
from dataclasses import dataclass, field
import numpy as np

SERVO_MASA = 0.055      # kg, STS3215 (dato aproximado del fabricante)
SERVO_MEDIA = (0.012, 0.0225, 0.0175)  # medias dimensiones de la carcasa, m


@dataclass
class Params:
    candidato: str = "R1"
    torso: str = "lente"          # "caja" o "lente" (costados redondeados: torso de 2 estados)
    muslo: float = 0.10
    tibia: float = 0.10
    alto_tobillo: float = 0.030
    sep_cadera: float = 0.045     # media separación lateral de las caderas
    pie_largo: float = 0.12
    pie_ancho: float = 0.07
    pie: str = "P0"               # P0 plano actual, P1 balancín, P2 balancín + dedo, P3 P2 + suela blanda
    plano_atras: float = -0.015   # zona plana del pie de balancín (marco del tobillo)
    plano_adelante: float = 0.030
    radio_talon: float = 0.06
    radio_punta: float = 0.12
    largo_dedo: float = 0.03
    rigidez_dedo: float = 0.8     # N·m/rad
    torso_alto: float = 0.13
    torso_ancho: float = 0.13
    torso_prof: float = 0.07
    brazo: float = 0.08
    antebrazo: float = 0.09
    palanca: float = 0.16
    masa_bateria: float = 0.18
    masa_electronica: float = 0.06
    masa_carcasa: float = 0.15
    masa_pelvis: float = 0.05
    masa_varios: float = 0.15   # tornillería, cables, rodamientos, protectores
    masa_muslo: float = 0.03
    masa_tibia: float = 0.03
    masa_pie: float = 0.04
    masa_brazo: float = 0.02
    friccion_suelo: float = 0.8
    torsion_pie: float = 0.0      # fricción de giro de la suela (m). 0 = sin fricción de giro (condim 3, como hasta el informe 10)
    choques_internos: bool = True
    cadera_max: float = 120.0     # flexión máxima de cadera (grados)
    suelo: str = "plano"          # "plano" o "adoquin"
    hfield_archivo: str = ""
    hfield_tam: tuple = (1.0, 1.0, 0.02, 0.01)

    @property
    def dof_pierna(self):
        return 6 if self.candidato == "R1" else 5


def _servo_geom(nombre, pos=(0, 0, 0)):
    hx, hy, hz = SERVO_MEDIA
    return (f'<geom name="{nombre}" type="box" size="{hx} {hy} {hz}" pos="{pos[0]} {pos[1]} {pos[2]}" '
            f'mass="{SERVO_MASA}" class="servo"/>')


def _joint(nombre, eje, rango):
    return (f'<joint name="{nombre}" axis="{eje[0]} {eje[1]} {eje[2]}" '
            f'range="{rango[0]} {rango[1]}" class="servo"/>')


def _pie(p: Params, lado):
    """Geometría del pie según el candidato."""
    L, W = p.pie_largo, p.pie_ancho
    z = -p.alto_tobillo
    x0 = 0.015  # el tobillo queda un poco atrás del centro del pie
    if p.candidato == "R2":
        # Suela curva de lado a lado (radio 0,06 m) aproximada con 5 cápsulas longitudinales
        R = 0.06
        gs = []
        for yi in np.linspace(-W / 2 + 0.008, W / 2 - 0.008, 5):
            dz = R - np.sqrt(R ** 2 - yi ** 2)
            gs.append(f'<geom type="capsule" fromto="{x0 - L/2 + 0.008} {yi:.4f} {z + 0.008 + dz:.4f} '
                      f'{x0 + L/2 - 0.008} {yi:.4f} {z + 0.008 + dz:.4f}" size="0.008" '
                      f'mass="{p.masa_pie / 5:.4f}" class="pie"/>')
        return "\n".join(gs)
    if p.pie in ("P1", "P2", "P3"):
        return _pie_balancin(p, lado)
    # Pie plano tipo "pezuña": placa con cuatro almohadillas
    gs = [f'<geom type="box" size="{L/2} {W/2} 0.004" pos="{x0} 0 {z + 0.010}" mass="{p.masa_pie * 0.6:.4f}" class="pie"/>']
    for sx in (-1, 1):
        for sy in (-1, 1):
            gs.append(f'<geom type="sphere" size="0.006" pos="{x0 + sx * (L/2 - 0.012)} {sy * (W/2 - 0.012)} {z + 0.006}" '
                      f'mass="{p.masa_pie * 0.1:.4f}" class="pie"/>')
    return "\n".join(gs)


def _perfil_balancin(x, p: Params):
    """Altura de la suela sobre el plano en la posición x (marco del tobillo) para el pie de balancín."""
    if x < p.plano_atras:
        dx = p.plano_atras - x
        return p.radio_talon - np.sqrt(max(p.radio_talon ** 2 - dx ** 2, 0))
    if x > p.plano_adelante:
        dx = x - p.plano_adelante
        return p.radio_punta - np.sqrt(max(p.radio_punta ** 2 - dx ** 2, 0))
    return 0.0


def _pie_balancin(p: Params, lado):
    """Pies del informe 08.

    P1: talón y punta curvos (balancín), rígido.
    P2: P1 con dedo pasivo: los últimos 3 cm giran con una bisagra elástica (resorte + amortiguador).
    P3: P2 con suela blanda (contacto más complaciente, ~3 mm de compresión).
    La suela se aproxima con cápsulas transversales sobre el perfil.
    """
    L, W = p.pie_largo, p.pie_ancho
    z = -p.alto_tobillo
    x0 = 0.015
    xa, xb = x0 - L / 2, x0 + L / 2
    rc = 0.005  # radio de las cápsulas de la suela
    blando = ' solref="0.03 1" solimp="0.6 0.95 0.004"' if p.pie == "P3" else ""
    x_dedo = xb - p.largo_dedo if p.pie in ("P2", "P3") else xb + 1
    xs = np.arange(xa + rc, xb - rc + 1e-9, 0.01)
    xs = np.unique(np.concatenate([xs, [xb - rc, p.plano_atras, p.plano_adelante]]))
    pie, dedo = [], []
    for x in xs:
        zc = z + rc + _perfil_balancin(x, p)
        destino = dedo if x > x_dedo else pie
        xr = x - x_dedo if destino is dedo else x
        zr = zc - (z + rc) if destino is dedo else zc
        destino.append(f'<geom type="capsule" fromto="{xr:.4f} {-W/2 + rc:.4f} {zr:.4f} {xr:.4f} {W/2 - rc:.4f} {zr:.4f}" '
                       f'size="{rc}" mass="0.001" class="pie"{blando}/>')
    m_placa = p.masa_pie * (0.75 if dedo else 1.0) - 0.001 * len(pie)
    xc = (xa + min(x_dedo, xb)) / 2
    pie.insert(0, f'<geom type="box" size="{(min(x_dedo, xb) - xa)/2:.4f} {W/2} 0.003" pos="{xc:.4f} 0 {z + 0.012}" '
                  f'mass="{max(m_placa, 0.005):.4f}" contype="0" conaffinity="0" class="pie"/>')
    xml = "\n".join(pie)
    if dedo:
        m_dedo = p.masa_pie * 0.25 - 0.001 * len(dedo)
        xml += f"""
<body name="dedo_{lado}" pos="{x_dedo:.4f} 0 {z + rc:.4f}">
  <joint name="dedo_{lado}" axis="0 -1 0" range="0 40" stiffness="{p.rigidez_dedo}" damping="0.01" armature="0.0001"/>
  <geom type="box" size="{p.largo_dedo/2:.4f} {W/2} 0.003" pos="{p.largo_dedo/2:.4f} 0 0.007" mass="{max(m_dedo, 0.002):.4f}" contype="0" conaffinity="0" class="pie"/>
  {"".join(dedo)}
</body>"""
    return xml


def _pierna(p: Params, lado):
    s = 1 if lado == "izq" else -1
    n = lado
    ave = p.candidato == "R2"
    # Rangos (grados)
    r_cad_pitch = (-40, p.cadera_max) if not ave else (-p.cadera_max, 60)
    r_rod = (0, 150)
    eje_rod = (0, 1, 0) if not ave else (0, -1, 0)
    tobillo_roll = p.dof_pierna == 6
    xml = f"""
<body name="cadera_yaw_{n}" pos="0 {s * p.sep_cadera} -0.025">
  {_joint(f"cadera_yaw_{n}", (0, 0, 1), (-45, 45))}
  {_servo_geom(f"s_cyaw_{n}", (0, 0, -0.005))}
  <body name="cadera_roll_{n}" pos="0 0 -0.035">
    {_joint(f"cadera_roll_{n}", (1, 0, 0), (-30, 45) if s > 0 else (-45, 30))}
    {_servo_geom(f"s_croll_{n}", (0, 0, 0))}
    <body name="muslo_{n}" pos="0 0 0">
      {_joint(f"cadera_pitch_{n}", (0, -1, 0), r_cad_pitch)}
      {_servo_geom(f"s_cpitch_{n}", (0, s * 0.012, 0))}
      <geom type="capsule" fromto="0 0 -0.015 0 0 {-p.muslo + 0.015}" size="0.018" mass="{p.masa_muslo}" class="estructura"/>
      <body name="tibia_{n}" pos="0 0 {-p.muslo}">
        {_joint(f"rodilla_{n}", eje_rod, r_rod)}
        {_servo_geom(f"s_rod_{n}", (0, 0, 0))}
        <geom type="capsule" fromto="0 0 -0.015 0 0 {-p.tibia + 0.015}" size="0.016" mass="{p.masa_tibia}" class="estructura"/>
        <body name="tobillo_{n}" pos="0 0 {-p.tibia}">
          {_joint(f"tobillo_pitch_{n}", (0, 1, 0), (-90, 90))}
          {_servo_geom(f"s_tpitch_{n}", (0, 0, 0))}
"""
    if tobillo_roll:
        xml += f"""
          <body name="pie_{n}" pos="0 0 0">
            {_joint(f"tobillo_roll_{n}", (1, 0, 0), (-35, 35))}
            {_servo_geom(f"s_troll_{n}", (0, 0, -0.012))}
            {_pie(p, lado)}
            <site name="planta_{n}" pos="0.015 0 {-p.alto_tobillo}"/>
          </body>"""
    else:
        xml += f"""
          {_pie(p, lado)}
          <site name="planta_{n}" pos="0.015 0 {-p.alto_tobillo}"/>"""
    xml += """
        </body>
      </body>
    </body>
  </body>
</body>"""
    return xml


def _brazo(p: Params, lado):
    s = 1 if lado == "izq" else -1
    n = lado
    z_hombro = 0.025 + p.torso_alto - 0.02
    y_hombro = p.torso_ancho / 2 + 0.015
    tres = p.candidato == "R1"
    xml = f"""
<body name="hombro_{n}" pos="0 {s * y_hombro} {z_hombro}">
  {_joint(f"hombro_pitch_{n}", (0, -1, 0), (-180, 180))}
  {_servo_geom(f"s_hpitch_{n}", (0, 0, 0))}"""
    if tres:
        xml += f"""
  <body name="brazo_{n}" pos="0 {s * 0.01} 0">
    {_joint(f"hombro_roll_{n}", (s, 0, 0), (-10, 120))}
    {_servo_geom(f"s_hroll_{n}", (0, 0, -0.02))}"""
    else:
        xml += f"""
  <body name="brazo_{n}" pos="0 {s * 0.01} 0">"""
    xml += f"""
    <geom type="capsule" fromto="0 0 -0.02 0 0 {-p.brazo}" size="0.014" mass="{p.masa_brazo}" class="estructura"/>
    <body name="antebrazo_{n}" pos="0 0 {-p.brazo}">
      {_joint(f"codo_{n}", (0, -1, 0), (-10, 140))}
      {_servo_geom(f"s_codo_{n}", (0, 0, 0))}
      <geom type="capsule" fromto="0 0 -0.015 0 0 {-p.antebrazo}" size="0.014" mass="{p.masa_brazo}" class="estructura"/>
      <geom type="sphere" size="0.016" pos="0 0 {-p.antebrazo}" mass="0.005" class="pie"/>
    </body>
  </body>
</body>"""
    return xml


def _palancas(p: Params):
    z = 0.025 + p.torso_alto - 0.02
    xf = p.torso_prof / 2 + 0.02
    out = []
    for nombre, x, eje in (("palanca_del", xf, (0, -1, 0)), ("palanca_tras", -xf, (0, 1, 0))):
        out.append(f"""
<body name="{nombre}" pos="{x} 0 {z}">
  {_joint(nombre, eje, (-10, 200))}
  {_servo_geom("s_" + nombre, (0, 0, 0))}
  <geom type="capsule" fromto="0 0 -0.02 0 0 {-p.palanca}" size="0.010" mass="0.02" class="estructura"/>
  <geom type="sphere" size="0.016" pos="0 0 {-p.palanca}" mass="0.005" class="pie"/>
</body>""")
    return "\n".join(out)


def _torso_geoms(p: Params):
    h, w, d = p.torso_alto, p.torso_ancho, p.torso_prof
    zc = 0.025 + h / 2
    g = [f'<geom name="pelvis" type="box" size="0.035 0.065 0.018" pos="0 0 0" mass="{p.masa_pelvis}" class="estructura"/>']
    if p.torso == "caja":
        g.append(f'<geom name="carcasa" type="box" size="{d/2} {w/2} {h/2}" pos="0 0 {zc}" mass="{p.masa_carcasa}" class="estructura"/>')
    else:
        # Costados redondeados: el radio del costado es menor que la distancia al centro de masa,
        # así que acostado de lado el robot queda en equilibrio inestable y rueda.
        r = d / 2
        g.append(f'<geom name="carcasa" type="box" size="{d/2} {w/2 - r} {h/2}" pos="0 0 {zc}" mass="{p.masa_carcasa * 0.6:.4f}" class="estructura"/>')
        for s in (-1, 1):
            g.append(f'<geom type="capsule" fromto="0 {s*(w/2 - r):.4f} {zc - h/2 + r:.4f} 0 {s*(w/2 - r):.4f} {zc + h/2 - r:.4f}" '
                     f'size="{r}" mass="{p.masa_carcasa * 0.2:.4f}" class="estructura"/>')
        # Tapa superior redondeada para que no quede parado de cabeza
        g.append(f'<geom type="ellipsoid" size="{d/2} {w/2} 0.03" pos="0 0 {zc + h/2}" mass="0.01" class="estructura"/>')
    # Batería atrás y abajo, electrónica adelante (masas concentradas)
    g.append(f'<geom name="bateria" type="box" size="0.012 0.035 0.03" pos="-0.012 0 {zc - 0.02}" mass="{p.masa_bateria}" contype="0" conaffinity="0" group="2"/>')
    g.append(f'<geom name="electronica" type="box" size="0.008 0.03 0.03" pos="0.015 0 {zc + 0.02}" mass="{p.masa_electronica}" contype="0" conaffinity="0" group="2"/>')
    g.append(f'<geom name="varios" type="box" size="0.02 0.04 0.02" pos="0 0 {zc}" mass="{p.masa_varios}" contype="0" conaffinity="0" group="2"/>')
    return "\n".join(g)


def generar(p: Params) -> str:
    altura0 = p.muslo + p.tibia + p.alto_tobillo + 0.06 + 0.005
    if p.suelo == "adoquin":
        asset = (f'<asset><hfield name="adoquin" file="{p.hfield_archivo}" '
                 f'size="{p.hfield_tam[0]} {p.hfield_tam[1]} {p.hfield_tam[2]} {p.hfield_tam[3]}"/></asset>')
        suelo = f'<geom name="suelo" type="hfield" hfield="adoquin" contype="1" conaffinity="2" friction="{p.friccion_suelo} 0.01 0.001"/>'
    else:
        asset = ""
        suelo = f'<geom name="suelo" type="plane" size="5 5 0.1" contype="1" conaffinity="2" friction="{p.friccion_suelo} 0.01 0.001"/>'
    extremidades = _pierna(p, "izq") + _pierna(p, "der")
    if p.candidato in ("R1", "R2"):
        extremidades += _brazo(p, "izq") + _brazo(p, "der")
    else:
        extremidades += _palancas(p)
    return f"""<mujoco model="bipedo_{p.candidato}_{p.torso}">
  <compiler angle="degree" autolimits="true"/>
  <option timestep="0.002" integrator="implicitfast"/>
  <visual><global offwidth="1280" offheight="720"/></visual>
  <default>
    <default class="servo">
      <joint armature="0.01" damping="0.05" frictionloss="0.05" limited="true"/>
      <geom contype="2" conaffinity="1" rgba="0.15 0.15 0.15 1"/>
    </default>
    <default class="estructura"><geom contype="2" conaffinity="1" rgba="0.9 0.5 0.1 1"/></default>
    <default class="pie"><geom contype="2" conaffinity="1" rgba="0.2 0.6 0.9 1" {'condim="4" ' if p.torsion_pie > 0 else ''}friction="0.9 {p.torsion_pie if p.torsion_pie > 0 else 0.01} 0.001" solref="0.008 1"/></default>
  </default>
  {asset}
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    {suelo}
    <body name="torso" pos="0 0 {altura0:.3f}">
      <freejoint name="raiz"/>
      {_torso_geoms(p)}
      <site name="imu" pos="0 0 0.08"/>
      {extremidades}
    </body>
  </worldbody>
  <contact>
    <exclude body1="torso" body2="cadera_yaw_izq"/><exclude body1="torso" body2="cadera_yaw_der"/>
    <exclude body1="torso" body2="cadera_roll_izq"/><exclude body1="torso" body2="cadera_roll_der"/>
    <exclude body1="torso" body2="muslo_izq"/><exclude body1="torso" body2="muslo_der"/>
    {"".join(f'<exclude body1="torso" body2="{b}"/>' for b in ("hombro_izq", "hombro_der", "palanca_del", "palanca_tras") if p.candidato != "R3" or b.startswith("palanca")) if p.candidato == "R3" else '<exclude body1="torso" body2="hombro_izq"/><exclude body1="torso" body2="hombro_der"/>'}
  </contact>
</mujoco>"""


CANDIDATOS = ("R1", "R2", "R3")

_GRUPOS = (("cadera", "muslo", "tibia", "tobillo", "pie", "dedo"), ("hombro", "brazo", "antebrazo"))


def asignar_choques(m, internos=True):
    """Grupos de colisión: suelo=1, torso=2, pierna izq=4, pierna der=8, brazo izq=16, brazo der=32.
    Cada parte choca con el suelo y, si internos=True, con las demás partes (no consigo misma)."""
    import mujoco
    todos = 2 | 4 | 8 | 16 | 32
    for g in range(m.ngeom):
        if m.geom_contype[g] == 0 and m.geom_conaffinity[g] == 0:
            continue
        b = m.geom_bodyid[g]
        if b == 0:
            m.geom_contype[g], m.geom_conaffinity[g] = 1, todos
            continue
        nombre = m.body(b).name
        grupo = 2
        for i, pref in enumerate(_GRUPOS):
            if nombre.startswith(pref):
                grupo = (4 if nombre.endswith("izq") else 8) if i == 0 else (16 if nombre.endswith("izq") else 32)
        m.geom_contype[g] = grupo
        m.geom_conaffinity[g] = 1 | ((todos & ~grupo) if internos else 0)

if __name__ == "__main__":
    import mujoco
    for c in CANDIDATOS:
        for t in ("caja", "lente"):
            m = mujoco.MjModel.from_xml_string(generar(Params(candidato=c, torso=t)))
            masa = m.body_subtreemass[1]
            print(f"{c} {t}: nu_joints={m.njnt - 1} masa={masa:.3f} kg")
