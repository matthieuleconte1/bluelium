"""Bluelium : icônes redessinées (planche « Icônes »), un seul trait.

Toutes dessinées sur 24, trait 1,8 aux bouts et angles ronds.

- Barre d'outils : recharger, favori (vide et plein), bouclier du bloqueur,
  extensions, site sans icône. Les tracés SVG ci-dessous sont convertis au
  format .icon de Chromium, dans la taille d'origine de chaque fichier.
- Paramètres : jeu d'icônes « bluelium » ajouté à icons.html.ts et utilisé par
  le menu. Les autres icônes des pages internes ne changent pas.

Après reference_finishing_spec.py et blocker_toolbar_spec.py, qui avaient
déjà remplacé star.icon et shield.icon.
"""
import re
from pathlib import Path

TRAIT = 1.8
SVG = {
    'globe': 'M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 0 0 0-17zM3.5 12h17M12 3.5a3.9 8.5 0 1 0 0 17a3.9 8.5 0 0 0 0-17z',
    'recharger': 'M18.71 15.87A7.6 7.6 0 1 1 17.65 7.21L19.25 8.81M19.25 3.41V8.81H13.85',
    'favori': 'M8 4h8a1.5 1.5 0 0 1 1.5 1.5V20L12 16.2 6.5 20V5.5A1.5 1.5 0 0 1 8 4z',
    'bouclier': 'M12 3.5l6.2 2.3a1.5 1.5 0 0 1 1 1.4v4.3c0 4.2-2.8 7.2-7.2 9c-4.4-1.8-7.2-4.8-7.2-9V7.2a1.5 1.5 0 0 1 1-1.4z',
    'extensions': 'M5 7.5H8a2.4 2.4 0 1 1 4 0H15a1.5 1.5 0 0 1 1.5 1.5V12a2.4 2.4 0 1 1 0 4V19a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 19V16a2.4 2.4 0 1 0 0-4V9A1.5 1.5 0 0 1 5 7.5z',
    'profils': 'M12 4a3.8 3.8 0 1 0 0 7.6a3.8 3.8 0 0 0 0-7.6zM4.8 20c.6-3.4 3.4-5.2 7.2-5.2s6.6 1.8 7.2 5.2',
    'apparence': 'M12 3.8c3.5 3.8 6 6.7 6 10.2a6 6 0 0 1-12 0c0-3.5 2.5-6.4 6-10.2zM12 17a3 3 0 0 0 3-3',
    'confidentialite': 'M7 10.5h10a1.8 1.8 0 0 1 1.8 1.8v6.4a1.8 1.8 0 0 1-1.8 1.8H7a1.8 1.8 0 0 1-1.8-1.8v-6.4A1.8 1.8 0 0 1 7 10.5zM8 10.5V7.7a4 4 0 0 1 8 0v2.8M12 14.3v2.4',
    'performances': 'M5.6 18.4a8.7 8.7 0 1 1 12.8 0M12 13.5l3.6-3.6',
    'navigateur': 'M6 4.5h12a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2zM4 9.5h16',
    'demarrage': 'M12 4v7.5M7.2 6.9a7.2 7.2 0 1 0 9.6 0',
    'telechargements': 'M12 4v10.5M7.5 10.5L12 15l4.5-4.5M5 19.5h14',
    'accessibilite': 'M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 0 0 0-17zM12 7.5v.01M8 10.3c2.6.7 5.4.7 8 0M12 10.9v3l-1.9 3M12 13.9l1.9 3',
    'systeme': 'M6.5 5h11A1.5 1.5 0 0 1 19 6.5V15H5V6.5A1.5 1.5 0 0 1 6.5 5zM3 18.5h18',
    'recherche': 'M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13zM15.3 15.3L20 20',
    'langues': 'M4 6h9M8.5 4v2M11 6c-1 4-3.5 6.5-7 8M6 9c1.5 2.5 3 4 5 5M12 20l4-10 4 10M13.5 17h5',
    'apropos': 'M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 0 0 0-17zM12 11v5M12 8v.01',
    'externe': 'M13.5 5H19v5.5M19 5l-8 8M10 5.5H7A2 2 0 0 0 5 7.5V17a2 2 0 0 0 2 2h9.5a2 2 0 0 0 2-2v-3',
    'accueil': 'M4.5 11.2L12 4.5l7.5 6.7V18a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 18zM9.7 19.5v-5a1 1 0 0 1 1-1h2.6a1 1 0 0 1 1 1v5',
    'reinitialiser': 'M8.5 4.5L4 9l4.5 4.5M4 9h10.2a5.3 5.3 0 0 1 0 10.6H9',
}

