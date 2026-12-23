"""Bluelium : interrupteur unifié, fin et plat.

Même interrupteur dans les fenêtres natives (views::ToggleButton) et les pages
internes (cr-toggle) : piste 36 × 20, bouton de 16 sans ombre ni bord,
toujours de la même taille (Chromium faisait grossir un petit rond).

Animation (planche « Animations et vibrations ») :
- bascule en 420 ms, sans rebond, sur les mêmes étapes des deux côtés ;
- appui : le rond s'allonge en pilule de 24 px vers l'intérieur de la piste,
  comme sur macOS ;
- la pilule (jusqu'à 26 px) traverse la piste, puis redevient un rond. Sa
  hauteur ne change jamais.
« Réduire les animations » : pages internes sans animation ; fenêtres natives
avec la durée réduite par Chromium.
"""

TB = 'ui/views/controls/button/toggle_button.cc'
CT = 'ui/webui/resources/cr_elements/cr_toggle/cr_toggle.css'

NEW_FILES = {}

EDITS = [
    # --- Fenêtres natives ---------------------------------------------------
    (
        TB,
        'constexpr gfx::Size kTrackSize = gfx::Size(26, 16);\n'
        'constexpr int kThumbInset = -4;\n'
        'constexpr int kThumbInsetSelected = -2;\n'
        'constexpr int kThumbPressedOutset = 1;\n',
        '// Bluelium : piste 36 × 20, bouton de 16 dans les deux états.\n'
        'constexpr gfx::Size kTrackSize = gfx::Size(36, 20);\n'
        'constexpr int kThumbInset = -2;\n'
        'constexpr int kThumbInsetSelected = -2;\n'
        '// Bluelium : allongement du bouton à l\'appui et étirement en trajet.\n'
        'constexpr int kThumbPressedStretch = 8;\n'
        'constexpr double kThumbTravelStretch = 10;\n',
    ),
    (
        TB,
        '#include "ui/gfx/geometry/rect_conversions.h"\n',
        '#include "ui/gfx/animation/tween.h"\n'
        '#include "ui/gfx/geometry/rect_conversions.h"\n',
    ),
    (
        TB,
        '#include <memory>\n',
        '#include <cmath>\n'
        '#include <memory>\n',
    ),
    # Bouton plat : jamais d'ombre.
    (
        TB,
        '  explicit ThumbView(bool has_shadow) : has_shadow_(has_shadow) {\n',
        '  // Bluelium : bouton plat, sans ombre.\n'
        '  explicit ThumbView(bool has_shadow) : has_shadow_(false) {\n',
    ),
    # Couleurs : piste éteinte à 26 % du texte sur le cadre, bouton blanc.
    # Allumé, le bouton prend la couleur posée sur l'accent (sombre quand
    # l'accent est clair). Les pages internes lisent les mêmes jetons ; en
    # Nuit, kColorSysWhite et kColorSysSurface5 suivent la palette rouge.
    (
        'ui/color/material_ui_color_mixer.cc',
        '  mixer[kColorToggleButtonThumbOff] = {kColorSysOutline};\n',
        '  mixer[kColorToggleButtonThumbOff] = {kColorSysWhite};  // Bluelium\n',
    ),
    (
        'ui/color/material_ui_color_mixer.cc',
        '  mixer[kColorToggleButtonTrackOff] = {kColorSysSurfaceVariant};\n',
        '  // Bluelium : 26 % du texte sur le cadre.\n'
        '  mixer[kColorToggleButtonTrackOff] =\n'
        '      AlphaBlend(kColorSysOnSurface, kColorSysSurface5, SkAlpha{0x42});\n',
    ),
    # Piste plate, sans contour quand elle est éteinte.
    (
        TB,
        '  if (!GetIsOn() && inner_border_enabled_) {\n',
        '  // Bluelium : contour gardé seulement si l\'interrupteur est désactivé.\n'
        '  if (!GetIsOn() && inner_border_enabled_ && !GetEnabled()) {\n',
    ),
    (
        TB,
        '    if (is_hovered_ && is_on_) {\n',
        '    // Bluelium : pas de teinte au survol, sauf couleur choisie par l\'appelant.\n'
        '    if (is_hovered_ && is_on_ && thumb_on_color_) {\n',
    ),
    # Capsule au lieu d'un cercle (le bouton s'étire).
    (
        TB,
        '    canvas->DrawCircle(thumb_bounds.CenterPoint(), thumb_bounds.height() / 2.f,\n'
        '                       thumb_flags);\n',
        '    canvas->DrawRoundRect(thumb_bounds, thumb_bounds.height() / 2.f,\n'
        '                          thumb_flags);\n',
    ),
    (
        TB,
        '  slide_animation_.SetSlideDuration(base::Milliseconds(80));\n'
        '  slide_animation_.SetTweenType(gfx::Tween::LINEAR);\n',
        '  // Bluelium : les étapes sont dans GetThumbBounds().\n'
        '  slide_animation_.SetSlideDuration(base::Milliseconds(420));\n'
        '  slide_animation_.SetTweenType(gfx::Tween::LINEAR);\n',
    ),
    (
        TB,
        'gfx::Rect ToggleButton::GetThumbBounds() const {\n'
        '  gfx::Rect thumb_bounds(GetTrackBounds());\n'
        '  thumb_bounds.Inset(gfx::Insets(-GetThumbInset(GetIsOn())));\n'
        '  thumb_bounds.set_x(thumb_bounds.x() +\n'
        '                     slide_animation_.GetCurrentValue() *\n'
        '                         (thumb_bounds.width() - thumb_bounds.height()));\n'
        '  // The thumb is a circle, so the width should match the height.\n'
        '  thumb_bounds.set_width(thumb_bounds.height());\n'
        '  thumb_bounds.Inset(thumb_view_->GetShadowOutsets());\n'
        '  if (GetState() == STATE_PRESSED) {\n'
        '    thumb_bounds.Outset(kThumbPressedOutset);\n'
        '  }\n'
        '  return thumb_bounds;\n'
        '}\n',
        'gfx::Rect ToggleButton::GetThumbBounds() const {\n'
        '  // Bluelium : le bouton s\'allonge à l\'appui, traverse en pilule, puis\n'
        '  // redevient rond. Mêmes étapes que cr_toggle.css (0, 45 et 100 %).\n'
        '  gfx::Rect track(GetTrackBounds());\n'
        '  track.Inset(gfx::Insets(-GetThumbInset(GetIsOn())));\n'
        '  const int diameter = track.height();\n'
        '  const double travel = track.width() - diameter;\n'
        '  // Distance au bord de départ, et largeur en plus du rond.\n'
        '  double from_start = GetIsOn() ? travel : 0;\n'
        '  double stretch = 0;\n'
        '  bool to_on = true;\n'
        '  if (slide_animation_.is_animating()) {\n'
        '    to_on = slide_animation_.IsShowing();\n'
        '    const double value = slide_animation_.GetCurrentValue();\n'
        '    const double progress = to_on ? value : 1.0 - value;\n'
        '    constexpr double kMiddle = 0.45;\n'
        '    const bool first = progress < kMiddle;\n'
        '    const double step = gfx::Tween::CalculateValue(\n'
        '        gfx::Tween::EASE_OUT,\n'
        '        first ? progress / kMiddle : (progress - kMiddle) / (1 - kMiddle));\n'
        '    from_start = first ? gfx::Tween::DoubleValueBetween(step, 0, 4)\n'
        '                       : gfx::Tween::DoubleValueBetween(step, 4, travel);\n'
        '    stretch = first ? gfx::Tween::DoubleValueBetween(\n'
        '                          step, kThumbPressedStretch, kThumbTravelStretch)\n'
        '                    : gfx::Tween::DoubleValueBetween(\n'
        '                          step, kThumbTravelStretch, 0);\n'
        '  } else if (GetState() == STATE_PRESSED) {\n'
        '    // Toujours vers l\'intérieur de la piste.\n'
        '    stretch = kThumbPressedStretch;\n'
        '    from_start = GetIsOn() ? travel - stretch : 0;\n'
        '  }\n'
        '  const int width = diameter + static_cast<int>(std::round(stretch));\n'
        '  const int offset = static_cast<int>(std::round(from_start));\n'
        '  gfx::Rect thumb_bounds(\n'
        '      to_on ? track.x() + offset : track.right() - offset - width, track.y(),\n'
        '      width, diameter);\n'
        '  thumb_bounds.Inset(thumb_view_->GetShadowOutsets());\n'
        '  return thumb_bounds;\n'
        '}\n',
    ),
    # --- Pages internes (cr-toggle) -----------------------------------------
    (
        CT,
        '  --cr-toggle-bar-border: 1px solid var(--cr-toggle-bar-border-color);\n'
        '  --cr-toggle-bar-width: 26px;\n'
        '  --cr-toggle-knob-diameter: 8px;\n',
        '  /* Bluelium : interrupteur fin et plat, bouton de 16. */\n'
        '  --cr-toggle-bar-border: none;\n'
        '  --cr-toggle-bar-width: 36px;\n'
        '  --cr-toggle-knob-diameter: 16px;\n'
        '  --bluelium-toggle-knob-width: 16px;\n'
        '  --bluelium-toggle-knob-inset: 2px;\n',
    ),
    (
        CT,
        ':host(:active) {\n'
        '  --cr-toggle-knob-diameter: 10px;\n'
        '}\n'
        '\n'
        ':host([checked]) {\n'
        '  --cr-toggle-bar-border-color: var(--cr-toggle-checked-bar-color);\n'
        '  --cr-toggle-knob-diameter: 12px;\n'
        '}\n'
        '\n'
        ':host([checked]:active) {\n'
        '  --cr-toggle-knob-diameter: 14px;\n'
        '}\n',
        '/* Bluelium : à l\'appui, le bouton s\'allonge vers l\'intérieur. */\n'
        ':host(:active) {\n'
        '  --bluelium-toggle-knob-width: 24px;\n'
        '}\n'
        '\n'
        ':host([checked]) {\n'
        '  --cr-toggle-bar-border-color: var(--cr-toggle-checked-bar-color);\n'
        '}\n',
    ),
    (
        CT,
        '  height: 16px;\n'
        '  left: 3px;\n',
        '  height: 20px;\n'
        '  left: 3px;\n',
    ),
    (
        CT,
        '  transition: background-color linear 80ms;\n'
        '  width: var(--cr-toggle-bar-width);\n',
        '  transition: background-color ease 300ms;\n'
        '  width: var(--cr-toggle-bar-width);\n',
    ),
    (
        CT,
        '  --cr-toggle-knob-center-edge-distance_: 8px;\n',
        '  --cr-toggle-knob-center-edge-distance_: calc(\n'
        '      var(--bluelium-toggle-knob-inset) +\n'
        '      0.5 * var(--bluelium-toggle-knob-width));\n',
    ),
    (
        CT,
        '  transform: translate(var(--cr-toggle-knob-position-start_), -50%);\n'
        '  transition: transform linear 80ms, background-color linear 80ms,\n'
        '      width linear 80ms, height linear 80ms;\n'
        '  width: var(--cr-toggle-knob-diameter);\n',
        '  transform: translate(var(--cr-toggle-knob-position-start_), -50%);\n'
        '  /* Bluelium : rond au repos, pilule à l\'appui et en trajet. */\n'
        '  border-radius: 8px;\n'
        '  transition: transform 160ms ease-out, width 160ms ease-out;\n'
        '  animation: bluelium-toggle-off 420ms ease-out;\n'
        '  width: var(--bluelium-toggle-knob-width);\n',
    ),
    (
        CT,
        ':host([checked]) #knob {\n'
        '  background-color: var(--cr-toggle-checked-button-color);\n'
        '  transform: translate(var(--cr-toggle-knob-position-end_), -50%);\n'
        '}\n',
        ':host([checked]) #knob {\n'
        '  background-color: var(--cr-toggle-checked-button-color);\n'
        '  transform: translate(var(--cr-toggle-knob-position-end_), -50%);\n'
        '  animation-name: bluelium-toggle-on;\n'
        '}\n'
        '\n'
        '/* Bluelium : la pilule traverse la piste, puis redevient un rond. */\n'
        '@keyframes bluelium-toggle-on {\n'
        '  0% {\n'
        '    transform: translate(\n'
        '        calc(var(--cr-toggle-knob-position-center_) - 4px *\n'
        '            var(--cr-toggle-knob-direction_)), -50%);\n'
        '    width: 24px;\n'
        '  }\n'
        '  45% {\n'
        '    transform: translate(\n'
        '        calc(var(--cr-toggle-knob-position-center_) + 1px *\n'
        '            var(--cr-toggle-knob-direction_)), -50%);\n'
        '    width: 26px;\n'
        '  }\n'
        '}\n'
        '\n'
        '@keyframes bluelium-toggle-off {\n'
        '  0% {\n'
        '    transform: translate(\n'
        '        calc(var(--cr-toggle-knob-position-center_) + 4px *\n'
        '            var(--cr-toggle-knob-direction_)), -50%);\n'
        '    width: 24px;\n'
        '  }\n'
        '  45% {\n'
        '    transform: translate(\n'
        '        calc(var(--cr-toggle-knob-position-center_) - 1px *\n'
        '            var(--cr-toggle-knob-direction_)), -50%);\n'
        '    width: 26px;\n'
        '  }\n'
        '}\n'
        '\n'
        '/* Pas d\'étirement au premier affichage de la page. */\n'
        ':host(:not([bluelium-toggled])) #knob {\n'
        '  animation: none;\n'
        '}\n'
        '\n'
        '@media (prefers-reduced-motion: reduce) {\n'
        '  #knob,\n'
        '  #bar {\n'
        '    animation: none !important;\n'
        '    transition: none !important;\n'
        '  }\n'
        '}\n',
    ),
    (
        CT,
        ':host([checked]:active) #knob,\n'
        ':host([checked]:hover) #knob {\n'
        '  --cr-toggle-checked-button-color:\n'
        '      var(--color-toggle-button-thumb-on-hover,\n'
        '          var(--cr-fallback-color-primary-container));\n'
        '}\n'
        '\n'
        ':host(:hover) #knob::before {\n',
        '/* Bluelium : plat, pas de halo ni de teinte au survol. */\n'
        ':host(:hover) #knob::before {\n'
        '  display: none;\n',
    ),
    (
        CT,
        '#ink {\n'
        '  --paper-ripple-opacity: 1;\n',
        '#ink {\n'
        '  display: none;  /* Bluelium : pas d\'onde */\n'
        '  --paper-ripple-opacity: 1;\n',
    ),
    # L'étirement ne joue qu'après un vrai changement (pas au chargement).
    (
        'ui/webui/resources/cr_elements/cr_toggle/cr_toggle.ts',
        '    this.checked = !this.checked;\n',
        '    this.checked = !this.checked;\n'
        '    this.setAttribute(\'bluelium-toggled\', \'\');  // Bluelium\n',
    ),
]
