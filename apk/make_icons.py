"""Genera el ícono, el ícono de notificación y la pantalla de arranque de NEXO Obras
a partir de los PNG del repositorio. Se ejecuta dentro de la carpeta apk/."""
import glob
import os
import sys
from PIL import Image, ImageDraw

RES = 'android/app/src/main/res'
BG = (18, 20, 21)        # #121415
LIME = (198, 241, 53)    # #c6f135
DENS = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}


def buscar():
    for n in ('icon-maskable-512.png', 'icon-512.png'):
        p = os.path.join('..', n)
        if os.path.exists(p):
            return p
    c = glob.glob('../*icon*.png') + glob.glob('../icons/*.png') + glob.glob('../icon*/*.png')
    c.sort(key=os.path.getsize, reverse=True)
    return c[0] if c else None


def dibujar_n(size=1024):
    im = Image.new('RGB', (size, size), BG)
    d = ImageDraw.Draw(im)
    m, w = int(size * 0.30), int(size * 0.10)
    x0, x1, y0, y1 = m, size - m, m, size - m
    d.rectangle([x0, y0, x0 + w, y1], fill=LIME)
    d.rectangle([x1 - w, y0, x1, y1], fill=LIME)
    d.polygon([(x0, y0), (x0 + w * 1.3, y0), (x1, y1), (x1 - w * 1.3, y1)], fill=LIME)
    return im


src = buscar()
if src:
    base = Image.open(src).convert('RGBA')
    print('Ícono de origen:', src, base.size)
else:
    print('AVISO: no encontré ningún ícono PNG en el repositorio; dibujo una N de NEXO.')
    base = dibujar_n().convert('RGBA')
    src = 'maskable'

# fondo: color de la esquina si es opaca, si no el color de la marca
esq = base.getpixel((1, 1))
bgc = esq[:3] if esq[3] == 255 else BG
plano = Image.new('RGBA', base.size, bgc + (255,))
plano.alpha_composite(base)
plano = plano.convert('RGBA').resize((1024, 1024), Image.LANCZOS)
es_maskable = 'maskable' in os.path.basename(src).lower()
print('Fondo del ícono: #%02x%02x%02x | maskable: %s' % (bgc + (es_maskable,)))

if not os.path.isdir(RES):
    print('ERROR: no existe', RES)
    sys.exit(1)

# color de fondo del ícono adaptable
os.makedirs(RES + '/values', exist_ok=True)
with open(RES + '/values/ic_launcher_background.xml', 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#%02x%02x%02x</color>\n</resources>\n' % bgc)

n = 0
for dens, (leg, fg) in DENS.items():
    d = '%s/mipmap-%s' % (RES, dens)
    os.makedirs(d, exist_ok=True)
    # ícono clásico (cuadrado) y redondo
    cuadrado = plano.resize((leg, leg), Image.LANCZOS)
    cuadrado.save(d + '/ic_launcher.png')
    mask = Image.new('L', (leg * 4, leg * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, leg * 4 - 1, leg * 4 - 1], fill=255)
    redondo = Image.new('RGBA', (leg, leg), (0, 0, 0, 0))
    redondo.paste(cuadrado, (0, 0), mask.resize((leg, leg), Image.LANCZOS))
    redondo.save(d + '/ic_launcher_round.png')
    # primer plano del ícono adaptable (la zona visible es 72 de 108)
    k = 90 / 108 if es_maskable else 72 / 108
    lado = int(fg * k)
    capa = Image.new('RGBA', (fg, fg), (0, 0, 0, 0))
    capa.paste(plano.resize((lado, lado), Image.LANCZOS), ((fg - lado) // 2, (fg - lado) // 2))
    capa.save(d + '/ic_launcher_foreground.png')
    n += 3
print('Íconos de la app escritos:', n)

# pantalla de arranque (reemplaza el logo de Capacitor)
k = 0
for f in glob.glob(RES + '/drawable*/splash.png'):
    w, h = Image.open(f).size
    lienzo = Image.new('RGB', (w, h), bgc)
    lado = int(min(w, h) * 0.34)
    logo = plano.resize((lado, lado), Image.LANCZOS)
    lienzo.paste(logo, ((w - lado) // 2, (h - lado) // 2))
    lienzo.save(f)
    k += 1
print('Pantallas de arranque reemplazadas:', k)
