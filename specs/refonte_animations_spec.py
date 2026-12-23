"""Bluelium : animations de la refonte, courbe cubic-bezier(.16, 1, .3, 1).

Onglets (320, fermeture 280, soulevés de 4 %), menus, liste d'adresses et
première ouverture de la fenêtre.

S'applique après finitions.
"""

NEW_FILES = {
  'ui/views/animation/bluelium_entrance.cc': (
     '#include "ui/views/animation/bluelium_entrance.h"\n'
     '\n'
     '#include <memory>\n'
     '#include <utility>\n'
     '\n'
     '#include "base/functional/bind.h"\n'
     '#include "base/memory/raw_ptr.h"\n'
     '#include "base/scoped_observation.h"\n'
     '#include "base/task/sequenced_task_runner.h"\n'
     '#include "build/build_config.h"\n'
     '#include "ui/compositor/layer.h"\n'
     '#include "ui/gfx/animation/animation_delegate.h"\n'
     '#include "ui/gfx/animation/bluelium_motion.h"\n'
     '#include "ui/gfx/animation/linear_animation.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/point.h"\n'
     '#include "ui/gfx/geometry/rect.h"\n'
     '#include "ui/gfx/geometry/transform.h"\n'
     '#include "ui/gfx/geometry/transform_util.h"\n'
     '#include "ui/views/animation/animation_builder.h"\n'
     '#include "ui/views/controls/label.h"\n'
     '#include "ui/views/view.h"\n'
     '#include "ui/views/view_tracker.h"\n'
     '#include "ui/views/view_utils.h"\n'
     '#include "ui/views/widget/widget.h"\n'
     '#include "ui/views/widget/widget_observer.h"\n'
     '\n'
     'namespace views {\n'
     '\n'
     'namespace {\n'
     '\n'
     'constexpr auto kCurve = gfx::Tween::ACCEL_0_100_DECEL_80;\n'
     '\n'
     "// Remet la vue au repos, une fois sortie de l'animateur de son calque.\n"
     'void Settle(std::unique_ptr<ViewTracker> tracker, bool added_layer) {\n'
     '  View* const view = tracker->view();\n'
     '  if (!view || !view->layer()) {\n'
     '    return;\n'
     '  }\n'
     '  if (added_layer) {\n'
     '    view->DestroyLayer();\n'
     '    return;\n'
     '  }\n'
     '  view->layer()->SetOpacity(1.f);\n'
     '  view->layer()->SetTransform(gfx::Transform());\n'
     '  view->layer()->SetClipRect(gfx::Rect());\n'
     '}\n'
     '\n'
     'base::OnceClosure SettleLater(View* view, bool added_layer) {\n'
     '  return base::BindOnce(\n'
     '      [](scoped_refptr<base::SequencedTaskRunner> runner,\n'
     '         std::unique_ptr<ViewTracker> tracker, bool added_layer) {\n'
     '        runner->PostTask(FROM_HERE, base::BindOnce(&Settle, std::move(tracker),\n'
     '                                                   added_layer));\n'
     '      },\n'
     '      base::SequencedTaskRunner::GetCurrentDefault(),\n'
     '      std::make_unique<ViewTracker>(view), added_layer);\n'
     '}\n'
     '\n'
     '// Vrai si un calque a été ajouté.\n'
     'bool EnsureLayer(View* view) {\n'
     '  BlueliumAllowText(view);\n'
     '  if (view->layer()) {\n'
     '    return false;\n'
     '  }\n'
     '  view->SetPaintToLayer();\n'
     '  view->layer()->SetFillsBoundsOpaquely(false);\n'
     '  return true;\n'
     '}\n'
     '\n'
     '#if BUILDFLAG(IS_MAC)\n'
     '// Fondu de la fenêtre entière, ombre comprise. Se détruit à la fin.\n'
     'class WindowFade : public gfx::AnimationDelegate, public WidgetObserver {\n'
     ' public:\n'
     '  WindowFade(Widget* widget, base::TimeDelta duration)\n'
     '      : widget_(widget), animation_(duration, 60, this) {\n'
     '    observation_.Observe(widget);\n'
     '    widget_->SetOpacity(0.f);\n'
     '    animation_.Start();\n'
     '  }\n'
     '\n'
     '  // gfx::AnimationDelegate:\n'
     '  void AnimationProgressed(const gfx::Animation* animation) override {\n'
     '    widget_->SetOpacity(static_cast<float>(\n'
     '        gfx::Tween::CalculateValue(kCurve, animation->GetCurrentValue())));\n'
     '  }\n'
     '  void AnimationEnded(const gfx::Animation* animation) override {\n'
     '    widget_->SetOpacity(1.f);\n'
     '    Finish();\n'
     '  }\n'
     '\n'
     '  // WidgetObserver:\n'
     '  void OnWidgetDestroying(Widget* widget) override { Finish(); }\n'
     '\n'
     ' private:\n'
     '  ~WindowFade() override = default;\n'
     '\n'
     '  void Finish() {\n'
     '    observation_.Reset();\n'
     '    widget_ = nullptr;\n'
     '    animation_.set_delegate(nullptr);\n'
     '    base::SequencedTaskRunner::GetCurrentDefault()->DeleteSoon(FROM_HERE, this);\n'
     '  }\n'
     '\n'
     '  friend class base::DeleteHelper<WindowFade>;\n'
     '\n'
     '  raw_ptr<Widget> widget_;\n'
     '  gfx::LinearAnimation animation_;\n'
     '  base::ScopedObservation<Widget, WidgetObserver> observation_{this};\n'
     '};\n'
     '#endif\n'
     '\n'
     '}  // namespace\n'
     '\n'
     'void BlueliumAllowText(View* view) {\n'
     '  if (auto* const label = AsViewClass<Label>(view)) {\n'
     '    label->SetSkipSubpixelRenderingOpacityCheck(true);\n'
     '  }\n'
     '  for (View* const child : view->children()) {\n'
     '    BlueliumAllowText(child);\n'
     '  }\n'
     '}\n'
     '\n'
     'void BlueliumEnter(View* view,\n'
     '                   base::TimeDelta delay,\n'
     '                   base::TimeDelta duration,\n'
     '                   const gfx::Transform& from) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  const bool added_layer = EnsureLayer(view);\n'
     '  view->layer()->SetOpacity(0.f);\n'
     '  view->layer()->SetTransform(from);\n'
     '  AnimationBuilder()\n'
     '      .OnEnded(SettleLater(view, added_layer))\n'
     '      .OnAborted(SettleLater(view, added_layer))\n'
     '      .Once()\n'
     '      .At(delay)\n'
     '      .SetDuration(duration)\n'
     '      .SetOpacity(view, 1.f, kCurve)\n'
     '      .SetTransform(view, gfx::Transform(), kCurve);\n'
     '}\n'
     '\n'
     'void BlueliumReveal(View* view,\n'
     '                    base::TimeDelta delay,\n'
     '                    base::TimeDelta duration,\n'
     '                    const gfx::Rect& from) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  const bool added_layer = EnsureLayer(view);\n'
     '  view->layer()->SetOpacity(0.f);\n'
     '  view->layer()->SetClipRect(from);\n'
     '  AnimationBuilder()\n'
     '      .OnEnded(SettleLater(view, added_layer))\n'
     '      .OnAborted(SettleLater(view, added_layer))\n'
     '      .Once()\n'
     '      .At(delay)\n'
     '      .SetDuration(duration)\n'
     '      .SetOpacity(view, 1.f, kCurve)\n'
     '      .SetClipRect(view, view->GetLocalBounds(), kCurve);\n'
     '}\n'
     '\n'
     'void BlueliumEnterWidget(Widget* widget,\n'
     '                         base::TimeDelta duration,\n'
     '                         float scale,\n'
     '                         const gfx::Point& pivot) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '#if BUILDFLAG(IS_MAC)\n'
     '  new WindowFade(widget, duration);\n'
     '#else\n'
     '  if (View* const contents = widget->GetContentsView()) {\n'
     '    BlueliumEnter(contents, base::TimeDelta(), duration,\n'
     '                  gfx::GetScaleTransform(pivot, scale));\n'
     '  }\n'
     '#endif\n'
     '}\n'
     '\n'
     '}  // namespace views\n'),
  'ui/views/animation/bluelium_entrance.h': (
     '// Bluelium : apparitions de la refonte, à la courbe cubic-bezier(.16, 1, .3, 1).\n'
     '#ifndef UI_VIEWS_ANIMATION_BLUELIUM_ENTRANCE_H_\n'
     '#define UI_VIEWS_ANIMATION_BLUELIUM_ENTRANCE_H_\n'
     '\n'
     '#include "base/time/time.h"\n'
     '#include "ui/views/views_export.h"\n'
     '\n'
     'namespace gfx {\n'
     'class Point;\n'
     'class Rect;\n'
     'class Transform;\n'
     '}  // namespace gfx\n'
     '\n'
     'namespace views {\n'
     '\n'
     'class View;\n'
     'class Widget;\n'
     '\n'
     "// Les textes de `view` se dessinent sur un calque transparent, le temps d'une\n"
     '// animation.\n'
     'VIEWS_EXPORT void BlueliumAllowText(View* view);\n'
     '\n'
     '// `view` apparaît en venant de `from`. Sans effet si les animations sont\n'
     "// réduites. Le calque ajouté pour l'animation est retiré à la fin.\n"
     'VIEWS_EXPORT void BlueliumEnter(View* view,\n'
     '                                base::TimeDelta delay,\n'
     '                                base::TimeDelta duration,\n'
     '                                const gfx::Transform& from);\n'
     '\n'
     '// `view` se découvre depuis `from`, dans ses coordonnées.\n'
     'VIEWS_EXPORT void BlueliumReveal(View* view,\n'
     '                                 base::TimeDelta delay,\n'
     '                                 base::TimeDelta duration,\n'
     '                                 const gfx::Rect& from);\n'
     '\n'
     '// À appeler juste avant de montrer `widget` : il apparaît en grandissant de\n'
     "// `scale` à 1 autour de `pivot`. Sur macOS l'ombre appartient au système, la\n"
     "// fenêtre apparaît donc d'un bloc, sans changer de taille.\n"
     'VIEWS_EXPORT void BlueliumEnterWidget(Widget* widget,\n'
     '                                      base::TimeDelta duration,\n'
     '                                      float scale,\n'
     '                                      const gfx::Point& pivot);\n'
     '\n'
     '}  // namespace views\n'
     '\n'
     '#endif  // UI_VIEWS_ANIMATION_BLUELIUM_ENTRANCE_H_\n'),
}

