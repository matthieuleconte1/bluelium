#!/usr/bin/env python3
"""Bluelium : icônes Windows (specs/branding/win/*.ico).

Usage : bluelium-ico.py   (Pillow)

- chromium.ico : exe, raccourcis, barre des tâches, installateur. Assemble
  les product_logo_<n>.png de specs/branding/ (faits par
  tools/bluelium-icons.py), chaque taille dessinée et non réduite depuis la
  plus grande ;
- chromium_doc.ico, chromium_pdf.ico : fichiers HTML et PDF ouverts par
  Bluelium, depuis file.png (comme Helium, la même image pour les deux).

windows_branding_spec.py les copie à la place des icônes de Helium. À relancer
après bluelium-icons.py.
"""
from pathlib import Path

from PIL import Image

ART = Path(__file__).resolve().parent.parent / 'specs' / 'branding'
SIZES = (16, 24, 32, 48, 64, 128, 256)
OUT = ART / 'win'
OUT.mkdir(exist_ok=True)

images = [Image.open(ART / f'product_logo_{n}.png').convert('RGBA') for n in SIZES]
for n, image in zip(SIZES, images):
  if image.size != (n, n):
    raise SystemExit(f'product_logo_{n}.png fait {image.size}, pas {n}×{n}')
images[-1].save(OUT / 'chromium.ico', format='ICO', sizes=[(n, n) for n in SIZES],
                append_images=images[:-1])
print(f'{OUT / "chromium.ico"} : {", ".join(str(n) for n in SIZES)}')

page = Image.open(ART / 'file.png').convert('RGBA')
pages = [page.resize((n, n), Image.LANCZOS) for n in SIZES]
for name in ('chromium_doc.ico', 'chromium_pdf.ico'):
  pages[-1].save(OUT / name, format='ICO', sizes=[(n, n) for n in SIZES],
                 append_images=pages[:-1])
  print(f'{OUT / name} : {", ".join(str(n) for n in SIZES)}')