COMMANDES = {
    'M': ('MOVE_TO', 2), 'L': ('LINE_TO', 2), 'H': ('H_LINE_TO', 1),
    'V': ('V_LINE_TO', 1), 'C': ('CUBIC_TO', 6), 'S': ('CUBIC_TO_SHORTHAND', 4),
    'A': ('ARC_TO', 7), 'Z': ('CLOSE', 0),
}


def icone(nom, taille, plein=False):
  """Tracé SVG (24 × 24) → fichier .icon de `taille`, au trait ou plein."""
  k = taille / 24
  n = lambda v: f'{v * k:.3f}'.rstrip('0').rstrip('.') + 'f' if v * k % 1 else f'{v * k:g}'
  lignes = [f'// Bluelium : {nom} (specs/icons_spec.py).', f'CANVAS_DIMENSIONS, {taille}']
  if not plein:
    lignes.append(f'STROKE, {n(TRAIT)}')
  for lettre, suite in re.findall(r'([A-Za-z])([^A-Za-z]*)', SVG[nom]):
    commande, compte = COMMANDES[lettre.upper()]
    relatif = lettre.islower() and commande != 'CLOSE'
    if commande == 'CLOSE':
      lignes.append('CLOSE')
      continue
    if commande == 'CUBIC_TO_SHORTHAND' and relatif:
      # Pas de version relative dans Chromium : aucune icône de la barre ici.
      raise ValueError(nom)
    valeurs = [float(v) for v in re.findall(r'-?(?:\d+\.?\d*|\.\d+)', suite)]
    assert valeurs and len(valeurs) % compte == 0, (nom, lettre, suite)
    for i in range(0, len(valeurs), compte):
      v = valeurs[i:i + compte]
      if commande == 'ARC_TO':  # rotation et drapeaux : jamais à l'échelle
        args = [n(v[0]), n(v[1])] + [f'{x:g}' for x in v[2:5]] + [n(v[5]), n(v[6])]
      else:
        args = [n(x) for x in v]
      # Un déplacement suivi d'autres points continue en segments (SVG).
      c = 'LINE_TO' if commande == 'MOVE_TO' and i else commande
      lignes.append(', '.join([('R_' if relatif else '') + c] + args))
  return ',\n'.join(lignes).replace('.py).,', '.py).') + '\n'


VI = 'components/vector_icons/'
OI = 'components/omnibox/browser/vector_icons/'
NEW_FILES = {
    VI + 'refresh.icon': icone('recharger', 24),
    VI + 'reload_chrome_refresh_old.icon': icone('recharger', 20),
    'chrome/app/vector_icons/reload_touch_old.icon': icone('recharger', 24),
    VI + 'shield.icon': icone('bouclier', 20),
    VI + 'chrome_extension.icon': icone('extensions', 20),
    VI + 'extension_chrome_refresh_old.icon': icone('extensions', 20),
    VI + 'globe.icon': icone('globe', 16),
    VI + 'globe_old.icon': icone('globe', 16),
    'chrome/app/vector_icons/home.icon': icone('accueil', 24),
    OI + 'star.icon': icone('favori', 20),
    OI + 'star_chrome_refresh_old.icon': icone('favori', 20),
    OI + 'star_filled.icon': icone('favori', 20, plein=True),
    OI + 'star_active_chrome_refresh_old.icon': icone('favori', 20, plein=True),
}

