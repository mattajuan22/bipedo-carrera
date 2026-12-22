# CAD

CAD paramétrico en código (CadQuery). Una sola fuente de verdad que exporta:

- STEP para revisión y edición en cualquier programa CAD.
- STL para imprimir (Prusa XL, Kobra X), ya orientados sobre la cama.
- MJCF, mallas y `medidas_pierna.json` para la simulación en `sim/`.

Estado: primera versión de una pierna completa de R1, pendiente de imprimir y probar. Falta torso, brazos y cabeza.

Modelo interactivo: https://claude.ai/artifact/GGX7YwQVKUesTh8exC9n84 (privado).

## Uso

```
pip install cadquery manifold3d numpy scipy trimesh
python cad/verificar.py            # choques, recorridos, masas
python cad/exportar.py [carpeta]   # por defecto cad/export/
```

| Archivo | Qué tiene |
| --- | --- |
| `parametros.py` | Todas las medidas, holguras y rangos |
| `servo.py` | Servo STS3215/STS3250, jaula, orejas y sitio de cada servo |
| `piezas.py` | Las 9 piezas de la pierna izquierda; la derecha es el espejo |
| `ensamble.py` | Eslabones, ejes y cinemática |
| `poses_simuladas.csv` | 946 posturas de marcha y de levantarse, para buscar choques |

## Diseño

- Los ejes, el muslo (100 mm), la tibia (100 mm) y el tobillo (30 mm) son los de la simulación, así que la cinemática sigue valiendo.
- Los servos de roll van 45 mm **detrás** del eje de pitch. Ya no se solapan y los ejes siguen cruzándose. A cambio sobresalen unos 70 mm por detrás.
- El servo va directo en la rodilla, sin engranajes.
- El disco del lado de los conectores gira libre: todo el par pasa por la oreja del disco principal.
- Rangos sin choque: yaw ±45, roll de cadera −32 a 30, pitch de cadera −15 a 140, rodilla 0 a 110, pitch de tobillo −82 a 25, roll de tobillo ±23. Con la cadera recta, la rodilla llega a 104.

## Imprimir

PETG, 4 paredes, 40 % de relleno. Suela en TPU 95A. Primero solo `0_prueba_de_ajuste_servo.stl`: las medidas del servo salen de planos citados por terceros, no de un servo medido. Si no entra bien, se corrige `HOLGURA` en `parametros.py`.

## Comprar para una pierna

| Pieza | Cantidad | Dónde |
| --- | --- | --- |
| STS3215 (o STS3250, misma carcasa) | 6 | |
| Rodamiento 6805 (25 × 37 × 7) | 1 | Yaw, en la base |
| Tornillo M2 × 6 rosca plástico | 36 | 6 por servo |
| Tornillo M3 × 6 | 40 | 8 por articulación, menos el yaw |
| Tornillo M3 × 16 | 4 | Disco del yaw |
| Tornillo M3 × 6 rosca plástico | 7 | Suela: 5 al pie y 2 al dedo |
| Tornillo M4 | 4 | Base al banco |

## Armar

1. Asignar el número de cada servo y llevarlo al centro antes de montarlo.
2. Quitar los discos, deslizar cada servo en su jaula por el extremo del eje, poner los 6 M2 y volver a poner los discos.
3. Meter el 6805 en la base y atornillar el soporte de cadera al disco del yaw con los M3 × 16.
4. Atornillar cada cruceta primero al servo de roll y después al de pitch.
5. Unir la tibia a la rodilla.
6. Atornillar la suela al pie y al dedo.

## Límites

- Resistencia estimada por elementos finitos con el par máximo del STS3215 (2,94 N·m) y objetivo de 2: cruceta de cadera 3,2; cruceta de tobillo 2,5; muslo 5,2; tibia 4,6; pie 2,5 (48 N en la punta); soporte de cadera 2,1.
- Una impresión mala podría romperse con esa misma carga en la cruceta de tobillo, el pie y el soporte de cadera.
- Con el par del STS3250 (4,9 N·m) solo se probaron el muslo (3,1) y la tibia (2,8).
- Sin comprobar: caídas y golpes, tornillos, fatiga, calor, la suela y la base.
- Al rodar de boca arriba, 8 de 242 posturas de levantarse tocan un pie con el otro pie o pierna. Hay que repetir esa rutina con estas formas.
