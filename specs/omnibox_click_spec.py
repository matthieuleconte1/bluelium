"""Bluelium : animation au clic dans la barre d'adresse qui suit le point cliqué.

Au clic (ou appui tactile) dans la barre d'adresse, un capteur d'événements
enregistre la coordonnée exacte du clic (y compris sur le champ texte
OmniboxViewViews). À la prise de focus :

1. Une onde lumineuse radiale (`BlueliumClickRippleView`, calque léger masqué
   dès la fin de l'animation pour coût zéro au repos) rayonne depuis le point
   exact du clic à l'intérieur des coins arrondis de la barre (360 ms,
   `EASE_OUT`).
2. La barre effectue un léger rebond tactile (260 ms) ancré sur l'abscisse du
   clic (ou centré si le focus vient du clavier, ⌘L), pendant que le fond
   passe en fondu vers la couleur active.

Pas d'animation en mode fenêtre pop-up ni quand le système demande moins de
mouvement. Ne gêne pas la barre de progression de chargement Helium
(`LocationBarProgressView`).
"""

NEW_FILES = {}

H = 'chrome/browser/ui/views/location_bar/location_bar_view.h'
C = 'chrome/browser/ui/views/location_bar/location_bar_view.cc'

EDITS = [
    (H,
     '#include "base/scoped_observation.h"\n',
     '#include "base/scoped_observation.h"\n'
     '#include "base/time/time.h"\n'),
    (H,
     '#include "ui/gfx/geometry/rect.h"\n',
     '#include "ui/gfx/geometry/point_f.h"\n'
     '#include "ui/gfx/geometry/rect.h"\n'),
    (H,
     'class BrowserWindowInterface;\n',
     'class BlueliumClickRippleView;\n'
     'class BlueliumClickTracker;\n'
     'class BrowserWindowInterface;\n'),
    (H,
     '  void OnOmniboxFocused();\n',
     '  void OnOmniboxFocused();\n'
     '  // Bluelium : mémorise la position du clic pour ancrer l\'animation.\n'
     '  void RecordBlueliumClick(const gfx::PointF& point);\n'),
    (H,
     '  // Animation to change whole location bar background color on hover.\n'
     '  gfx::SlideAnimation hover_animation_{this};\n',
     '  // Animation to change whole location bar background color on hover.\n'
     '  gfx::SlideAnimation hover_animation_{this};\n\n'
     '  // Bluelium : fondu, onde radiale et rebond ancrés sur le clic.\n'
     '  gfx::SlideAnimation bluelium_focus_animation_{this};\n'
     '  std::unique_ptr<BlueliumClickTracker> bluelium_click_tracker_;\n'
     '  raw_ptr<BlueliumClickRippleView> bluelium_ripple_view_ = nullptr;\n'
     '  gfx::PointF bluelium_click_point_;\n'
     '  base::TimeTicks bluelium_click_time_;\n'),
    (C,
     '#include "ui/color/color_id.h"\n',
     '#include <algorithm>\n'
     '#include <cmath>\n'
     '#include <iterator>\n'
     '#include "cc/paint/paint_flags.h"\n'
     '#include "cc/paint/paint_shader.h"\n'
     '#include "third_party/skia/include/core/SkPath.h"\n'
     '#include "third_party/skia/include/core/SkRRect.h"\n'
     '#include "ui/color/color_id.h"\n'
     '#include "ui/compositor/layer_animator.h"\n'
     '#include "ui/events/event.h"\n'
     '#include "ui/events/event_handler.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/canvas.h"\n'
     '#include "ui/gfx/color_utils.h"\n'
     '#include "ui/gfx/geometry/rect_f.h"\n'
     '#include "ui/gfx/geometry/skia_conversions.h"\n'
     '#include "ui/gfx/geometry/transform.h"\n'
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '#include "ui/views/animation/animation_builder.h"\n'),
    (C,
     '// LocationBarView -----------------------------------------------------------\n\n'
     'LocationBarView::LocationBarView(BrowserWindowInterface* browser,\n',
     '// Bluelium : capture la position des clics dans la barre et ses enfants.\n'
     'class BlueliumClickTracker : public ui::EventHandler {\n'
     ' public:\n'
     '  explicit BlueliumClickTracker(LocationBarView* owner) : owner_(owner) {}\n'
     '\n'
     '  void OnEvent(ui::Event* event) override {\n'
     '    if (event->type() != ui::EventType::kMousePressed &&\n'
     '        event->type() != ui::EventType::kTouchPressed) {\n'
     '      return;\n'
     '    }\n'
     '    gfx::Point pt = event->AsLocatedEvent()->location();\n'
     '    if (auto* target = static_cast<views::View*>(event->target());\n'
     '        target && target != owner_ && owner_->Contains(target)) {\n'
     '      pt = views::View::ConvertPointToTarget(target, owner_, pt);\n'
     '    }\n'
     '    owner_->RecordBlueliumClick(gfx::PointF(pt));\n'
     '  }\n'
     '\n'
     ' private:\n'
     '  raw_ptr<LocationBarView> owner_;\n'
     '};\n'
     '\n'
     '// Bluelium : onde radiale qui rayonne depuis le point cliqué.\n'
     'class BlueliumClickRippleView : public views::View,\n'
     '                                public views::AnimationDelegateViews {\n'
     '  METADATA_HEADER(BlueliumClickRippleView, views::View)\n'
     '\n'
     ' public:\n'
     '  BlueliumClickRippleView()\n'
     '      : views::AnimationDelegateViews(this), animation_(this) {\n'
     '    SetCanProcessEventsWithinSubtree(false);\n'
     '    SetPaintToLayer();\n'
     '    layer()->SetFillsBoundsOpaquely(false);\n'
     '    SetVisible(false);\n'
     '    GetViewAccessibility().SetIsIgnored(true);\n'
     '  }\n'
     '\n'
     '  void Trigger(const gfx::PointF& origin) {\n'
     '    origin_ = origin;\n'
     '    SetVisible(true);\n'
     '    animation_.SetSlideDuration(base::Milliseconds(360));\n'
     '    animation_.SetTweenType(gfx::Tween::EASE_OUT);\n'
     '    animation_.Reset(0.0);\n'
     '    animation_.Show();\n'
     '    SchedulePaint();\n'
     '  }\n'
     '\n'
     '  void OnPaint(gfx::Canvas* canvas) override {\n'
     '    const double t = animation_.GetCurrentValue();\n'
     '    if (t <= 0.0 || t >= 1.0 || width() <= 0 || height() <= 0) {\n'
     '      return;\n'
     '    }\n'
     '    const auto* cp = GetColorProvider();\n'
     '    if (!cp) {\n'
     '      return;\n'
     '    }\n'
     '    const float w = static_cast<float>(width());\n'
     '    const float h = static_cast<float>(height());\n'
     '    const float dx = std::max(origin_.x(), w - origin_.x());\n'
     '    const float dy = std::max(origin_.y(), h - origin_.y());\n'
     '    const float max_r = std::hypot(dx, dy) + 16.0f;\n'
     '    const float r =\n'
     '        std::max(8.0f, 12.0f + (max_r - 12.0f) * static_cast<float>(t));\n'
     '    const float rise = std::min(1.0f, static_cast<float>(t) / 0.14f);\n'
     '    const float decay = std::pow(1.0f - static_cast<float>(t), 1.55f);\n'
     '    const float peak = 0.22f * rise * decay;\n'
     '    if (peak <= 0.002f) {\n'
     '      return;\n'
     '    }\n'
     '    const SkColor primary = cp->GetColor(ui::kColorSysPrimary);\n'
     '    const SkColor bg = cp->GetColor(kColorOmniboxResultsBackground);\n'
     '    const SkColor wave =\n'
     '        color_utils::GetContrastRatio(primary, bg) >= 2.2f\n'
     '            ? primary\n'
     '            : color_utils::GetColorWithMaxContrast(bg);\n'
     '    const auto with_alpha = [wave](float alpha) {\n'
     '      return SkColor4f::FromColor(SkColorSetA(\n'
     '          wave, static_cast<SkAlpha>(std::clamp(alpha, 0.0f, 1.0f) *\n'
     '                                     SK_AlphaOPAQUE)));\n'
     '    };\n'
     '    const SkColor4f colors[] = {\n'
     '        with_alpha(peak * 0.15f),\n'
     '        with_alpha(peak * 0.45f),\n'
     '        with_alpha(peak),\n'
     '        with_alpha(0.0f),\n'
     '    };\n'
     '    const SkScalar pos[] = {0.0f, 0.55f, 0.84f, 1.0f};\n'
     '\n'
     '    canvas->Save();\n'
     '    const SkScalar corner = LocationBarView::ComputeBorderRadius(size());\n'
     '    canvas->ClipPath(SkPath::RRect(SkRRect::MakeRectXY(\n'
     '                         gfx::RectToSkRect(GetLocalBounds()), corner,\n'
     '                         corner)),\n'
     '                     /*do_anti_alias=*/true);\n'
     '    cc::PaintFlags flags;\n'
     '    flags.setAntiAlias(true);\n'
     '    flags.setStyle(cc::PaintFlags::kFill_Style);\n'
     '    flags.setShader(cc::PaintShader::MakeRadialGradient(\n'
     '        SkPoint::Make(origin_.x(), origin_.y()), r, colors, pos,\n'
     '        std::size(colors), SkTileMode::kClamp));\n'
     '    canvas->DrawRect(GetLocalBounds(), flags);\n'
     '    canvas->Restore();\n'
     '  }\n'
     '\n'
     '  void AnimationProgressed(const gfx::Animation* animation) override {\n'
     '    SchedulePaint();\n'
     '  }\n'
     '  void AnimationEnded(const gfx::Animation* animation) override {\n'
     '    SetVisible(false);\n'
     '  }\n'
     '  void AnimationCanceled(const gfx::Animation* animation) override {\n'
     '    SetVisible(false);\n'
     '  }\n'
     '\n'
     ' private:\n'
     '  gfx::SlideAnimation animation_;\n'
     '  gfx::PointF origin_;\n'
     '};\n'
     '\n'
     'BEGIN_METADATA(BlueliumClickRippleView)\n'
     'END_METADATA\n'
     '\n'
     '// LocationBarView -----------------------------------------------------------\n\n'
     'LocationBarView::LocationBarView(BrowserWindowInterface* browser,\n'),
    (C,
     'LocationBarView::~LocationBarView() {\n',
     'LocationBarView::~LocationBarView() {\n'
     '  if (bluelium_click_tracker_) {\n'
     '    RemovePreTargetHandler(bluelium_click_tracker_.get());\n'
     '  }\n'
     '  bluelium_ripple_view_ = nullptr;\n'),
    (C,
     '  hover_animation_.SetSlideDuration(base::Milliseconds(200));\n\n'
     '  is_initialized_ = true;\n',
     '  hover_animation_.SetSlideDuration(base::Milliseconds(200));\n\n'
     '  if (!is_popup_mode_) {\n'
     '    bluelium_click_tracker_ = std::make_unique<BlueliumClickTracker>(this);\n'
     '    AddPreTargetHandler(bluelium_click_tracker_.get());\n'
     '    bluelium_ripple_view_ =\n'
     '        AddChildView(std::make_unique<BlueliumClickRippleView>());\n'
     '  }\n\n'
     '  is_initialized_ = true;\n'),
    (C,
     '  LayoutSuperclass<View>(this);\n'
     '}\n',
     '  if (bluelium_ripple_view_) {\n'
     '    bluelium_ripple_view_->SetBoundsRect(GetLocalBounds());\n'
     '  }\n\n'
     '  LayoutSuperclass<View>(this);\n'
     '}\n'),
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
     '  // Bluelium : onde radiale et léger rebond ancrés sur le point cliqué.\n'
     '  if (!is_popup_mode_ && layer() &&\n'
     '      gfx::Animation::ShouldRenderRichAnimation() &&\n'
     '      !gfx::Animation::PrefersReducedMotion()) {\n'
     '    bluelium_focus_animation_.SetSlideDuration(base::Milliseconds(200));\n'
     '    bluelium_focus_animation_.SetTweenType(gfx::Tween::EASE_OUT);\n'
     '    bluelium_focus_animation_.Reset(0.0);\n'
     '    bluelium_focus_animation_.Show();\n'
     '    const gfx::RectF bounds(GetLocalBounds());\n'
     '    if (!bounds.IsEmpty()) {\n'
     '      gfx::PointF origin = bounds.CenterPoint();\n'
     '      if (!bluelium_click_time_.is_null() &&\n'
     '          base::TimeTicks::Now() - bluelium_click_time_ <\n'
     '              base::Milliseconds(350)) {\n'
     '        origin.set_x(std::clamp(bluelium_click_point_.x(), 0.0f,\n'
     '                                bounds.width()));\n'
     '        origin.set_y(std::clamp(bluelium_click_point_.y(), 0.0f,\n'
     '                                bounds.height()));\n'
     '      }\n'
     '      if (bluelium_ripple_view_) {\n'
     '        bluelium_ripple_view_->Trigger(origin);\n'
     '      }\n'
     '      const float pivot_x = std::clamp(origin.x(), bounds.width() * 0.15f,\n'
     '                                       bounds.width() * 0.85f);\n'
     '      const float pivot_y = bounds.CenterPoint().y();\n'
     '      const auto grow = [&bounds, pivot_x, pivot_y](float dx, float dy) {\n'
     '        gfx::Transform transform;\n'
     '        transform.Translate(pivot_x, pivot_y);\n'
     '        transform.Scale(1.0f + dx / bounds.width(),\n'
     '                        1.0f + dy / bounds.height());\n'
     '        transform.Translate(-pivot_x, -pivot_y);\n'
     '        return transform;\n'
     '      };\n'
     '      layer()->SetTransform(gfx::Transform());\n'
     '      views::AnimationBuilder()\n'
     '          .SetPreemptionStrategy(ui::LayerAnimator::PreemptionStrategy::\n'
     '                                     IMMEDIATELY_ANIMATE_TO_NEW_TARGET)\n'
     '          .Once()\n'
     '          .SetDuration(base::Milliseconds(95))\n'
     '          .SetTransform(this, grow(9.0f, 3.0f), gfx::Tween::EASE_OUT)\n'
     '          .Then()\n'
     '          .SetDuration(base::Milliseconds(80))\n'
     '          .SetTransform(this, grow(-2.0f, -0.7f), gfx::Tween::EASE_IN_OUT)\n'
     '          .Then()\n'
     '          .SetDuration(base::Milliseconds(85))\n'
     '          .SetTransform(this, gfx::Transform(), gfx::Tween::EASE_OUT);\n'
     '    }\n'
     '  }\n'
     '  RefreshBackground();\n'),
    (C,
     'void LocationBarView::OnOmniboxBlurred() {\n',
     'void LocationBarView::RecordBlueliumClick(const gfx::PointF& point) {\n'
     '  bluelium_click_point_ = point;\n'
     '  bluelium_click_time_ = base::TimeTicks::Now();\n'
     '}\n\n'
     'void LocationBarView::OnOmniboxBlurred() {\n'),
]
