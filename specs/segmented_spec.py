"""Bluelium : sélecteur segmenté unifié dans les pages internes.

Même dessin que les sélecteurs natifs (planche unifiée) : conteneur de 30
teinté à 8 %, sans bord, marge 4, rayon 10 ; segments rayon 6 ; segment choisi
en carte avec une ombre fine et le texte principal (au lieu d'un fond plein à
l'accent avec une coche). L'accent reste réservé aux actions.
"""

D = 'ui/webui/resources/cr_components/customize_color_scheme_mode/'

NEW_FILES = {}

EDITS = [
    (
        D + 'segmented_button.css',
        '  --segmented-button-height: 40px;\n'
        '  --segmented-button-width: 100%;\n'
        '  --segmented-button-padding: 2px;\n'
        '  --segmented-button-radius: 11px;\n'
        '  --segmented-button-child-radius: 8px;\n',
        '  /* Bluelium : sélecteur segmenté unifié. */\n'
        '  --segmented-button-height: 30px;\n'
        '  --segmented-button-width: 100%;\n'
        '  --segmented-button-padding: 4px;\n'
        '  --segmented-button-radius: 10px;\n'
        '  --segmented-button-child-radius: 6px;\n',
    ),
    (
        D + 'segmented_button.css',
        'cr-radio-group {\n'
        '  border: 1px var(--color-segmented-button-border,\n'
        '      var(--cr-fallback-color-tonal-outline)) solid;\n',
        'cr-radio-group {\n'
        '  background: color-mix(in srgb, var(--cr-primary-text-color) 8%,\n'
        '      transparent);\n'
        '  border: 0;\n'
        '  --segmented-button-gap: 2px;\n',
    ),
    (
        D + 'segmented_button_option.css',
        ':host([checked]) #button {\n'
        '  background-color: var(--color-segmented-button-checked,\n'
        '      var(--cr-fallback-color-primary));\n'
        '  color: var(--color-segmented-button-foreground-checked,\n'
        '      var(--cr-fallback-color-on-primary));\n'
        '}\n',
        '/* Bluelium : segment choisi en carte, ombre fine, texte principal. */\n'
        ':host([checked]) #button {\n'
        '  background-color: var(--cr-card-background-color,\n'
        '      var(--color-sys-base-container-elevated, #fff));\n'
        '  box-shadow: 0 1px 2px rgba(0, 0, 0, .18), 0 0 0 .5px rgba(0, 0, 0, .06);\n'
        '  color: var(--cr-primary-text-color);\n'
        '  font-weight: 600;\n'
        '  transition: background-color 200ms ease, box-shadow 200ms ease;\n'
        '}\n',
    ),
    (
        D + 'segmented_button.css',
        '  gap: var(--segmented-button-padding);\n',
        '  gap: var(--segmented-button-gap);  /* Bluelium : 2 px */\n',
    ),
    # Segments de 22 : la hauteur vient du conteneur, texte secondaire au repos.
    (
        D + 'segmented_button_option.css',
        '  padding: 4px 8px;\n',
        '  padding: 0 8px;  /* Bluelium : 22 de haut */\n',
    ),
    (
        D + 'segmented_button_option.css',
        '  color: var(--color-segmented-button-foreground-unchecked,\n'
        '      var(--cr-fallback-color-on-surface-subtle));\n'
        '  container-type: inline-size;\n',
        '  color: var(--cr-secondary-text-color);  /* Bluelium */\n'
        '  container-type: inline-size;\n',
    ),
    (
        D + 'segmented_button_option.css',
        ':host([checked]) #checkmark {\n'
        '  display: block;\n',
        ':host([checked]) #checkmark {\n'
        '  display: none;  /* Bluelium : pas de coche */\n',
    ),
    (
        D + 'segmented_button_option.css',
        ':host([checked]) #prefixIcon,\n'
        '#checkmark {\n',
        '/* Bluelium : icône de préfixe gardée sur le segment choisi. */\n'
        '#checkmark {\n',
    ),
    (
        D + 'segmented_button_option.css',
        '#button ::slotted(.cr-icon) {\n'
        '  --cr-icon-color: var(--color-segmented-button-foreground-unchecked,\n'
        '      var(--cr-fallback-color-on-surface-subtle));\n',
        '#button ::slotted(.cr-icon) {\n'
        '  --cr-icon-color: currentColor;  /* Bluelium : icône du texte */\n',
    ),
]
