#!/usr/bin/env python3
"""Bluelium : génère les icônes de l'app (variante « Électrique ») dans specs/branding/.

Usage : bluelium-icons.py   (macOS : rsvg-convert, iconutil et actool d'Xcode 26+)

Même astérisque que Helium (tracé exact de helium-macos, AppIcon.icon/Assets/
logo.svg), même grille ; seul le bleu change : dégradé #0b1fa0 → #3450d1 →
#5a86ff. Les fichiers produits sont commités ; branding_spec.py les copie dans
l'arbre après les ressources de Helium. À relancer seulement si le dessin change.

Sorties :
- product_logo_<n>.png : onglets, Linux, Windows (mêmes tailles que
  helium/resources/generate_resources.txt). Comme l'icône Linux et Windows de
  Helium (app_icon/raw.png) : squircle plein cadre, astérisque plein, sans
  relief ; le dégradé Électrique remplace son bleu uni ;
- file.png : icône de document (Windows), comme app_icon/file.png ;
- product_logo.svg : logo vectoriel des pages internes ;
- mac/ : Assets.car (icône Liquid Glass de macOS 26 + images pour les macOS
  plus anciens) et app.icns, comme helium-macos/resources/assets.
"""
import json
import math
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / 'specs' / 'branding'

GLYPH = ('M305.24 475.7L256 512L206.76 475.7L229.136 302.496L90.1 408.44L34 384'
         'L40.85 323.27L202.256 256L40.85 188.73L34 128L90.1 103.56L229.136 209.504'
         'L206.76 36.3L256 0L305.24 36.3L282.864 209.504L421.9 103.56L478 128'
         'L471.15 188.73L309.744 256L471.15 323.27L478 384L421.9 408.44'
         'L282.864 302.496L305.24 475.7Z')
TOP, MID, BOTTOM = '#0b1fa0', '#3450d1', '#5a86ff'
GLYPH_RATIO = 0.72  # hauteur de l'astérisque / côté du carré, comme Helium


def squircle_path(x0, side):
  """Carré aux coins continus, comme l'icône Linux et Windows de Helium
  (app_icon/raw.png) : coins en superellipse d'exposant 2,4 sur 30 % du côté."""
  radius, exponent, steps = 0.302 * side, 2.4, 24
  corners = (  # centre du coin, sens x et y vers l'extérieur
      (x0 + side - radius, x0 + radius, 1, -1),
      (x0 + side - radius, x0 + side - radius, 1, 1),
      (x0 + radius, x0 + side - radius, -1, 1),
      (x0 + radius, x0 + radius, -1, -1),
  )
  points = []
  for index, (cx, cy, sx, sy) in enumerate(corners):
    for step in range(steps + 1):
      t = step / steps * math.pi / 2
      if index % 2 == 0:  # du haut vers la droite, puis du bas vers la gauche
        t = math.pi / 2 - t
      cos, sin = math.cos(t), math.sin(t)
      dx = radius * cos ** (2 / exponent)
      dy = radius * sin ** (2 / exponent)
      points.append(f'{cx + sx * dx:.2f} {cy + sy * dy:.2f}')
  return 'M' + 'L'.join(points) + 'Z'


def flat_icon_layers(x0, side, ids=''):
  """Icône Linux et Windows : squircle en dégradé Électrique, astérisque plein."""
  scale = GLYPH_RATIO * side / 512
  offset = x0 + side / 2 - 256 * scale
  defs = (f'<linearGradient id="bg{ids}" x1="0" y1="{x0}" x2="0" y2="{x0 + side}" '
          'gradientUnits="userSpaceOnUse">'
          f'<stop offset="0" stop-color="{TOP}"/><stop offset=".5" stop-color="{MID}"/>'
          f'<stop offset="1" stop-color="{BOTTOM}"/></linearGradient>')
  layers = (f'<path d="{squircle_path(x0, side)}" fill="url(#bg{ids})"/>'
            f'<path d="{GLYPH}" transform="translate({offset:.2f} {offset:.2f}) '
            f'scale({scale:.4f})" fill="#fbfcff"/>')
  return defs, layers


def flat_icon_svg(canvas, x0, side):
  defs, layers = flat_icon_layers(x0, side)
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas}" height="{canvas}" '
          f'viewBox="0 0 {canvas} {canvas}"><defs>{defs}</defs>{layers}</svg>\n')


