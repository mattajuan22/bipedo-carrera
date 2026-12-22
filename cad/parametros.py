"""Medidas del CAD de la pierna de R1, en mm y grados.

Marco de la pierna (izquierda): origen en el cruce de los ejes roll y pitch de la cadera,
x adelante, y izquierda (hacia afuera), z arriba. La pierna derecha es el espejo en y.
Signos de los ángulos: los de sim/modelos.py.
"""

# --- Servo STS3215 / STS3250 (misma carcasa) -------------------------------------------------
# Marco del servo: eje de giro = z, disco principal hacia +z, carcasa hacia -x.
# Fuentes: plano de Waveshare citado por protojoint.ai y por varios proyectos con calibrador.
S_FRENTE = 10.11          # del eje al extremo corto de la carcasa
S_LARGO = 45.23
S_ANCHO = 24.73
S_CARA = 14.5             # del centro a cada cara atornillable
S_RESALTE = 17.5          # hasta el resalte de la etiqueta / de abajo
S_DISCO = 18.625          # del centro a la cara exterior de cada disco (37,25 en total)
S_DISCO_D = 19.95
S_DISCO_PCD = 14.0        # 4 agujeros M3
S_AGUJ_Y = 10.25          # tornillos M2 de la carcasa, a cada lado del eje
S_AGUJ_CERCA = -8.3
S_AGUJ_LEJOS_DISCO = -29.0      # par lejano, cara del disco principal (sin usar: ver README)
S_AGUJ_LEJOS_LOCO = -32.75      # par lejano, cara del disco loco
S_ENCHUFE_X = (-18.0, -10.4)    # zona de los dos conectores, cara del disco loco
S_ENCHUFE_Y = 11.0
S_ENCHUFE_ALTO = 10.0           # conector (6 mm) más la curva del cable
S_MASA = 55.0

# --- Ajustes de impresión --------------------------------------------------------------------
HOLGURA = 0.20            # por lado entre carcasa y jaula
HOLGURA_DISCO = 0.10      # por lado entre disco y oreja
PARED = 2.8
PLACA = 3.25              # placas de la jaula sobre las caras atornillables

# --- Orejas que abrazan los dos discos -------------------------------------------------------
OREJA_R = 11.5
OREJA_R_LOCO = 10.2       # la del disco loco no puede tocar los conectores
OREJA_E = 6.0
OREJA_AGARRE = 3.4        # plástico bajo la cabeza del tornillo M3x6
AGARRE_YAW = 13.4         # ídem en el disco del yaw, con tornillos M3x16

# --- Cadena de la pierna ---------------------------------------------------------------------
MUSLO = 100.0
TIBIA = 100.0
ALTO_TOBILLO = 30.0
X_ROLL = -45.0            # centro de los servos de roll, detrás de los ejes de pitch
Z_DISCO_YAW = 57.0        # cara del disco del servo de yaw, sobre el eje de la cadera

RANGO = {                 # límites mecánicos del CAD
    "cadera_yaw": (-45, 45),
    "cadera_roll": (-32, 30),
    "cadera_pitch": (-15, 140),
    "rodilla": (0, 110),
    "tobillo_pitch": (-82, 25),
    "tobillo_roll": (-23, 23),
}

# --- Rodamiento 6805 del yaw -----------------------------------------------------------------
ROD_DI, ROD_DE, ROD_A = 25.0, 37.0, 7.0

# --- Pie P2 (informe 08) ---------------------------------------------------------------------
PIE_X = (-45.0, 75.0)
PIE_ANCHO = 70.0
PIE_PLANO = (-15.0, 30.0)
R_TALON, R_PUNTA = 60.0, 120.0
X_DEDO = 45.0             # centro de la bisagra
SUELA = 8.0               # espesor de la suela en la zona plana
SUELA_MIN = 3.0
PLACA_PIE = 3.0
BISAGRA_LARGO = 10.0
BISAGRA_ESPESOR = 2.8     # ver verificar.py: rigidez de 0,8 N·m/rad con E = 60 MPa

DENSIDAD = {"PETG": 1.27e-3, "TPU": 1.21e-3}      # g/mm3
LLENADO = {"PETG": 0.70, "TPU": 0.45}             # fracción sólida supuesta (4 paredes + relleno)
