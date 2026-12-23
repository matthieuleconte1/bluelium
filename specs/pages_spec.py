"""Bluelium : cartes et curseurs des pages internes aux règles unifiées.

- Cartes (Paramètres et autres pages internes) : rayon 16 (Chromium : 8).
- Curseur : poignée en pilule blanche 26 × 18 avec une ombre fine (au lieu
  d'un petit rond de couleur), piste de 6 px aux bouts arrondis.
"""

E = 'ui/webui/resources/cr_elements/'
C = E + 'cr_slider/cr_slider.css'

NEW_FILES = {}

EDITS = [
    # Piste de 6 au lieu de 2 : même centre (17 px).
    (C, '  position: relative;\n  top: 16px;\n', '  position: relative;\n  top: 14px;\n'),
    (
        C,
        '#markers,\n#bar {\n  top: -2px;\n}\n',
        '#markers {\n  top: -4px;\n}\n\n#bar {\n  top: -6px;\n}\n',
    ),
    (C, '#knobAndLabel {\n  top: -1px;\n', '#knobAndLabel {\n  top: -3px;\n'),
    (
        E + 'cr_shared_vars.css',
        '  --cr-card-border-radius: 8px;\n',
        '  --cr-card-border-radius: 16px;  /* Bluelium : surfaces à 16 */\n',
    ),
    (
        E + 'cr_slider/cr_slider.css',
        '  border-top-style: solid;\n'
        '  border-top-width: 2px;\n'
        '}\n',
        '  border-top-style: solid;\n'
        '  border-top-width: 6px;  /* Bluelium : piste de 6 */\n'
        '  border-radius: 3px;\n'
        '}\n',
    ),
    (
        E + 'cr_slider/cr_slider.css',
        '#knob {\n'
        '  background-color: rgb(var(--cr-slider-knob-color-rgb));\n'
        '  border-radius: 50%;\n'
        '  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, .4);\n'
        '  height: 10px;\n'
        '  outline: none;\n'
        '  position: relative;\n'
        '  transform: translate(-50%, -50%);\n'
        '  width: 10px;\n'
        '}\n',
        '/* Bluelium : poignée en pilule blanche, ombre fine. */\n'
        '#knob {\n'
        '  background-color: #fff !important;\n'
        '  border-radius: 9px;\n'
        '  box-shadow: 0 1px 3px rgba(0, 0, 0, .28), 0 0 0 .5px rgba(0, 0, 0, .12);\n'
        '  height: 18px;\n'
        '  outline: none;\n'
        '  position: relative;\n'
        '  transform: translate(-50%, -50%);\n'
        '  transition: width 200ms cubic-bezier(.16, 1, .3, 1);\n'
        '  width: 26px;\n'
        '}\n'
        '\n'
        ':host(:active) #knob {\n'
        '  width: 30px;\n'
        '}\n',
    ),
]