def file_icon_svg():
  """Icône de document (Windows : fichiers HTML et PDF ouverts par Bluelium),
  comme helium/resources/branding/app_icon/file.png : page au coin plié,
  l'icône de l'app au centre bas."""
  defs, layers = flat_icon_layers(141, 229, ids='f')
  # Même place que dans le file.png de Helium : 141 à 370 en x, 199 à 428 en y.
  layers = f'<g transform="translate(0 58)">{layers}</g>'
  page = 'M96 28H300L428 156V476Q428 488 416 488H96Q84 488 84 476V40Q84 28 96 28Z'
  fold = 'M300 28L428 156H316Q300 156 300 140Z'
  return f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <defs>{defs}
    <linearGradient id="paper" x1="0" y1="28" x2="0" y2="488" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#f5f5f5"/><stop offset="1" stop-color="#fafafa"/>
    </linearGradient>
    <linearGradient id="fold" x1="300" y1="156" x2="380" y2="76" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4e4e4"/>
    </linearGradient>
    <filter id="drop" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000" flood-opacity=".22"/>
    </filter>
    <filter id="foldshadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="-6" dy="8" stdDeviation="8" flood-color="#000" flood-opacity=".18"/>
    </filter>
  </defs>
  <path d="{page}" fill="url(#paper)" filter="url(#drop)"/>
  <path d="{fold}" fill="url(#fold)" filter="url(#foldshadow)"/>
  {layers}
