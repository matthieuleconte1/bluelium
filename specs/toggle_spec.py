"""Bluelium : interrupteur unifié, fin et plat, à bascule élastique.

Même interrupteur dans les fenêtres natives (views::ToggleButton) et les pages
internes (cr-toggle) : piste 36 × 20, bouton blanc de 16 sans ombre ni bord,
toujours de la même taille (Chromium faisait grossir un petit rond).

Animation (planche « Animations et vibrations ») :
- bascule en 500 ms sur une courbe à léger rebond (cubic-bezier .34 1.56 .64 1) ;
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
        'constexpr double kThumbTravelStretch = 4.0;\n',
    ),
    (
        TB,
        '#include "ui/gfx/geometry/rect_conversions.h"\n',
        '#include "ui/gfx/geometry/cubic_bezier.h"\n'
        '#include "ui/gfx/geometry/rect_conversions.h"\n',
    ),
    (
        TB,
        '#include <memory>\n',
        '#include <algorithm>\n'
        '#include <cmath>\n'
        '#include <memory>\n'
        '#include <numbers>\n',
    ),
    # Bouton plat : jamais d'ombre.
    (
        TB,
        '  explicit ThumbView(bool has_shadow) : has_shadow_(has_shadow) {\n',
        '  // Bluelium : bouton plat, sans ombre.\n'
        '  explicit ThumbView(bool has_shadow) : has_shadow_(false) {\n',
    ),
    # Bouton blanc dans les deux états (activé).
    (
        TB,
        '  ui::ColorVariant GetThumbColor(bool is_on) const {\n'
        '    if (is_on) {\n',
        '  ui::ColorVariant GetThumbColor(bool is_on) const {\n'
        '    // Bluelium : bouton blanc, allumé comme éteint.\n'
        '    if (GetEnabled() && !(is_on ? thumb_on_color_ : thumb_off_color_)) {\n'
        '      return ui::ColorVariant(SK_ColorWHITE);\n'
        '    }\n'
        '    if (is_on) {\n',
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
        '  // Bluelium : bascule élastique, la courbe est appliquée dans\n'
        '  // GetThumbBounds().\n'
        '  slide_animation_.SetSlideDuration(base::Milliseconds(500));\n'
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
        '  // Bluelium : position sur une courbe à léger rebond, étirement pendant\n'
        '  // le trajet et allongement à l\'appui, toujours vers l\'intérieur.\n'
        '  static const gfx::CubicBezier kSpring(0.34, 1.56, 0.64, 1.0);\n'
        '  gfx::Rect track(GetTrackBounds());\n'
        '  track.Inset(gfx::Insets(-GetThumbInset(GetIsOn())));\n'
        '  const int diameter = track.height();\n'
        '  const double value = slide_animation_.GetCurrentValue();\n'
        '  double position = value;\n'
        '  double stretch = 0;\n'
        '  if (slide_animation_.is_animating()) {\n'
        '    position = slide_animation_.IsShowing()\n'
        '                   ? kSpring.Solve(value)\n'
        '                   : 1.0 - kSpring.Solve(1.0 - value);\n'
        '    // La pilule de l\'appui traverse la piste, puis redevient un rond.\n'
        '    const double progress =\n'
        '        slide_animation_.IsShowing() ? value : 1.0 - value;\n'
        '    stretch =\n'
        '        kThumbPressedStretch * std::cos(std::numbers::pi / 2 * progress) +\n'
        '        kThumbTravelStretch * std::sin(std::numbers::pi * progress);\n'
        '  } else if (GetState() == STATE_PRESSED) {\n'
        '    stretch = kThumbPressedStretch;\n'
        '  }\n'
        '  const double travel = track.width() - diameter;\n'
        '  const double clamped = std::clamp(position, 0.0, 1.0);\n'
        '  const int x = static_cast<int>(std::round(\n'
        '      track.x() + position * travel - stretch * clamped));\n'
        '  gfx::Rect thumb_bounds(x, track.y(),\n'
        '                         diameter + static_cast<int>(std::round(stretch)),\n'
        '                         diameter);\n'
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
        '  /* Bluelium : interrupteur fin et plat, bouton blanc de 16. */\n'
        '  --cr-toggle-bar-border: none;\n'
        '  --cr-toggle-bar-width: 36px;\n'
        '  --cr-toggle-knob-diameter: 16px;\n'
        '  --bluelium-toggle-knob-width: 16px;\n'
        '  --cr-toggle-checked-button-color: #fff;\n'
        '  --cr-toggle-unchecked-button-color: #fff;\n',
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
        '      2px + 0.5 * var(--bluelium-toggle-knob-width));\n',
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
