"""Bluelium : Shimmer Tab en français.

Shimmer choisit sa langue d'après le navigateur (navigator.languages) parmi
les locales embarquées. Depuis 1.4, il embarque une locale « fr », mais ses
textes sont encore ceux de l'anglais. On ajoute notre « fr » juste après la
sienne dans le même objet : la dernière clé l'emporte, l'interface et les
messages d'accueil passent en français quand le navigateur est en français,
et restent en anglais sinon. Une clé absente de fr.json retombe sur
l'anglais (comportement de Shimmer).

La traduction est dans reference/shimmer/fr.json, aux clés de
helium-newtab/src/locales/en.json (1.4.1).
"""
import json
from pathlib import Path

FR = json.loads((Path(__file__).parent / 'reference/shimmer/fr.json').read_text())

NEW_FILES = {}
EDITS = [
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
   ',"./locales/he.json":',
   ',"./locales/fr.json":' + json.dumps(FR, ensure_ascii=False, separators=(',', ':'))
   + ',"./locales/he.json":'),
]