</svg>
'''


def icon_svg(canvas, x0, side, radius, *, shadow, relief):
  """Carré arrondi en dégradé et astérisque, sur un canevas transparent."""
  scale = GLYPH_RATIO * side / 512
  centre = x0 + side / 2
  offset = centre - 256 * scale
  glyph_fill = 'url(#glyph)' if relief else '#fbfcff'
  defs = f'''
    <linearGradient id="bg" x1="0" y1="{x0}" x2="0" y2="{x0 + side}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{TOP}"/><stop offset=".5" stop-color="{MID}"/><stop offset="1" stop-color="{BOTTOM}"/>
    </linearGradient>
    <linearGradient id="glyph" x1="0" y1="0" x2="0" y2="512" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d6e0ff"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="{x0}" x2="0" y2="{x0 + side}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="{side * 0.012:.1f}" stdDeviation="{side * 0.012:.1f}" flood-color="#000" flood-opacity=".3"/>
    </filter>'''
  body = f'x="{x0}" y="{x0}" width="{side}" height="{side}" rx="{radius}"'
  shadow_attr = ' filter="url(#shadow)"' if shadow else ''
  layers = [f'<rect {body} fill="url(#bg)"{shadow_attr}/>']
  if relief:
    layers += [f'<rect {body} fill="url(#shine)"/>',
               f'<rect x="{x0 + 1.5}" y="{x0 + 1.5}" width="{side - 3}" height="{side - 3}" '
               f'rx="{radius - 1.5}" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="3"/>']
  layers.append(f'<path d="{GLYPH}" transform="translate({offset:.2f} {offset:.2f}) '
                f'scale({scale:.4f})" fill="{glyph_fill}"/>')
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{canvas}" height="{canvas}" '
          f'viewBox="0 0 {canvas} {canvas}"><defs>{defs}</defs>{"".join(layers)}</svg>\n')


def render(svg, size, dest):
  dest.parent.mkdir(parents=True, exist_ok=True)
  subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), '-o', str(dest)],
                 input=svg.encode(), check=True)


def run(*cmd, **kw):
  return subprocess.run(cmd, check=True, **kw)


def main():
  for tool in ('rsvg-convert', 'iconutil', 'xcrun'):
    if not shutil.which(tool):
      sys.exit(f'{tool} manquant (brew install librsvg ; Xcode pour iconutil et actool)')
  if OUT.exists():
    shutil.rmtree(OUT)
  OUT.mkdir(parents=True)

  # Icône plein cadre (comme helium/resources/branding/app_icon/raw.png).
  raw = flat_icon_svg(1024, 22, 980)
  for size in (16, 24, 32, 48, 64, 128, 256):
    render(raw, size, OUT / f'product_logo_{size}.png')
  # Icône de document, pour les .ico de fichiers sous Windows (bluelium-ico.py).
  render(file_icon_svg(), 512, OUT / 'file.png')

  # Logo vectoriel des pages internes (chrome/app/theme/chromium/product_logo.svg).
  (OUT / 'product_logo.svg').write_text(flat_icon_svg(256, 0, 256))

  # macOS avant 26 : grille Apple (carré de 824 sur 1024, ombre) ; 16 et 32 px
  # tirés d'une version recadrée, plus lisible (comme legacy_crop.png).
  legacy = icon_svg(1024, 100, 824, 185, shadow=True, relief=True)
  crop = icon_svg(512, 24, 463, 104, shadow=True, relief=True)

  with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    assets = tmp / 'Assets.xcassets'
    appiconset = assets / 'AppIcon.appiconset'
    iconset = assets / 'Icon.iconset'
    icns_set = tmp / 'app.iconset'
    images = []
    for size in (16, 32, 64, 128, 256, 512, 1024):
      render(crop if size <= 32 else legacy, size, appiconset / f'appicon_{size}.png')
    for point in (16, 32, 128, 256, 512):
      for scale in (1, 2):
        px = point * scale
        if px > 1024:
          continue
        images.append({'filename': f'appicon_{px}.png', 'idiom': 'mac',
                       'scale': f'{scale}x', 'size': f'{point}x{point}'})
        suffix = '@2x' if scale == 2 else ''
        icns_set.mkdir(exist_ok=True)
        shutil.copy(appiconset / f'appicon_{px}.png',
                    icns_set / f'icon_{point}x{point}{suffix}.png')
    (appiconset / 'Contents.json').write_text(json.dumps(
        {'images': images, 'info': {'author': 'xcode', 'version': 1}}, indent=2))
    (assets / 'Contents.json').write_text(json.dumps({'info': {'author': 'xcode', 'version': 1}}))
    # « Icon » : icône de document, comme helium-macos (256 et 512).
    render(crop, 256, iconset / 'icon_256x256.png')
    render(crop, 512, iconset / 'icon_256x256@2x.png')

    # macOS 26+ : icône Liquid Glass, dégradé Électrique, astérisque d'Helium.
    icon = tmp / 'AppIcon.icon'
    (icon / 'Assets').mkdir(parents=True)
    (icon / 'Assets' / 'logo.svg').write_text(
        '<svg width="512" height="512" viewBox="0 0 512 512" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg"><path d="{GLYPH}" fill="currentColor"/></svg>\n')
    srgb = lambda h: 'srgb:' + ','.join(f'{int(h[i:i + 2], 16) / 255:.5f}' for i in (1, 3, 5)) + ',1.00000'
    (icon / 'icon.json').write_text(json.dumps({
      'features': ['specular-location'],
      'fill-specializations': [
        {'value': {'linear-gradient': [srgb(TOP), srgb(BOTTOM)]}},
        {'appearance': 'dark', 'value': 'automatic'},
      ],
      'groups': [{
        'layers': [{
          'fill-specializations': [
            {'value': {'solid': 'srgb:0.98431,0.98824,1.00000,1.00000'}},
            {'appearance': 'tinted', 'value': {'solid': 'srgb:0.98431,0.98824,1.00000,1.00000'}},
          ],
          'glass': True, 'hidden': False, 'image-name': 'logo.svg', 'name': 'logo',
          'opacity-specializations': [{'value': 1}, {'appearance': 'dark', 'value': 0.96}],
          'position': {'scale': 1.45, 'translation-in-points': [0, 0]},
        }],
        'shadow': {'kind': 'neutral', 'opacity': 0.2},
        'specular': 'inside',
        'translucency': {'enabled': True, 'value': 0.5},
      }],
      'supported-platforms': {'squares': 'shared'},
    }, indent=2))

    compiled = tmp / 'out'
    compiled.mkdir()
    result = run('xcrun', 'actool', '--output-format=xml1', '--notices', '--warnings', '--errors',
                 '--platform=macosx', '--target-device=mac',
                 '--lightweight-asset-runtime-mode=enabled',
                 '--enable-icon-stack-fallback-generation=disabled',
                 '--include-all-app-icons', '--app-icon=AppIcon',
                 '--minimum-deployment-target=12.0',
                 f'--output-partial-info-plist={tmp / "partial.plist"}',
                 f'--compile={compiled}', str(assets), str(icon),
                 capture_output=True)
    report = plistlib.loads(result.stdout)
    for key in ('com.apple.actool.errors', 'com.apple.actool.document.errors'):
      if report.get(key):
        sys.exit(f'actool : {report[key]}')
    (OUT / 'mac').mkdir()
    shutil.copy(compiled / 'Assets.car', OUT / 'mac' / 'Assets.car')
    run('iconutil', '-c', 'icns', str(icns_set), '-o', str(OUT / 'mac' / 'app.icns'))
    # Aperçu pour relire le dessin (non utilisé par le build).
    render(legacy, 512, OUT / 'preview.png')

  for path in sorted(OUT.rglob('*')):
    if path.is_file():
      print(f'{path.relative_to(REPO)}  {path.stat().st_size} o')


if __name__ == '__main__':
  main()
