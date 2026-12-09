"""Bluelium : animation rapide au clic dans la barre d'adresse.

Chromium passe d'un coup à l'aspect « champ actif ». Au focus, le fond passe en
fondu (240 ms, sortie douce) de la couleur de survol à celle du champ actif,
et un anneau à la couleur d'accent apparaît sur le bord puis s'efface.
Rien n'est animé en mode fenêtre pop-up.
"""

NEW_FILES = {}

H = 'chrome/browser/ui/views/location_bar/location_bar_view.h'
C = 'chrome/browser/ui/views/location_bar/location_bar_view.cc'

EDITS = [
    (H,
     '  // Animation to change whole location bar background color on hover.\n'
     '  gfx::SlideAnimation hover_animation_{this};\n',
     '  // Animation to change whole location bar background color on hover.\n'
     '  gfx::SlideAnimation hover_animation_{this};\n\n'
     '  // Bluelium : fondu et anneau d\'accent au moment du focus.\n'
     '  gfx::SlideAnimation bluelium_focus_animation_{this};\n'),
    (C,
     '#include "ui/color/color_id.h"\n',
     '#include "ui/color/color_id.h"\n'
     '#include "cc/paint/paint_flags.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'),
    (C,
     '  SkColor border_color = SK_ColorTRANSPARENT;\n'
     '  if (high_contrast) {\n',
     '  // Bluelium : au clic, fondu rapide vers l\'aspect du champ actif.\n'
     '  if (is_caret_visible && bluelium_focus_animation_.is_animating()) {\n'
     '    background_color_ = gfx::Tween::ColorValueBetween(\n'
     '        bluelium_focus_animation_.GetCurrentValue(), hovered,\n'
     '        background_color_);\n'
     '  }\n\n'
     '  SkColor border_color = SK_ColorTRANSPARENT;\n'
     '  if (high_contrast) {\n'),
    (C,
     'void LocationBarView::OnPaintBorder(gfx::Canvas* canvas) {\n'
     '  if (!is_popup_mode_) {\n'
     '    return;  // The border is painted by our Background.\n'
     '  }\n',
     'void LocationBarView::OnPaintBorder(gfx::Canvas* canvas) {\n'
     '  if (!is_popup_mode_) {\n'
     '    // Bluelium : anneau d\'accent qui s\'efface après le clic.\n'
     '    if (bluelium_focus_animation_.is_animating()) {\n'
     '      const double value = bluelium_focus_animation_.GetCurrentValue();\n'
     '      const SkColor accent =\n'
     '          GetColorProvider()->GetColor(ui::kColorSysPrimary);\n'
     '      cc::PaintFlags flags;\n'
     '      flags.setAntiAlias(true);\n'
     '      flags.setStyle(cc::PaintFlags::kStroke_Style);\n'
     '      flags.setStrokeWidth(2.0f);\n'
     '      flags.setColor(SkColorSetA(\n'
     '          accent, static_cast<SkAlpha>(150 * (1.0 - value))));\n'
     '      gfx::RectF ring(GetLocalBounds());\n'
     '      ring.Inset(1.0f);\n'
     '      canvas->DrawRoundRect(ring, ComputeBorderRadius(size()) - 1, flags);\n'
     '    }\n'
     '    return;  // The border is painted by our Background.\n'
     '  }\n'),
    (C,
     'void LocationBarView::AnimationProgressed(const gfx::Animation* animation) {\n'
     '  DCHECK_EQ(animation, &hover_animation_);\n'
     '  RefreshBackground();\n'
     '}\n\n'
     'void LocationBarView::AnimationEnded(const gfx::Animation* animation) {\n'
     '  DCHECK_EQ(animation, &hover_animation_);\n'
     '  AnimationProgressed(animation);\n'
     '}\n\n'
     'void LocationBarView::AnimationCanceled(const gfx::Animation* animation) {\n'
     '  DCHECK_EQ(animation, &hover_animation_);\n'
     '  AnimationProgressed(animation);\n'
     '}\n',
     'void LocationBarView::AnimationProgressed(const gfx::Animation* animation) {\n'
     '  if (animation == &bluelium_focus_animation_) {\n'
     '    RefreshBackground();\n'
     '    SchedulePaint();\n'
     '    return;\n'
     '  }\n'
     '  DCHECK_EQ(animation, &hover_animation_);\n'
     '  RefreshBackground();\n'
     '}\n\n'
     'void LocationBarView::AnimationEnded(const gfx::Animation* animation) {\n'
     '  AnimationProgressed(animation);\n'
     '}\n\n'
     'void LocationBarView::AnimationCanceled(const gfx::Animation* animation) {\n'
     '  AnimationProgressed(animation);\n'
     '}\n'),
    (C,
     '  // Only show hover animation in unfocused steady state.  Since focusing\n'
     '  // the omnibox is intentional, snapping is better than transitioning here.\n'
     '  hover_animation_.Reset();\n'
     '  RefreshBackground();\n',
     '  // Only show hover animation in unfocused steady state.  Since focusing\n'
     '  // the omnibox is intentional, snapping is better than transitioning here.\n'
     '  hover_animation_.Reset();\n'
     '  // Bluelium : petite animation de prise de focus (240 ms).\n'
     '  if (!is_popup_mode_ && gfx::Animation::ShouldRenderRichAnimation()) {\n'
     '    bluelium_focus_animation_.SetSlideDuration(base::Milliseconds(240));\n'
     '    bluelium_focus_animation_.SetTweenType(gfx::Tween::EASE_OUT);\n'
     '    bluelium_focus_animation_.Reset(0.0);\n'
     '    bluelium_focus_animation_.Show();\n'
     '  }\n'
     '  RefreshBackground();\n'),
]