EDITS = [
  ('chrome/browser/ui/tabs/tab_menu_model.cc',
     '#include "chrome/browser/ui/ui_features.h"\n'
     '#include "chrome/browser/ui/web_applications/app_browser_controller.h"\n',
     '#include "chrome/browser/ui/ui_features.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_controls.h"\n'
     '#include "chrome/browser/ui/web_applications/app_browser_controller.h"\n'),
  ('chrome/browser/ui/tabs/tab_menu_model.cc',
     '  AddItem(TabStripModel::CommandToggleTabMuted,\n'
     '          l10n_util::GetPluralStringFUTF16(\n'
     '              will_mute_tab ? IDS_TAB_CXMENU_SOUND_MUTE_TAB\n'
     '                            : IDS_TAB_CXMENU_SOUND_UNMUTE_TAB,\n'
     '              num_tabs));\n'
     '\n',
     '  AddItem(TabStripModel::CommandToggleTabMuted,\n'
     "          // Bluelium : Helium n'a pas traduit ces deux libellés.\n"
     '          glyphe::Text(\n'
     '              will_mute_tab\n'
     '                  ? (num_tabs == 1 ? u"Couper le son de l’onglet"\n'
     '                                   : u"Couper le son des onglets")\n'
     '                  : (num_tabs == 1 ? u"Réactiver le son de l’onglet"\n'
     '                                   : u"Réactiver le son des onglets"),\n'
     '              l10n_util::GetPluralStringFUTF16(\n'
     '                  will_mute_tab ? IDS_TAB_CXMENU_SOUND_MUTE_TAB\n'
     '                                : IDS_TAB_CXMENU_SOUND_UNMUTE_TAB,\n'
     '                  num_tabs)));\n'
     '\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '#include <algorithm>\n'
     '#include <memory>\n',
     '#include <algorithm>\n'
     '#include <cmath>\n'
     '#include <memory>\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '#include "ui/views/accessibility/view_accessibility_utils.h"\n'
     '#include "ui/views/animation/compositor_animation_runner.h"\n',
     '#include "ui/views/accessibility/view_accessibility_utils.h"\n'
     '#include "ui/views/animation/bluelium_entrance.h"\n'
     '#include "ui/views/animation/compositor_animation_runner.h"\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '\n'
     '  // Only set |restore_focus_on_activation_| when it is not set so that restore\n',
     '\n'
     '  // Bluelium : la première apparition de la fenêtre est animée.\n'
     '  const bool first_show = !restore_focus_on_activation_.has_value();\n'
     '\n'
     '  // Only set |restore_focus_on_activation_| when it is not set so that restore\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '  auto weak_ptr = weak_ptr_factory_.GetWeakPtr();\n'
     '  browser_widget_->Show();\n',
     '  auto weak_ptr = weak_ptr_factory_.GetWeakPtr();\n'
     '  if (first_show && GetIsNormalType()) {\n'
     '    AnimateOpening();\n'
     '  }\n'
     '  browser_widget_->Show();\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '  }\n'
     '#endif  // !BUILDFLAG(IS_CHROMEOS)\n'
     '}\n',
     '  }\n'
     '#endif  // !BUILDFLAG(IS_CHROMEOS)\n'
     '}\n'
     '\n'
     "// Bluelium : la barre se pose du centre vers les bords, et le champ d'adresse\n"
     "// s'ouvre depuis son milieu.\n"
     'void BrowserView::AnimateOpening() {\n'
     '  if (!toolbar_ || !gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  // Les vues doivent avoir leur place avant de partir de leur centre.\n'
     '  DeprecatedLayoutImmediately();\n'
     '  gfx::Transform down;\n'
     '  down.Translate(0, 8);\n'
     '  LocationBarView* const field = GetLocationBarView();\n'
     '  for (views::View* const item : toolbar_->children()) {\n'
     '    if (!item->GetVisible() || item->size().IsEmpty() || item->Contains(field)) {\n'
     '      continue;\n'
     '    }\n'
     '    const float away =\n'
     '        std::abs(item->bounds().CenterPoint().x() /\n'
     '                     static_cast<float>(std::max(1, toolbar_->width())) -\n'
     '                 .5f);\n'
     '    views::BlueliumEnter(item, base::Milliseconds(200 + 38 * 13 * away),\n'
     '                         base::Milliseconds(380), down);\n'
     '  }\n'
     '  if (field && field->GetVisible() && field->width() > 0) {\n'
     '    views::BlueliumReveal(\n'
     '        field, base::Milliseconds(160), base::Milliseconds(620),\n'
     '        gfx::Rect(field->width() / 2, 0, 1, field->height()));\n'
     '  }\n'
     '}\n'),
  ('chrome/browser/ui/views/frame/browser_view.h',
     '  bool GetIsNormalType() const;\n'
     '\n',
     '  bool GetIsNormalType() const;\n'
     '\n'
     '  // Bluelium : animation de la première ouverture de la fenêtre.\n'
     '  void AnimateOpening();\n'
     '\n'),
  ('chrome/browser/ui/views/omnibox/omnibox_popup_view_views.cc',
     '#include "ui/compositor/closure_animation_observer.h"\n'
     '#include "ui/compositor/layer.h"\n',
     '#include "ui/compositor/closure_animation_observer.h"\n'
     '#include "ui/gfx/animation/bluelium_motion.h"\n'
     '#include "ui/gfx/geometry/transform.h"\n'
     '#include "ui/views/animation/bluelium_entrance.h"\n'
     '#include "ui/compositor/layer.h"\n'),
  ('chrome/browser/ui/views/omnibox/omnibox_popup_view_views.cc',
     '    GetLayer()->SetOpacity(1.0);\n'
     '  }\n'
     '\n',
     '    GetLayer()->SetOpacity(1.0);\n'
     '\n'
     '    // Bluelium : la liste se déroule depuis le champ en 320 ms.\n'
     '    if (gfx::BlueliumMotionEnabled()) {\n'
     '      const gfx::Size size = GetLayer()->size();\n'
     '      GetLayer()->SetClipRect(gfx::Rect(size.width(), std::min(56, size.height())));\n'
     '      ui::ScopedLayerAnimationSettings settings(GetLayer()->GetAnimator());\n'
     '      settings.SetTweenType(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '      settings.SetTransitionDuration(base::Milliseconds(320));\n'
     '      settings.AddObserver(new ui::ClosureAnimationObserver(\n'
     '          base::BindOnce(&PopupWidget::ClearClip, AsWeakPtr())));\n'
     '      // Un peu plus haut que la liste : elle peut grandir en se remplissant.\n'
     '      GetLayer()->SetClipRect(gfx::Rect(size.width(), size.height() + 80));\n'
     '    }\n'
     '  }\n'
     '\n'
     '  void ClearClip() { GetLayer()->SetClipRect(gfx::Rect()); }\n'
     '\n'),
  ('chrome/browser/ui/views/omnibox/omnibox_popup_view_views.cc',
     '    widget_->ShowAnimated();\n'
     '\n',
     '    widget_->ShowAnimated();\n'
     "    // Bluelium : les lignes suivent, l'une après l'autre.\n"
     '    int entering = 0;\n'
     '    for (views::View* const row : children()) {\n'
     '      if (row->GetVisible() && entering < 10) {\n'
     '        gfx::Transform up;\n'
     '        up.Translate(0, -6);\n'
     '        views::BlueliumEnter(row, base::Milliseconds(50 + 24 * entering++),\n'
     '                             base::Milliseconds(240), up);\n'
     '      }\n'
     '    }\n'
     '\n'),
  ('chrome/browser/ui/views/page_action/page_action_view.cc',
     'bool PageActionView::ShouldShowLabel() const {\n'
     '  return text_only_ && IconLabelBubbleView::ShouldShowLabel();\n'
     '}\n',
     'bool PageActionView::ShouldShowLabel() const {\n'
     '  // Bluelium : la traduction nomme la langue affichée.\n'
     '  return (text_only_ || type_ == PageActionIconType::kTranslate) &&\n'
     '         IconLabelBubbleView::ShouldShowLabel();\n'
     '}\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     '#include "ui/gfx/geometry/vector2d.h"\n'
     '#include "ui/views/controls/scroll_view.h"\n',
     '#include "ui/gfx/geometry/vector2d.h"\n'
     '#include "ui/gfx/geometry/transform_util.h"\n'
     '#include "ui/views/controls/scroll_view.h"\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     '    const gfx::Animation* animation) {\n'
     '  CHECK_EQ(animation, &drag_start_animation_);\n'
     '  UpdateDraggingViewTransforms(views::View::ConvertPointFromScreen(\n',
     '    const gfx::Animation* animation) {\n'
     '  CHECK(animation == &drag_start_animation_ || animation == &lift_animation_);\n'
     '  UpdateDraggingViewTransforms(views::View::ConvertPointFromScreen(\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     'void DraggedTabsContainer::AnimationEnded(const gfx::Animation* animation) {\n'
     '  CHECK_EQ(animation, &drag_start_animation_);\n',
     'void DraggedTabsContainer::AnimationEnded(const gfx::Animation* animation) {\n'
     '  if (animation == &lift_animation_) {\n'
     '    return;\n'
     '  }\n'
     '  CHECK_EQ(animation, &drag_start_animation_);\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     '  InitializeDragStartAnimation(controller);\n'
     '  // Invalidate layout so the target layout recalculates now that\n',
     '  InitializeDragStartAnimation(controller);\n'
     '  lift_animation_.SetTweenType(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '  lift_animation_.SetSlideDuration(\n'
     '      gfx::Animation::RichAnimationDuration(base::Milliseconds(160)));\n'
     '  lift_animation_.Show();\n'
     '  // Invalidate layout so the target layout recalculates now that\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     '  drag_start_animation_.Reset(0.0);\n'
     '  dragging_views_bounds_ = gfx::Rect();\n',
     '  drag_start_animation_.Reset(0.0);\n'
     '  lift_animation_.Reset(0.0);\n'
     '  dragging_views_bounds_ = gfx::Rect();\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.cc',
     '                      position.y() - dragged_view->y());\n'
     '\n',
     '                      position.y() - dragged_view->y());\n'
     '  const float lift = 1.f + .04f * lift_animation_.GetCurrentValue();\n'
     '  const gfx::Rect local = dragged_view->GetLocalBounds();\n'
     '  transform.PreConcat(gfx::GetScaleTransform(local.CenterPoint(), lift));\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/dragged_tabs_container.h',
     '\n'
     '  DragAxes drag_axes_;\n',
     '\n'
     '  // Bluelium : les onglets tirés grandissent de 4 % en 160 ms.\n'
     '  gfx::SlideAnimation lift_animation_{this};\n'
     '\n'
     '  DragAxes drag_axes_;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_collection_animating_layout_manager.cc',
     '  animation_.SetSlideDuration(\n'
     '      gfx::Animation::RichAnimationDuration(base::Milliseconds(200)));\n'
     '  animation_.SetTweenType(gfx::Tween::EASE_IN_OUT);\n'
     '}\n',
     '  animation_.SetSlideDuration(\n'
     '      gfx::Animation::RichAnimationDuration(base::Milliseconds(320)));\n'
     '  // Bluelium : courbe de la refonte.\n'
     '  animation_.SetTweenType(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '}\n'),
  ('chrome/browser/ui/views/tabs/common/tab_collection_animating_layout_manager.cc',
     '    animation_.SetSlideDuration(\n'
     '        gfx::Animation::RichAnimationDuration(base::Milliseconds(200)));\n'
     '    animation_.Show();\n',
     '    animation_.SetSlideDuration(\n'
     '        gfx::Animation::RichAnimationDuration(base::Milliseconds(320)));\n'
     '    animation_.Show();\n'),
  ('chrome/browser/ui/views/tabs/tab.cc',
     '    if (showing_alert_indicator_) {\n'
     '      title_left = alert_indicator_right + kIndicatorPadding;\n'
     '    } else if (showing_icon_) {\n',
     '    if (showing_alert_indicator_) {\n'
     '      title_left = alert_indicator_right + 5;  // Bluelium\n'
     '    } else if (showing_icon_) {\n'),
  ('chrome/browser/ui/views/tabs/tab_container.cc',
     '    std::unique_ptr<gfx::AnimationDelegate> delegate) {\n'
     '  bounds_animator_.SetAnimationDuration(\n'
     '      gfx::Animation::RichAnimationDuration(base::Milliseconds(200)));\n'
     '  bounds_animator_.AnimateViewTo(view, target, std::move(delegate));\n',
     '    std::unique_ptr<gfx::AnimationDelegate> delegate) {\n'
     "  // Bluelium : un onglet s'ouvre et se range en 320 ms, se ferme en 280.\n"
     '  const Tab* const closing_tab = views::AsViewClass<Tab>(view);\n'
     '  bounds_animator_.set_tween_type(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '  bounds_animator_.SetAnimationDuration(gfx::Animation::RichAnimationDuration(\n'
     '      base::Milliseconds(closing_tab && closing_tab->closing() ? 280 : 320)));\n'
     '  bounds_animator_.AnimateViewTo(view, target, std::move(delegate));\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '#include "ui/gfx/scoped_canvas.h"\n'
     '\n',
     '#include "ui/gfx/scoped_canvas.h"\n'
     '#include "third_party/skia/include/core/SkRRect.h"\n'
     '#include "ui/gfx/geometry/transform.h"\n'
     '#include "ui/gfx/shadow_value.h"\n'
     '#include "ui/gfx/skia_paint_util.h"\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '#include "ui/compositor/layer.h"\n'
     '#include "ui/gfx/animation/tween.h"\n',
     '#include "ui/compositor/layer.h"\n'
     '#include "ui/compositor/paint_recorder.h"\n'
     '#include "ui/compositor/transform_recorder.h"\n'
     '#include "ui/gfx/animation/animation_delegate.h"\n'
     '#include "ui/gfx/animation/slide_animation.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '                                     public views::BoundsAnimatorObserver,\n'
     '                                     public views::ViewTargeterDelegate {\n'
     '  METADATA_HEADER(TabDragContextImpl, TabDragContext)\n',
     '                                     public views::BoundsAnimatorObserver,\n'
     '                                     public views::ViewTargeterDelegate,\n'
     '                                     public gfx::AnimationDelegate {\n'
     '  METADATA_HEADER(TabDragContextImpl, TabDragContext)\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '    bounds_animator_.AddObserver(this);\n'
     '  }\n',
     '    bounds_animator_.AddObserver(this);\n'
     "    // Bluelium : l'onglet lâché se pose en 300 ms.\n"
     '    bounds_animator_.SetAnimationDuration(\n'
     '        gfx::Animation::RichAnimationDuration(base::Milliseconds(300)));\n'
     '    bounds_animator_.set_tween_type(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '    lift_.SetTweenType(gfx::Tween::ACCEL_0_100_DECEL_80);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '    tab_strip_->SchedulePaint();\n'
     '  }\n',
     '    tab_strip_->SchedulePaint();\n'
     "    // Bluelium : l'onglet pris se soulève.\n"
     '    lift_.SetSlideDuration(\n'
     '        gfx::Animation::RichAnimationDuration(base::Milliseconds(160)));\n'
     '    lift_.Show();\n'
     '  }\n'
     '\n'
     '  // gfx::AnimationDelegate :\n'
     '  void AnimationProgressed(const gfx::Animation* animation) override {\n'
     '    SchedulePaint();\n'
     '  }\n'
     '  void AnimationEnded(const gfx::Animation* animation) override {\n'
     '    SchedulePaint();\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '      }\n'
     '    }\n'
     '\n'
     "    // Animate the dragged views to their ideal positions. We'll hand them back\n",
     '      }\n'
     '    }\n'
     '\n'
     '    lift_.SetSlideDuration(\n'
     '        gfx::Animation::RichAnimationDuration(base::Milliseconds(300)));\n'
     '    lift_.Hide();\n'
     '\n'
     "    // Animate the dragged views to their ideal positions. We'll hand them back\n"),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '    for (const ZOrderableTabContainerElement& child : orderable_children) {\n'
     '      child.view()->Paint(paint_info);\n'
     '    }\n'
     '  }\n',
     '    for (const ZOrderableTabContainerElement& child : orderable_children) {\n'
     '      PaintLifted(child.view(), paint_info);\n'
     '    }\n'
     '  }\n'
     '\n'
     '  // Bluelium : peint `view` agrandie de 4 % au plus, avec son ombre.\n'
     '  void PaintLifted(views::View* view, const views::PaintInfo& paint_info) {\n'
     '    const float lift = lift_.GetCurrentValue();\n'
     '    if (lift <= 0.f || !views::IsViewClass<Tab>(view)) {\n'
     '      view->Paint(paint_info);\n'
     '      return;\n'
     '    }\n'
     '    const float scale = 1.f + .04f * lift;\n'
     '    const gfx::RectF bounds(view->GetMirroredBounds());\n'
     '    {\n'
     '      ui::PaintRecorder recorder(paint_info.context(),\n'
     '                                 paint_info.paint_recording_size(),\n'
     '                                 paint_info.paint_recording_scale_x(),\n'
     '                                 paint_info.paint_recording_scale_y(), nullptr);\n'
     '      gfx::RectF shape = gfx::SkRectToRectF(\n'
     '          views::AsViewClass<Tab>(view)\n'
     '              ->tab_style_views()\n'
     '              ->GetPath(TabStyle::PathType::kActiveTab, 1.f, {})\n'
     '              .getBounds());\n'
     '      views::View::ConvertRectToTarget(view, this, &shape);\n'
     '      shape.Outset(shape.height() * (scale - 1.f) / 2.f);\n'
     "      // L'ombre seule : la forme elle-même reste hors du tracé.\n"
     '      gfx::ScopedCanvas scoped_canvas(recorder.canvas());\n'
     '      recorder.canvas()->ClipPath(\n'
     '          SkPath::RRect(SkRRect::MakeRectXY(gfx::RectFToSkRect(shape), 10, 10)),\n'
     '          /*do_anti_alias=*/true, SkClipOp::kDifference);\n'
     '      cc::PaintFlags flags;\n'
     '      flags.setAntiAlias(true);\n'
     '      flags.setColor(SK_ColorBLACK);\n'
     '      flags.setLooper(gfx::CreateShadowDrawLooper({gfx::ShadowValue(\n'
     '          gfx::Vector2d(0, 2), 7,\n'
     '          SkColorSetARGB(static_cast<U8CPU>(71 * lift), 5, 8, 30))}));\n'
     '      recorder.canvas()->DrawRoundRect(shape, 10.f, flags);\n'
     '    }\n'
     '    const gfx::PointF center(\n'
     '        bounds.CenterPoint().x() * paint_info.paint_recording_scale_x(),\n'
     '        bounds.CenterPoint().y() * paint_info.paint_recording_scale_y());\n'
     '    gfx::Transform transform;\n'
     '    transform.Translate(center.x(), center.y());\n'
     '    transform.Scale(scale, scale);\n'
     '    transform.Translate(-center.x(), -center.y());\n'
     '    ui::TransformRecorder recorder(paint_info.context());\n'
     '    recorder.Transform(transform);\n'
     '    view->Paint(paint_info);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/tab_strip.cc',
     '  views::BoundsAnimator bounds_animator_;\n'
     '\n',
     '  views::BoundsAnimator bounds_animator_;\n'
     '\n'
     '  // Bluelium : soulèvement des onglets tirés, de 0 à 1.\n'
     '  gfx::SlideAnimation lift_{this};\n'
     '\n'),
  ('ui/gfx/animation/tween.cc',
     '    case ACCEL_0_100_DECEL_80: {\n'
     '      static const gfx::CubicBezier bezier(0, 1, 0.2, 1);\n'
     '      return bezier.Solve(state);\n',
     '    case ACCEL_0_100_DECEL_80: {\n'
     '      // Bluelium : la courbe de la refonte, cubic-bezier(.16, 1, .3, 1).\n'
     '      static const gfx::CubicBezier bezier(0.16, 1, 0.3, 1);\n'
     '      return bezier.Solve(state);\n'),
  ('ui/views/BUILD.gn',
     '    "animation/animation_builder.h",\n'
     '    "animation/animation_delegate_views.h",\n',
     '    "animation/animation_builder.h",\n'
     '    "animation/bluelium_entrance.h",\n'
     '    "animation/animation_delegate_views.h",\n'),
  ('ui/views/BUILD.gn',
     '    "animation/animation_builder.cc",\n'
     '    "animation/animation_delegate_views.cc",\n',
     '    "animation/animation_builder.cc",\n'
     '    "animation/bluelium_entrance.cc",\n'
     '    "animation/animation_delegate_views.cc",\n'),
  ('ui/views/controls/menu/menu_host.cc',
     '#include "ui/compositor/compositor.h"\n'
     '#include "ui/events/gestures/gesture_recognizer.h"\n',
     '#include "ui/compositor/compositor.h"\n'
     '#include "ui/display/screen.h"\n'
     '#include "ui/events/gestures/gesture_recognizer.h"\n'),
  ('ui/views/controls/menu/menu_host.cc',
     '#include "ui/native_theme/native_theme.h"\n'
     '#include "ui/views/controls/menu/menu_controller.h"\n',
     '#include "ui/native_theme/native_theme.h"\n'
     '#include "ui/views/animation/bluelium_entrance.h"\n'
     '#include "ui/views/controls/menu/menu_controller.h"\n'),
  ('ui/views/controls/menu/menu_host.cc',
     '#endif\n'
     '  ShowInactive();\n',
     '#endif\n'
     '  // Bluelium : un menu grandit de .9 à 1 en 200 ms depuis le pointeur ; ses\n'
     "  // sous-menus s'ouvrent sans attendre.\n"
     '  if (submenu_ && !submenu_->GetMenuItem()->GetParentMenuItem()) {\n'
     '    const gfx::Rect menu = GetWindowBoundsInScreen();\n'
     '    gfx::Point pivot = display::Screen::Get()->GetCursorScreenPoint();\n'
     '    pivot.SetToMax(menu.origin());\n'
     '    pivot.SetToMin(menu.bottom_right());\n'
     '    pivot -= menu.OffsetFromOrigin();\n'
     '    BlueliumEnterWidget(this, base::Milliseconds(200), .9f, pivot);\n'
     '  }\n'
     '  ShowInactive();\n'),
]
