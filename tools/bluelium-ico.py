#!/usr/bin/env python3
"""Bluelium : icône Windows (specs/branding/win/chromium.ico).

Usage : bluelium-ico.py   (Pillow)

Assemble les product_logo_<n>.png de specs/branding/ (faits par
tools/bluelium-icons.py) en un .ico, chaque taille dessinée et non réduite
depuis la plus grande. windows_branding_spec.py le copie à la place de
l'icône de Helium (exe, raccourcis, barre des tâches). À relancer après
bluelium-icons.py.
"""
from pathlib import Path

from PIL import Image

ART = Path(__file__).resolve().parent.parent / 'specs' / 'branding'
SIZES = (16, 24, 32, 48, 64, 128, 256)

images = [Image.open(ART / f'product_logo_{n}.png').convert('RGBA') for n in SIZES]
for n, image in zip(SIZES, images):
  if image.size != (n, n):
    raise SystemExit(f'product_logo_{n}.png fait {image.size}, pas {n}×{n}')
out = ART / 'win' / 'chromium.ico'
out.parent.mkdir(exist_ok=True)
images[-1].save(out, format='ICO', sizes=[(n, n) for n in SIZES],
                append_images=images[:-1])
print(f'{out} : {", ".join(str(n) for n in SIZES)}')
