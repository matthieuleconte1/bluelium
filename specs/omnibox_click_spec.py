"""Bluelium : animation rapide au clic dans la barre d'adresse.

Chromium passe d'un coup à l'aspect « champ actif ». Au focus, la barre fait
un rebond léger (choisi par Matthieu le 10 déc.) : elle grossit de quelques
pixels puis revient avec un petit ressort (270 ms, transformation du calque
que la barre a déjà), pendant que le fond passe en fondu de la couleur de
survol à celle du champ actif. Pas d'animation en mode fenêtre pop-up ni
quand le système demande moins de mouvement.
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
     '  // Bluelium : fondu du fond au moment du focus (avec le rebond).\n'
     '  gfx::SlideAnimation bluelium_focus_animation_{this};\n'),
    (C,
     '#include "ui/color/color_id.h"\n',
     '#include "ui/color/color_id.h"\n'
     '#include "ui/compositor/layer_animator.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/rect_f.h"\n'
     '#include "ui/gfx/geometry/transform.h"\n'
     '#include "ui/views/animation/animation_builder.h"\n'),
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
     '  // Bluelium : rebond léger et fondu du fond à la prise de focus.\n'
     '  if (!is_popup_mode_ && layer() &&\n'
     '      gfx::Animation::ShouldRenderRichAnimation() &&\n'
     '      !gfx::Animation::PrefersReducedMotion()) {\n'
     '    bluelium_focus_animation_.SetSlideDuration(base::Milliseconds(200));\n'
     '    bluelium_focus_animation_.SetTweenType(gfx::Tween::EASE_OUT);\n'
     '    bluelium_focus_animation_.Reset(0.0);\n'
     '    bluelium_focus_animation_.Show();\n'
     '    const gfx::RectF bounds(GetLocalBounds());\n'
     '    if (!bounds.IsEmpty()) {\n'
     '      // Agrandit la barre de dx × dy DIP autour de son centre.\n'
     '      const auto grow = [&bounds](float dx, float dy) {\n'
     '        gfx::Transform transform;\n'
     '        transform.Translate(bounds.CenterPoint().x(),\n'
     '                            bounds.CenterPoint().y());\n'
     '        transform.Scale(1.0f + dx / bounds.width(),\n'
     '                        1.0f + dy / bounds.height());\n'
     '        transform.Translate(-bounds.CenterPoint().x(),\n'
     '                            -bounds.CenterPoint().y());\n'
     '        return transform;\n'
     '      };\n'
     '      layer()->SetTransform(gfx::Transform());\n'
     '      views::AnimationBuilder()\n'
     '          .SetPreemptionStrategy(ui::LayerAnimator::PreemptionStrategy::\n'
     '                                     IMMEDIATELY_ANIMATE_TO_NEW_TARGET)\n'
     '          .Once()\n'
     '          .SetDuration(base::Milliseconds(100))\n'
     '          .SetTransform(this, grow(14.0f, 4.0f), gfx::Tween::EASE_OUT)\n'
     '          .Then()\n'
     '          .SetDuration(base::Milliseconds(80))\n'
     '          .SetTransform(this, grow(-3.0f, -1.0f), gfx::Tween::EASE_IN_OUT)\n'
     '          .Then()\n'
     '          .SetDuration(base::Milliseconds(90))\n'
     '          .SetTransform(this, gfx::Transform(), gfx::Tween::EASE_OUT);\n'
     '    }\n'
     '  }\n'
     '  RefreshBackground();\n'),
]
