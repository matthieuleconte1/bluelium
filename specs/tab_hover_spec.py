"""Bluelium : survol plus lisible des onglets inactifs.

Le fond de survol (teinte de l'onglet à 50 %) se voyait à peine et le titre
restait atténué. Le fond passe à 72 % (toujours en fondu, animation de survol
de Chromium) et le titre se rapproche de la couleur pleine. Les couleurs du
titre sont des références : le verre et la couleur de page gardent leurs
propres réglages.

Après page_color_contrast_spec.py.
"""

NEW_FILES = {}

MIXERS = 'chrome/browser/ui/color/chrome_color_mixers.cc'

EDITS = [
    (MIXERS,
     '    const SkColor hovered = boxes ? prism->tab\n'
     '        : SkColorSetA(prism->tab, 0x80);\n',
     '    const SkColor hovered = boxes ? prism->tab\n'
     '        : SkColorSetA(prism->tab, 0xb8);\n'),
    (MIXERS,
     '    p[kColorTabBackgroundInactiveHoverFrameInactive] = {hovered};\n',
     '    p[kColorTabBackgroundInactiveHoverFrameInactive] = {hovered};\n'
     '    // Bluelium : titre survolé entre l\'atténué et le plein.\n'
     '    p[kColorTabForegroundInactiveHoverFrameActive] = {\n'
     '        ui::AlphaBlend(kColorTabForegroundActiveFrameActive,\n'
     '                       kColorTabForegroundInactiveFrameActive,\n'
     '                       SkAlpha{0xb3})};\n'
     '    p[kColorTabForegroundInactiveHoverFrameInactive] = {\n'
     '        ui::AlphaBlend(kColorTabForegroundActiveFrameInactive,\n'
     '                       kColorTabForegroundInactiveFrameInactive,\n'
     '                       SkAlpha{0xb3})};\n'),
]
