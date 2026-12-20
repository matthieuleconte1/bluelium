"""Bluelium : cartes et curseurs des pages internes aux règles unifiées.

- Cartes (Paramètres et autres pages internes) : rayon 14 (Chromium : 8).
- Curseur : poignée en pilule blanche 26 × 18 avec une ombre fine (au lieu
  d'un petit rond de couleur), piste de 4 px aux bouts arrondis.
"""

E = 'ui/webui/resources/cr_elements/'

NEW_FILES = {}

EDITS = [
    (
        E + 'cr_shared_vars.css',
        '  --cr-card-border-radius: 8px;\n',
        '  --cr-card-border-radius: 14px;  /* Bluelium : surfaces à 14 */\n',
    ),
    (
        E + 'cr_slider/cr_slider.css',
        '  border-top-style: solid;\n'
        '  border-top-width: 2px;\n'
        '}\n',
        '  border-top-style: solid;\n'
        '  border-top-width: 4px;  /* Bluelium : piste de 4 */\n'
        '  border-radius: 2px;\n'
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
        '  transition: width 200ms cubic-bezier(.34, 1.56, .64, 1);\n'
        '  width: 26px;\n'
        '}\n'
        '\n'
        ':host(:active) #knob {\n'
        '  width: 32px;\n'
        '}\n',
    ),
]