# Lien externe : sert de masque ou d’image, même gris que l’original.
for nom in ('open_in_new.svg', 'open_in_new_old.svg'):
  NEW_FILES['ui/webui/resources/images/' + nom] = (
      '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="none" '
      f'stroke="#5F6368" stroke-width="{TRAIT}" stroke-linecap="round" '
      f'stroke-linejoin="round"><path d="{SVG["externe"]}"/></svg>\n')

# Site sans icône : le même globe en image (specs/branding/favicon/).
ART = Path(__file__).resolve().parent / 'branding' / 'favicon'
BINARY_FILES = {}
for echelle in (1, 2, 3):
  for sombre in ('', '_dark'):
    for taille in (16, 32, 64):
      suffixe = '' if taille == 16 else f'_{taille}'
      BINARY_FILES[f'ui/resources/default_{echelle}00_percent/common/'
                   f'default_favicon{sombre}{suffixe}.png'] = (
          ART / f'globe{sombre}_{taille * echelle}.png').read_bytes()

ICONS = 'chrome/browser/resources/settings/icons.html.ts'
MENU = 'chrome/browser/resources/settings/settings_menu/settings_menu.html.ts'
# La couleur suit celle que cr-icon donne au remplissage (menu, sélection).
JEU = ''.join(
    f'      <g id="{nom}"><path d="{SVG[nom]}"></path></g>\n'
    for nom in ('profils', 'apparence', 'confidentialite', 'performances',
                'navigateur', 'demarrage', 'telechargements', 'accessibilite',
                'systeme', 'reinitialiser', 'extensions', 'langues', 'recherche', 'apropos')).replace(
                    '"><path', '" fill="none" style="stroke:var(--iron-icon-fill-color,currentcolor)" '
                    f'stroke-width="{TRAIT}" stroke-linecap="round" stroke-linejoin="round"><path')

EDITS = [
    (MENU, '<cr-icon icon="cr:info"></cr-icon>',
     '<cr-icon icon="bluelium:apropos"></cr-icon>'),
    (ICONS,
     "const iconsets = div.querySelectorAll('cr-iconset');\n",
     '// Bluelium : icônes redessinées du menu (specs/icons_spec.py).\n'
     "const bluelium = document.createElement('div');\n"
     'bluelium.innerHTML = getTrustedHTML`\n'
     '<cr-iconset name="bluelium" size="24">\n  <svg>\n    <defs>\n'
     + JEU +
     '    </defs>\n  </svg>\n</cr-iconset>\n`;\n'
     'div.append(...bluelium.children);\n\n'
     "const iconsets = div.querySelectorAll('cr-iconset');\n"),
] + [
    (MENU, f'<cr-icon icon="settings:{ancien}"></cr-icon>',
     f'<cr-icon icon="bluelium:{nouveau}"></cr-icon>')
    for ancien, nouveau in (
        ('person', 'profils'), ('style', 'apparence'),
        ('security', 'confidentialite'), ('speed', 'performances'),
        ('web-asset', 'navigateur'), ('power-settings-new', 'demarrage'),
        ('download', 'telechargements'), ('accessibility', 'accessibilite'),
        ('build', 'systeme'), ('restart-alt', 'reinitialiser'),
        ('chrome-extension', 'extensions'), ('translate', 'langues'))
] + [
    # Deux entrées « Moteur de recherche », selon settingsRefresh2026Enabled_.
    (MENU,
     '    ${' + test + 'this.settingsRefresh2026Enabled_ ? html`\n'
     '      <a role="menuitem" id="search" href="/search" class="cr-nav-menu-item">\n'
     '        <cr-icon icon="settings:search"></cr-icon>\n',
     '    ${' + test + 'this.settingsRefresh2026Enabled_ ? html`\n'
     '      <a role="menuitem" id="search" href="/search" class="cr-nav-menu-item">\n'
     '        <cr-icon icon="bluelium:recherche"></cr-icon>\n')
    for test in ('!', '')
]
