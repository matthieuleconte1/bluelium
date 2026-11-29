"""Bluelium : icône de l'app en bleu « Électrique », astérisque de Helium inchangé.

Remplace, après les ressources de Helium (helium/resources/helium_resources.txt),
les icônes en couleur : onglets et fenêtres, Linux, logo des pages internes.
Les images viennent de specs/branding/, générées par tools/bluelium-icons.py.
Les icônes monochromes (barre d'outils, menus) gardent la même forme : inchangées.
L'icône macOS (Assets.car, app.icns) est dans macos_branding_spec.py.
"""
from pathlib import Path

ART = Path(__file__).resolve().parent / 'branding'
THEME = 'chrome/app/theme/'


def png(size):
  return (ART / f'product_logo_{size}.png').read_bytes()


BINARY_FILES = {}
for size in (16, 24, 48, 64, 128, 256):
  BINARY_FILES[THEME + f'chromium/product_logo_{size}.png'] = png(size)
for size in (24, 48, 64, 128, 256):
  BINARY_FILES[THEME + f'chromium/linux/product_logo_{size}.png'] = png(size)
for size in (16, 32):
  BINARY_FILES[THEME + f'default_100_percent/chromium/product_logo_{size}.png'] = png(size)
  BINARY_FILES[THEME + f'default_100_percent/chromium/linux/product_logo_{size}.png'] = png(size)
  # 200 % : le double de pixels sous le même nom.
  BINARY_FILES[THEME + f'default_200_percent/chromium/product_logo_{size}.png'] = png(size * 2)

NEW_FILES = {THEME + 'chromium/product_logo.svg': (ART / 'product_logo.svg').read_text()}
