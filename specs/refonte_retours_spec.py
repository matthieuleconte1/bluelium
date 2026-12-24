"""Bluelium : retours sur la v1 de la refonte.

Ouverture de la fenêtre et du nouvel onglet animées (Shimmer), thème connu dès
la première image, favoris dans Shimmer, bouton de l'IA qui se maintient et se
glisse, menu et barre des extensions recentrés, interrupteurs plus fluides,
retours haptiques.

S'applique après refonte_animations, en dernier.
"""

EDITS = [
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '  if (allow_pinning) {\n'
     '    // Pin button should be in between `primary_action_button_` and\n'
     '    // `context_menu_button_`.\n'
     '    int index = 1;\n'
     '    builder.AddChildAt(\n',
     '  if (allow_pinning) {\n'
     "    // Bluelium : l'épingle au bord droit ; le bouton ⋯, invisible au repos,\n"
     "    // s'ouvre à sa gauche et ne laisse plus de vide.\n"
     '    int index = 2;\n'
     '    builder.AddChildAt(\n'),
  ('chrome/browser/ui/views/extensions/extensions_toolbar_desktop.cc',
     '// Bluelium : géométrie de la pastille des extensions (rayon Prism 10 px).\n'
     'constexpr int kBlueliumGroupHorizontalPadding = 4;\n'
     'constexpr float kBlueliumGroupCornerRadius = 10.0f;\n',
     '// Bluelium : géométrie de la pastille des extensions (rayon Prism 10 px).\n'
     'constexpr int kBlueliumGroupHorizontalPadding = 6;\n'
     '// Écart entre deux icônes de la pastille.\n'
     'constexpr int kBlueliumGroupSpacing = 6;\n'
     'constexpr float kBlueliumGroupCornerRadius = 10.0f;\n'),
  ('chrome/browser/ui/views/extensions/extensions_toolbar_desktop.cc',
     '          gfx::Insets::VH(0, kBlueliumGroupHorizontalPadding))\n'
     '      .SetDefault(views::kMarginsKey, gfx::Insets::VH(0, 2));\n'
     '\n',
     '          gfx::Insets::VH(0, kBlueliumGroupHorizontalPadding))\n'
     '      .SetDefault(views::kMarginsKey,\n'
     '                  gfx::Insets::VH(0, kBlueliumGroupSpacing));\n'
     '\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '  // Bluelium : la première apparition de la fenêtre est animée.\n'
     '  const bool first_show = !restore_focus_on_activation_.has_value();\n'
     '\n',
     '  // Bluelium : la première apparition de la fenêtre est animée.\n'
     '  // |restore_focus_on_activation_| ne le dit pas : le premier onglet le règle\n'
     '  // avant Show().\n'
     '  const bool first_show = !std::exchange(bluelium_shown_, true);\n'
     '\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '  auto weak_ptr = weak_ptr_factory_.GetWeakPtr();\n'
     '  if (first_show && GetIsNormalType()) {\n'
     '    AnimateOpening();\n'
     '  }\n',
     '  auto weak_ptr = weak_ptr_factory_.GetWeakPtr();\n'
     '  std::unique_ptr<views::BlueliumOpening> opening;\n'
     '  if (first_show && GetIsNormalType()) {\n'
     '    opening = PrepareOpening();\n'
     '  }\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
     '  browser_widget_->Show();\n'
     '  if (!weak_ptr) {\n'
     '    return;\n'
     '  }\n'
     '\n',
     '  browser_widget_->Show();\n'
     '  if (!weak_ptr) {\n'
     '    return;\n'
     '  }\n'
     '  if (opening) {\n'
     '    views::BlueliumOpening::StartWhenDrawn(std::move(opening),\n'
     '                                           browser_widget_.get());\n'
     '  }\n'
     '\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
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
     '  LocationBarView* const field = GetLocationBarView();\n',
     '\n'
     '// Bluelium : les onglets et la barre se posent du centre vers les bords, et le\n'
     "// champ d'adresse s'ouvre depuis son milieu.\n"
     'std::unique_ptr<views::BlueliumOpening> BrowserView::PrepareOpening() {\n'
     '  if (!toolbar_ || !gfx::BlueliumMotionEnabled()) {\n'
     '    return nullptr;\n'
     '  }\n'
     '  // Les vues doivent avoir leur place avant de partir de leur centre.\n'
     '  DeprecatedLayoutImmediately();\n'
     '  auto opening = std::make_unique<views::BlueliumOpening>();\n'
     '  gfx::Transform down;\n'
     '  down.Translate(0, 8);\n'
     '  const auto delay = [](const views::View* item, const views::View* bar) {\n'
     '    const float away =\n'
     '        std::abs(item->bounds().CenterPoint().x() /\n'
     '                     static_cast<float>(std::max(1, bar->width())) -\n'
     '                 .5f);\n'
     '    return base::Milliseconds(200 + 38 * 13 * away);\n'
     '  };\n'
     '  LocationBarView* const field = GetLocationBarView();\n'),
  ('chrome/browser/ui/views/frame/browser_view.cc',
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
     '}\n',
     '    }\n'
     '    opening->Enter(item, delay(item, toolbar_), base::Milliseconds(380), down);\n'
     '  }\n'
     '  if (TabStripRegionView* const tabs = tab_strip_view()) {\n'
     '    for (views::View* const item : tabs->children()) {\n'
     '      if (item->GetVisible() && !item->size().IsEmpty()) {\n'
     '        opening->Enter(item, delay(item, tabs), base::Milliseconds(380), down);\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '  if (field && field->GetVisible() && field->width() > 0) {\n'
     '    opening->Reveal(field, base::Milliseconds(160), base::Milliseconds(620));\n'
     '  }\n'
     '  return opening;\n'
     '}\n'),
  ('chrome/browser/ui/views/frame/browser_view.h',
     'namespace views {\n'
     'class LabelButton;\n',
     'namespace views {\n'
     'class BlueliumOpening;\n'
     'class LabelButton;\n'),
  ('chrome/browser/ui/views/frame/browser_view.h',
     '\n'
     '  // Bluelium : animation de la première ouverture de la fenêtre.\n'
     '  void AnimateOpening();\n'
     '\n',
     '\n'
     "  // Bluelium : prépare l'animation de la première ouverture de la fenêtre.\n"
     '  std::unique_ptr<views::BlueliumOpening> PrepareOpening();\n'
     '\n'),
  ('chrome/browser/ui/views/frame/browser_view.h',
     '\n'
     '  // This is non-null on Chrome OS only.\n',
     '\n'
     '  // Bluelium : la fenêtre a déjà été affichée une fois.\n'
     '  bool bluelium_shown_ = false;\n'
     '\n'
     '  // This is non-null on Chrome OS only.\n'),
  ('chrome/browser/ui/views/frame/multi_contents_drop_target_view.cc',
     '#include "ui/gfx/text_constants.h"\n'
     '#include "ui/views/animation/flood_fill_ink_drop_ripple.h"\n',
     '#include "ui/gfx/text_constants.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '#include "ui/views/animation/flood_fill_ink_drop_ripple.h"\n'),
  ('chrome/browser/ui/views/frame/multi_contents_drop_target_view.cc',
     '\n'
     '  label_->SetVisible(state != DropTargetState::kNudge);\n',
     '\n'
     "  // Bluelium : l'onglet glissé s'aimante à une moitié de la fenêtre.\n"
     '  if (state != DropTargetState::kNudge && drag_type == DragType::kTab &&\n'
     '      (!GetVisible() || !state_.has_value() ||\n'
     '       *state_ == DropTargetState::kNudge)) {\n'
     '    views::BlueliumHaptic(views::BlueliumHapticKind::kAlignment);\n'
     '  }\n'
     '\n'
     '  label_->SetVisible(state != DropTargetState::kNudge);\n'),
  ('chrome/browser/ui/views/tabs/dragging/dragging_tabs_session.cc',
     '#include "ui/compositor/compositor.h"\n'
     '#include "ui/views/view_utils.h"\n',
     '#include "ui/compositor/compositor.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '#include "ui/views/view_utils.h"\n'),
  ('chrome/browser/ui/views/tabs/dragging/dragging_tabs_session.cc',
     '  split_hover_confirmed_ = true;\n'
     '  target_tab->SetBlueliumSplitHoverHighlight(true);\n',
     '  split_hover_confirmed_ = true;\n'
     '  views::BlueliumHaptic(views::BlueliumHapticKind::kAlignment);\n'
     '  target_tab->SetBlueliumSplitHoverHighlight(true);\n'),
  ('chrome/browser/ui/views/tabs/dragging/dragging_tabs_session.cc',
     '      last_move_attached_context_loc_ = point_in_attached_context.x();\n'
     '    }\n',
     '      last_move_attached_context_loc_ = point_in_attached_context.x();\n'
     '      if (!just_attached) {\n'
     '        // Bluelium : une place franchie, un cran.\n'
     '        views::BlueliumHaptic(views::BlueliumHapticKind::kAlignment);\n'
     '      }\n'
     '    }\n'),
  ('chrome/browser/ui/views/tabs/dragging/tab_drag_controller.cc',
     '#include "ui/gfx/range/range.h"\n'
     '#include "ui/views/drag_utils.h"\n',
     '#include "ui/gfx/range/range.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '#include "ui/views/drag_utils.h"\n'),
  ('chrome/browser/ui/views/tabs/dragging/tab_drag_controller.cc',
     '  if (!target_context) {\n'
     '    return DetachIntoNewBrowserAndRunMoveLoop(point_in_screen);\n',
     '  if (!target_context) {\n'
     "    // Bluelium : l'onglet quitte sa barre.\n"
     '    views::BlueliumHaptic(views::BlueliumHapticKind::kLevelChange);\n'
     '    return DetachIntoNewBrowserAndRunMoveLoop(point_in_screen);\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '#include "ui/gfx/animation/bluelium_motion.h"\n'
     '#include "ui/gfx/scoped_canvas.h"\n',
     '#include "ui/gfx/animation/bluelium_motion.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '#include "ui/gfx/scoped_canvas.h"\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '#include <algorithm>\n'
     '\n',
     '#include <algorithm>\n'
     '#include <cmath>\n'
     '\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     'constexpr int kAssistantCell = 30;\n'
     '}  // namespace\n',
     'constexpr int kAssistantCell = 30;\n'
     '// Bluelium : appui maintenu avant de déplier la pastille, et mouvement à\n'
     '// partir duquel le pointeur choisit.\n'
     'constexpr base::TimeDelta kAssistantHold = base::Milliseconds(180);\n'
     'constexpr int kAssistantSlideThreshold = 4;\n'
     '}  // namespace\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '          GetLayoutConstant(LayoutConstant::kToolbarIconDefaultMargin)));\n'
     '  set_drag_controller(container_.get());\n'
     '  GetViewAccessibility().SetDescription(\n',
     '          GetLayoutConstant(LayoutConstant::kToolbarIconDefaultMargin)));\n'
     '  // Bluelium : glisser sur le bouton IA choisit une IA, il ne le déplace pas.\n'
     '  if (action_id_ != kActionSidePanelShowGlypheAssistant) {\n'
     '    set_drag_controller(container_.get());\n'
     '  }\n'
     '  GetViewAccessibility().SetDescription(\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  anchor_higlight_ = AddAnchorHighlight();\n'
     '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kTrue);\n',
     '  anchor_higlight_ = AddAnchorHighlight();\n'
     '  assistant_collapse_timer_.Stop();  // Bluelium : le panneau prend le relais\n'
     '  if (!assistant_moved_) {\n'
     '    assistant_sliding_ = false;\n'
     '  }\n'
     '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kTrue);\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
     '    return gfx::Size(IsActive() ? toolbar_button_size.width() +\n'
     '                                      3 * kAssistantCell\n'
     '                                : toolbar_button_size.width(),\n'
     '                     toolbar_button_size.height());\n',
     '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
     '    return gfx::Size(AssistantExpanded() ? toolbar_button_size.width() +\n'
     '                                               3 * kAssistantCell\n'
     '                                         : toolbar_button_size.width(),\n'
     '                     toolbar_button_size.height());\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  assistant_pressed_ = AssistantAt(event.x());  // Bluelium\n'
     '  return ToolbarButton::OnMousePressed(event);\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::OnMouseReleased(const ui::MouseEvent& event) {\n'
     '  // Bluelium : clic sur un autre assistant de la pastille.\n',
     '  assistant_pressed_ = AssistantAt(event.x());  // Bluelium\n'
     '  if (action_id_ == kActionSidePanelShowGlypheAssistant &&\n'
     '      event.IsOnlyLeftMouseButton()) {\n'
     '    if (assistant_sliding_) {\n'
     '      SetAssistantSliding(false);\n'
     '    }\n'
     '    assistant_down_x_ = event.x();\n'
     '    assistant_moved_ = false;\n'
     '    assistant_collapse_timer_.Stop();\n'
     '    assistant_hold_timer_.Start(\n'
     '        FROM_HERE, kAssistantHold,\n'
     '        base::BindOnce(&PinnedActionToolbarButton::OnAssistantHold,\n'
     '                       base::Unretained(this)));\n'
     '  }\n'
     '  return ToolbarButton::OnMousePressed(event);\n'
     '}\n'
     '\n'
     'bool PinnedActionToolbarButton::OnMouseDragged(const ui::MouseEvent& event) {\n'
     '  if (action_id_ == kActionSidePanelShowGlypheAssistant &&\n'
     '      event.IsOnlyLeftMouseButton() &&\n'
     '      (assistant_hold_timer_.IsRunning() || assistant_sliding_)) {\n'
     '    if (!assistant_moved_ && std::abs(event.x() - assistant_down_x_) >=\n'
     '                                 kAssistantSlideThreshold) {\n'
     '      assistant_hold_timer_.Stop();\n'
     '      if (!assistant_sliding_) {\n'
     '        SetAssistantSliding(true);\n'
     '      }\n'
     '      assistant_moved_ = true;\n'
     '    }\n'
     '    if (assistant_moved_) {\n'
     '      SlideAssistantTo(event.x());\n'
     '    }\n'
     '    return true;\n'
     '  }\n'
     '  return ToolbarButton::OnMouseDragged(event);\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::OnMouseCaptureLost() {\n'
     '  assistant_hold_timer_.Stop();\n'
     '  if (assistant_sliding_ && !assistant_collapse_timer_.IsRunning()) {\n'
     '    assistant_moved_ = false;\n'
     '    SetAssistantSliding(false);\n'
     '  }\n'
     '  ToolbarButton::OnMouseCaptureLost();\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::OnMouseReleased(const ui::MouseEvent& event) {\n'
     '  // Bluelium : fin du glissement, ou bouton maintenu puis relâché.\n'
     '  assistant_hold_timer_.Stop();\n'
     '  if (assistant_sliding_) {\n'
     '    const int picked = AssistantUnderSlide();\n'
     '    const bool moved = std::exchange(assistant_moved_, false);\n'
     '    assistant_pressed_ = -1;\n'
     '    skip_execution_ = false;\n'
     '    // Relâcher loin de la barre annule.\n'
     '    gfx::Rect reach = GetLocalBounds();\n'
     '    reach.Outset(gfx::Outsets::VH(24, 16));\n'
     '    const bool inside = reach.Contains(event.location());\n'
     '    const bool open = inside && (!IsActive() ||\n'
     '                                 (moved && picked != assistant_current_));\n'
     '    OnClickCanceled(event);\n'
     '    if (!open) {\n'
     '      SetAssistantSliding(false);\n'
     '      return;\n'
     '    }\n'
     '    views::BlueliumHaptic(views::BlueliumHapticKind::kGeneric);\n'
     '    // Rester déplié jusqu’à l’ouverture du panneau.\n'
     '    assistant_from_ = AssistantPosition();\n'
     '    assistant_current_ = picked;\n'
     '    assistant_settling_ = true;\n'
     '    if (gfx::BlueliumMotionEnabled()) {\n'
     '      assistant_pick_.Reset(0.0);\n'
     '      assistant_pick_.SetTweenType(gfx::Tween::LINEAR);\n'
     '      assistant_pick_.SetSlideDuration(base::Milliseconds(320));\n'
     '      assistant_pick_.Show();\n'
     '    }\n'
     '    assistant_collapse_timer_.Start(\n'
     '        FROM_HERE, base::Seconds(1),\n'
     '        base::BindOnce(&PinnedActionToolbarButton::SetAssistantSliding,\n'
     '                       base::Unretained(this), false));\n'
     '    glyphe::OpenAssistant(browser_, picked);\n'
     '    if (IsActive()) {\n'
     '      SetAssistantSliding(false);\n'
     '    }\n'
     '    return;\n'
     '  }\n'
     '  // Bluelium : clic sur un autre assistant de la pastille.\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  const auto* colors = GetColorProvider();\n'
     '  const bool glyphe_active = IsActive();\n'
     '  // Repos : logo monochrome sur pastille discrète. Panneau ouvert : pastille\n',
     '  const auto* colors = GetColorProvider();\n'
     '  const bool glyphe_active = AssistantExpanded();\n'
     '  // Repos : logo monochrome sur pastille discrète. Panneau ouvert : pastille\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  // Bluelium : logos de 18 dans la barre.\n'
     '  assistant_active_logo_ = gfx::ImageSkiaOperations::CreateResizedImage(\n'
     '      logo, skia::ImageOperations::RESIZE_BEST, gfx::Size(18, 18));\n'
     '  for (int i = 0; i < glyphe::kAssistantCount; ++i) {\n'
     '    assistant_logos_[i] = gfx::ImageSkiaOperations::CreateColorMask(\n',
     '  // Bluelium : logos de 18 dans la barre.\n'
     '  for (int i = 0; i < glyphe::kAssistantCount; ++i) {\n'
     '    assistant_on_logos_[i] = gfx::ImageSkiaOperations::CreateColorMask(\n'
     '        gfx::ImageSkiaOperations::CreateResizedImage(\n'
     '            glyphe::AssistantIcon(i).Rasterize(colors),\n'
     '            skia::ImageOperations::RESIZE_BEST, gfx::Size(18, 18)),\n'
     '        icon);\n'
     '    assistant_logos_[i] = gfx::ImageSkiaOperations::CreateColorMask(\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '\n'
     'float PinnedActionToolbarButton::AssistantPosition() const {\n'
     '  if (!assistant_pick_.is_animating()) {\n',
     '\n'
     'bool PinnedActionToolbarButton::AssistantExpanded() const {\n'
     '  return IsActive() || assistant_sliding_;\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::SetAssistantSliding(bool sliding) {\n'
     '  assistant_collapse_timer_.Stop();\n'
     '  assistant_settling_ = false;\n'
     '  if (assistant_sliding_ == sliding) {\n'
     '    return;\n'
     '  }\n'
     '  if (sliding) {\n'
     '    assistant_slide_ = AssistantPosition();\n'
     '  }\n'
     '  assistant_sliding_ = sliding;\n'
     '  assistant_hovered_ = -1;\n'
     '  PreferredSizeChanged();\n'
     '  UpdateColorsAndInsets();\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::OnAssistantHold() {\n'
     '  SetAssistantSliding(true);\n'
     '  // Appui maintenu sur un autre logo de la pastille ouverte.\n'
     '  if (assistant_pressed_ >= 0 && assistant_pressed_ != assistant_current_) {\n'
     '    assistant_slide_ = assistant_pressed_;\n'
     '    assistant_moved_ = true;\n'
     '    SchedulePaint();\n'
     '  }\n'
     '  views::BlueliumHaptic(views::BlueliumHapticKind::kAlignment);\n'
     '}\n'
     '\n'
     'void PinnedActionToolbarButton::SlideAssistantTo(int x) {\n'
     '  const int before = AssistantUnderSlide();\n'
     '  const float cell = std::max(1.0f, kAssistantCell * AssistantOpenFraction());\n'
     '  assistant_slide_ =\n'
     '      std::clamp((x - kAssistantCell / 2.0f) / cell, 0.0f,\n'
     '                 static_cast<float>(glyphe::kAssistantCount - 1));\n'
     '  if (AssistantUnderSlide() != before) {\n'
     '    views::BlueliumHaptic(views::BlueliumHapticKind::kAlignment);\n'
     '  }\n'
     '  SchedulePaint();\n'
     '}\n'
     '\n'
     'int PinnedActionToolbarButton::AssistantUnderSlide() const {\n'
     '  return std::clamp(static_cast<int>(std::lround(assistant_slide_)), 0,\n'
     '                    glyphe::kAssistantCount - 1);\n'
     '}\n'
     '\n'
     'float PinnedActionToolbarButton::AssistantPosition() const {\n'
     '  if (assistant_sliding_ && !assistant_settling_) {\n'
     '    return assistant_slide_;\n'
     '  }\n'
     '  if (!assistant_pick_.is_animating()) {\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '  // Pastille d’accent, ou anneau en OLED et Nuit.\n'
     '  const float accent_alpha = IsActive() ? 1.0f : open;\n'
     '  flags.setColor(assistant_accent_);\n',
     '  // Pastille d’accent, ou anneau en OLED et Nuit.\n'
     '  const float accent_alpha = AssistantExpanded() ? 1.0f : open;\n'
     '  flags.setColor(assistant_accent_);\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc',
     '    }\n'
     '    const gfx::ImageSkia& logo =\n'
     '        current && IsActive() ? assistant_active_logo_ : assistant_logos_[i];\n'
     '    cc::PaintFlags logo_flags;\n'
     '    logo_flags.setAlphaf((current ? 1.0f : open) * dim);\n'
     '    const float x = i * cell;\n'
     '    canvas->DrawImageInt(logo,\n'
     '                         static_cast<int>(x + half - logo.width() / 2.0f),\n'
     '                         static_cast<int>(center_y - logo.height() / 2.0f),\n'
     '                         logo_flags);\n'
     '  }\n',
     '    }\n'
     '    // Le logo prend la couleur posée sur l’accent à mesure que la pastille\n'
     '    // passe dessous.\n'
     '    const float covered =\n'
     '        AssistantExpanded()\n'
     '            ? std::clamp(1.0f - std::abs(AssistantPosition() - i), 0.0f, 1.0f)\n'
     '            : 0.0f;\n'
     '    const float alpha = (current ? 1.0f : open) * dim;\n'
     '    const int x = static_cast<int>(i * cell + half - 9);\n'
     '    const int y = static_cast<int>(center_y - 9);\n'
     '    cc::PaintFlags logo_flags;\n'
     '    if (covered < 1.0f) {\n'
     '      logo_flags.setAlphaf(alpha * (1.0f - covered));\n'
     '      canvas->DrawImageInt(assistant_logos_[i], x, y, logo_flags);\n'
     '    }\n'
     '    if (covered > 0.0f) {\n'
     '      logo_flags.setAlphaf(alpha * covered);\n'
     '      canvas->DrawImageInt(assistant_on_logos_[i], x, y, logo_flags);\n'
     '    }\n'
     '  }\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.h',
     '\n'
     '#include "ui/gfx/animation/slide_animation.h"\n',
     '\n'
     '#include "base/timer/timer.h"\n'
     '#include "ui/gfx/animation/slide_animation.h"\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.h',
     '  void OnMouseReleased(const ui::MouseEvent& event) override;\n'
     '  // Bluelium : sélecteur d’IA au survol du bouton IA.\n',
     '  void OnMouseReleased(const ui::MouseEvent& event) override;\n'
     '  // Bluelium : maintenir puis glisser pour choisir une IA.\n'
     '  bool OnMouseDragged(const ui::MouseEvent& event) override;\n'
     '  void OnMouseCaptureLost() override;\n'
     '  // Bluelium : sélecteur d’IA au survol du bouton IA.\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.h',
     '  void PaintAssistantBar(gfx::Canvas* canvas);\n'
     '\n'
     '  std::array<gfx::ImageSkia, 4> assistant_logos_;\n'
     '  gfx::ImageSkia assistant_active_logo_;\n'
     '  SkColor assistant_accent_ = SK_ColorTRANSPARENT;\n',
     '  void PaintAssistantBar(gfx::Canvas* canvas);\n'
     '  // La pastille est dépliée : panneau ouvert, ou bouton maintenu.\n'
     '  bool AssistantExpanded() const;\n'
     '  void SetAssistantSliding(bool sliding);\n'
     '  void OnAssistantHold();\n'
     '  // Fait suivre le pointeur à la pastille d’accent.\n'
     '  void SlideAssistantTo(int x);\n'
     '  // Assistant sous la pastille d’accent pendant le glissement.\n'
     '  int AssistantUnderSlide() const;\n'
     '\n'
     '  std::array<gfx::ImageSkia, 4> assistant_logos_;\n'
     '  SkColor assistant_accent_ = SK_ColorTRANSPARENT;\n'),
  ('chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.h',
     '  float assistant_from_ = 0.0f;\n'
     '  gfx::SlideAnimation assistant_pick_{this};\n',
     '  float assistant_from_ = 0.0f;\n'
     '  std::array<gfx::ImageSkia, 4> assistant_on_logos_;\n'
     '  bool assistant_sliding_ = false;\n'
     '  // Le pointeur a bougé : sa place choisit l’assistant.\n'
     '  bool assistant_moved_ = false;\n'
     '  // Choix fait : la pastille se cale sur le logo choisi.\n'
     '  bool assistant_settling_ = false;\n'
     '  int assistant_down_x_ = 0;\n'
     '  float assistant_slide_ = 0.0f;\n'
     '  base::OneShotTimer assistant_hold_timer_;\n'
     '  base::OneShotTimer assistant_collapse_timer_;\n'
     '  gfx::SlideAnimation assistant_pick_{this};\n'),
  ('chrome/browser/ui/webui/BUILD.gn',
     '    "//chrome/browser/ui/tab_contents",\n'
     '  ]\n',
     '    "//chrome/browser/ui/tab_contents",\n'
     '    "//ui/views",\n'
     '  ]\n'),
  ('chrome/browser/ui/webui/metrics_handler.cc',
     '#include "content/public/browser/web_ui.h"\n'
     '\n',
     '#include "content/public/browser/web_ui.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '\n'),
  ('chrome/browser/ui/webui/metrics_handler.cc',
     'void MetricsHandler::RegisterMessages() {\n'
     '  web_ui()->RegisterMessageCallback(\n',
     'void MetricsHandler::RegisterMessages() {\n'
     '  web_ui()->RegisterMessageCallback(\n'
     '      "blueliumHaptic",\n'
     '      base::BindRepeating(&MetricsHandler::HandleBlueliumHaptic,\n'
     '                          base::Unretained(this)));\n'
     '  web_ui()->RegisterMessageCallback(\n'),
  ('chrome/browser/ui/webui/metrics_handler.cc',
     '                          base::Unretained(this)));\n'
     '}\n',
     '                          base::Unretained(this)));\n'
     '}\n'
     '\n'
     'void MetricsHandler::HandleBlueliumHaptic(const base::ListValue& args) {\n'
     '  views::BlueliumHaptic(views::BlueliumHapticKind::kGeneric);\n'
     '}\n'),
  ('chrome/browser/ui/webui/metrics_handler.h',
     '\n'
     '  // TODO(dbeam): http://crbug.com/40668996\n',
     '\n'
     "  // Bluelium : retour haptique d'un interrupteur de page interne.\n"
     '  void HandleBlueliumHaptic(const base::ListValue& args);\n'
     '\n'
     '  // TODO(dbeam): http://crbug.com/40668996\n'),
  ('chrome/browser/ui/webui/new_tab_page/BUILD.gn',
     '    # Bluelium : Shimmer (glyphe_shimmer_ui.cc).\n'
     '    "//chrome/browser/favicon",  # Bluelium : favicons locaux de Shimmer.\n'
     '    "//components/favicon/core",\n',
     '    # Bluelium : Shimmer (glyphe_shimmer_ui.cc).\n'
     '    "//chrome/browser/bookmarks",  # Bluelium : favoris dans Shimmer.\n'
     '    "//chrome/browser/favicon",  # Bluelium : favicons locaux de Shimmer.\n'
     '    "//components/bookmarks/browser",\n'
     '    "//components/favicon/core",\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '#include <string_view>\n'
     '\n',
     '#include <string_view>\n'
     '#include <utility>\n'
     '\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '#include "ui/gfx/color_utils.h"\n'
     '#include "base/memory/weak_ptr.h"\n'
     '#include "base/strings/string_number_conversions.h"\n',
     '#include "ui/gfx/color_utils.h"\n'
     '#include "base/json/json_writer.h"\n'
     '#include "base/memory/weak_ptr.h"\n'
     '#include "base/process/process.h"\n'
     '#include "base/scoped_observation.h"\n'
     '#include "base/timer/timer.h"\n'
     '#include "chrome/browser/bookmarks/bookmark_model_factory.h"\n'
     '#include "chrome/browser/ui/browser_window/public/browser_window_interface.h"  // nogncheck\n'
     '#include "chrome/browser/ui/browser_window/public/browser_window_interface_iterator.h"  // nogncheck\n'
     '#include "chrome/browser/ui/tabs/tab_strip_model.h"  // nogncheck\n'
     '#include "components/bookmarks/browser/base_bookmark_model_observer.h"\n'
     '#include "components/bookmarks/browser/bookmark_model.h"\n'
     '#include "components/bookmarks/browser/bookmark_node.h"\n'
     '#include "content/public/browser/navigation_controller.h"\n'
     '#include "base/strings/string_number_conversions.h"\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '#include "ui/base/window_open_disposition.h"\n'
     '#include "base/strings/stringprintf.h"\n',
     '#include "ui/base/window_open_disposition.h"\n'
     '#include "base/strings/strcat.h"\n'
     '#include "base/strings/stringprintf.h"\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '\n'
     "// Bluelium : API d'extension attendues par Shimmer (voir glyphe-shim.js).\n",
     '\n'
     '// Bluelium : favoris de la barre, au format des raccourcis de Shimmer (un\n'
     '// dossier a une adresse vide et des `items`).\n'
     'constexpr size_t kMaxBookmarksPerFolder = 60;\n'
     'constexpr int kMaxBookmarkDepth = 3;\n'
     '\n'
     'base::ListValue BookmarkTiles(const bookmarks::BookmarkNode* folder,\n'
     '                              int depth) {\n'
     '  base::ListValue list;\n'
     '  for (const auto& node : folder->children()) {\n'
     '    if (list.size() >= kMaxBookmarksPerFolder) {\n'
     '      break;\n'
     '    }\n'
     '    base::DictValue tile;\n'
     '    tile.Set("title", base::UTF16ToUTF8(node->GetTitle()));\n'
     '    if (node->is_url()) {\n'
     '      const GURL& url = node->url();\n'
     '      if (!url.SchemeIsHTTPOrHTTPS() && !url.SchemeIs("chrome")) {\n'
     '        continue;\n'
     '      }\n'
     '      tile.Set("url", url.spec());\n'
     '    } else {\n'
     '      base::ListValue items;\n'
     '      if (depth < kMaxBookmarkDepth) {\n'
     '        items = BookmarkTiles(node.get(), depth + 1);\n'
     '      }\n'
     '      if (items.empty()) {\n'
     '        continue;\n'
     '      }\n'
     '      tile.Set("url", "");\n'
     '      tile.Set("items", std::move(items));\n'
     '    }\n'
     '    list.Append(std::move(tile));\n'
     '  }\n'
     '  return list;\n'
     '}\n'
     '\n'
     'base::ListValue ShimmerBookmarks(Profile* profile) {\n'
     '  const bookmarks::BookmarkModel* model =\n'
     '      BookmarkModelFactory::GetForBrowserContext(profile);\n'
     '  if (!model || !model->loaded()) {\n'
     '    return base::ListValue();\n'
     '  }\n'
     '  return BookmarkTiles(model->bookmark_bar_node(), 0);\n'
     '}\n'
     '\n'
     '// Bluelium : ce que la page doit savoir avant son premier affichage. Demandé\n'
     "// après coup, le thème laissait voir le bleu d'origine un instant.\n"
     'std::string InitialState(Profile* profile) {\n'
     '  std::string script;\n'
     '  const auto set = [&script](std::string_view name,\n'
     '                             base::ValueView value) {\n'
     '    if (const auto json = base::WriteJson(value)) {\n'
     '      script += base::StrCat({"window.", name, "=", *json, ";\\n"});\n'
     '    }\n'
     '  };\n'
     '  ForEachCurrentBrowserWindowInterfaceOrderedByActivation(\n'
     '      [&](BrowserWindowInterface* browser) {\n'
     '        if (browser->GetProfile() != profile) {\n'
     '          return true;\n'
     '        }\n'
     '        TabStripModel* tabs = browser->GetTabStripModel();\n'
     '        content::WebContents* contents =\n'
     '            tabs ? tabs->GetActiveWebContents() : nullptr;\n'
     '        if (!contents) {\n'
     '          return true;\n'
     '        }\n'
     '        set("glypheInitialTheme",\n'
     '            GlypheShimmerTheme(profile, contents->GetColorProvider()));\n'
     "        // Bluelium démarre, ou une fenêtre s'ouvre : un seul onglet, encore\n"
     "        // sans historique. Au démarrage, la fenêtre peut avoir plus d'onglets.\n"
     '        static bool started = false;\n'
     '        const bool starting =\n'
     '            !std::exchange(started, true) &&\n'
     '            base::Time::Now() - base::Process::Current().CreationTime() <\n'
     '                base::Seconds(20);\n'
     '        set("glypheOpening",\n'
     '            base::Value(starting ||\n'
     '                        (tabs->count() == 1 &&\n'
     '                         contents->GetController().GetEntryCount() <= 1)));\n'
     '        return false;\n'
     '      });\n'
     '  set("glypheInitialBookmarks", ShimmerBookmarks(profile));\n'
     '  return script;\n'
     '}\n'
     '\n'
     "// Bluelium : API d'extension attendues par Shimmer (voir glyphe-shim.js).\n"),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     "    getTheme: () => call('glypheTheme'),\n"
     '    getFavicon: (url, size) => iconsEnabled()\n',
     "    getTheme: () => call('glypheTheme'),\n"
     "    getBookmarks: () => call('glypheBookmarks'),\n"
     '    getFavicon: (url, size) => iconsEnabled()\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '  window.cr.webUIListenerCallback = (name, ...args) => {\n'
     "    if (name === 'glyphe-theme-changed') {\n"
     '      window.dispatchEvent(new Event(name));\n',
     '  window.cr.webUIListenerCallback = (name, ...args) => {\n'
     "    if (name === 'glyphe-theme-changed' ||\n"
     "        name === 'glyphe-bookmarks-changed') {\n"
     '      window.dispatchEvent(new Event(name));\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '  };\n'
     '  // Bluelium : recherche avec le moteur par défaut du navigateur.\n',
     '  };\n'
     '  // Bluelium : couleurs du navigateur posées avant le premier affichage, si\n'
     '  // Shimmer les suit (réglage par défaut).\n'
     '  const theme = window.glypheInitialTheme;\n'
     '  let follow = true;\n'
     '  try {\n'
     "    follow = JSON.parse(localStorage.getItem('settings-mirror') || '{}')\n"
     '        ?.browserTheme !== false;\n'
     '  } catch {}\n'
     '  if (theme && follow) {\n'
     '    const root = document.documentElement;\n'
     "    root.toggleAttribute('data-dark', theme.dark);\n"
     "    root.toggleAttribute('data-light', !theme.dark);\n"
     '    if (!theme.shimmerDefault) {\n'
     '      for (const [name, value] of Object.entries(theme.colors)) {\n'
     '        root.style.setProperty(name, value);\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '  // Bluelium : recherche avec le moteur par défaut du navigateur.\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     'class GlypheShimmerHandler : public content::WebUIMessageHandler,\n'
     '                             public content::WebContentsObserver {\n'
     ' public:\n',
     'class GlypheShimmerHandler : public content::WebUIMessageHandler,\n'
     '                             public content::WebContentsObserver,\n'
     '                             public bookmarks::BaseBookmarkModelObserver {\n'
     ' public:\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '    Observe(web_ui()->GetWebContents());\n'
     '    web_ui()->RegisterMessageCallback(\n',
     '    Observe(web_ui()->GetWebContents());\n'
     '    if (auto* model = BookmarkModelFactory::GetForBrowserContext(profile_)) {\n'
     '      bookmarks_.Observe(model);\n'
     '    }\n'
     '    web_ui()->RegisterMessageCallback(\n'
     '        "glypheBookmarks",\n'
     '        base::BindRepeating(&GlypheShimmerHandler::HandleBookmarks,\n'
     '                            base::Unretained(this)));\n'
     '    web_ui()->RegisterMessageCallback(\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '      FireWebUIListener("glyphe-theme-changed");\n'
     '    }\n'
     '  }\n',
     '      FireWebUIListener("glyphe-theme-changed");\n'
     '    }\n'
     '  }\n'
     '\n'
     '  // bookmarks::BaseBookmarkModelObserver:\n'
     '  void BookmarkModelChanged() override {\n'
     '    // Un import change des centaines de favoris : une seule mise à jour.\n'
     '    bookmarks_timer_.Start(\n'
     '        FROM_HERE, base::Milliseconds(120),\n'
     '        base::BindOnce(&GlypheShimmerHandler::SendBookmarksChanged,\n'
     '                       base::Unretained(this)));\n'
     '  }\n'
     '  void BookmarkNodeFaviconChanged(\n'
     '      const bookmarks::BookmarkNode* node) override {}\n'
     '  void BookmarkModelBeingDeleted() override { bookmarks_.Reset(); }\n'
     '\n'
     '  void SendBookmarksChanged() {\n'
     '    if (IsJavascriptAllowed()) {\n'
     '      FireWebUIListener("glyphe-bookmarks-changed");\n'
     '    }\n'
     '  }\n'
     '\n'
     '  void HandleBookmarks(const base::ListValue& args) {\n'
     '    if (args.size() != 1 || !args[0].is_string()) {\n'
     '      return;\n'
     '    }\n'
     '    AllowJavascript();\n'
     '    ResolveJavascriptCallback(args[0], ShimmerBookmarks(profile_));\n'
     '  }\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '  base::CancelableTaskTracker favicon_tasks_;\n'
     '  base::WeakPtrFactory<GlypheShimmerHandler> weak_factory_{this};\n',
     '  base::CancelableTaskTracker favicon_tasks_;\n'
     '  base::OneShotTimer bookmarks_timer_;\n'
     '  base::ScopedObservation<bookmarks::BookmarkModel,\n'
     '                          bookmarks::BookmarkModelObserver>\n'
     '      bookmarks_{this};\n'
     '  base::WeakPtrFactory<GlypheShimmerHandler> weak_factory_{this};\n'),
  ('chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc',
     '            std::move(callback).Run(base::MakeRefCounted<base::RefCountedString>(\n'
     '                path == "glyphe-shim.js" ? std::string(kGlypheShim)\n'
     '                                         : GlypheThemeJson(profile)));\n',
     '            std::move(callback).Run(base::MakeRefCounted<base::RefCountedString>(\n'
     '                path == "glyphe-shim.js"\n'
     '                    ? base::StrCat({InitialState(profile), kGlypheShim})\n'
     '                                         : GlypheThemeJson(profile)));\n'),
  ('components/vector_icons/chrome_extension.icon',
     'STROKE, 1.5f,\n'
     'MOVE_TO, 4.167f, 6.25f,\n'
     'H_LINE_TO, 6.667f,\n'
     'R_ARC_TO, 2, 2, 0, 1, 1, 3.333f, 0,\n'
     'H_LINE_TO, 12.5f,\n'
     'R_ARC_TO, 1.25f, 1.25f, 0, 0, 1, 1.25f, 1.25f,\n'
     'V_LINE_TO, 10,\n'
     'R_ARC_TO, 2, 2, 0, 1, 1, 0, 3.333f,\n'
     'V_LINE_TO, 15.833f,\n'
     'R_ARC_TO, 1.25f, 1.25f, 0, 0, 1, -1.25f, 1.25f,\n'
     'H_LINE_TO, 4.167f,\n'
     'ARC_TO, 1.25f, 1.25f, 0, 0, 1, 2.917f, 15.833f,\n'
     'V_LINE_TO, 13.333f,\n'
     'R_ARC_TO, 2, 2, 0, 1, 0, 0, -3.333f,\n'
     'V_LINE_TO, 7.5f,\n'
     'ARC_TO, 1.25f, 1.25f, 0, 0, 1, 4.167f, 6.25f,\n'
     'CLOSE\n',
     'STROKE, 1.5f,\n'
     'MOVE_TO, 4.567f, 5.75f,\n'
     'H_LINE_TO, 7.067f,\n'
     'R_ARC_TO, 2, 2, 0, 1, 1, 3.333f, 0,\n'
     'H_LINE_TO, 12.9f,\n'
     'R_ARC_TO, 1.25f, 1.25f, 0, 0, 1, 1.25f, 1.25f,\n'
     'V_LINE_TO, 9.5f,\n'
     'R_ARC_TO, 2, 2, 0, 1, 1, 0, 3.333f,\n'
     'V_LINE_TO, 15.333f,\n'
     'R_ARC_TO, 1.25f, 1.25f, 0, 0, 1, -1.25f, 1.25f,\n'
     'H_LINE_TO, 4.567f,\n'
     'ARC_TO, 1.25f, 1.25f, 0, 0, 1, 3.317f, 15.333f,\n'
     'V_LINE_TO, 12.833f,\n'
     'R_ARC_TO, 2, 2, 0, 1, 0, 0, -3.333f,\n'
     'V_LINE_TO, 7,\n'
     'ARC_TO, 1.25f, 1.25f, 0, 0, 1, 4.567f, 5.75f,\n'
     'CLOSE\n'),
  ('third_party/shimmer/assets/Settings-BO507Ies.js',
     '=>{var i=tn(),o=B(i)',
     '=>{var i=Ft(),c=B(i)'),
  ('third_party/shimmer/assets/Settings-BO507Ies.js',
     '=>t(`most_visited`)',
     '=>t(`bookmarks`)),n=j(()=>t(`bookmarks_desc`));Ot(c,{get onchange(){return r.emphasize},get name(){return M(e)},get desc(){return M(n)},get checked(){return a().bookmarks},set checked(e){a(a().bookmarks=e,!0)}})}var o=I(c,2);{let e=j(()=>t(`most_visited`)'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'var ro={"12h":`12h`,',
     'var ro={bookmarks:`Bookmarks`,bookmarks_desc:`Your bookmarks bar, under your shortcuts`,bookmarks_more:`More bookmarks`,"12h":`12h`,'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '"medium":"Moyen","most_visited":"Les plus visités",',
     '"medium":"Moyen","bookmarks":"Favoris","bookmarks_desc":"Votre barre de favoris, sous vos raccourcis","bookmarks_more":"Autres favoris","most_visited":"Les plus visités",'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '$o;var glypheBrowserTheme=null,glypheFollowBrowser=!1;',
     '$o;var glypheBrowserTheme=window.glypheInitialTheme??null,glypheFollowBrowser=!1;'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '],topSites:!1,recentTabs:!1,',
     '],topSites:!1,bookmarks:!0,recentTabs:!1,'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'Mg=G(`<!> <!> <!>  <main><!> <form><!> <!> <!> <!></form> <div class="below svelte-1n46o8q"><!> <!> <!></div></main> <div role="group"><!> <!></div> <!> <!> <!>`,1);function Ng(',
     'Mg=G(`<!> <!> <!>  <main><!> <form><!> <!> <!> <!></form> <div class="below svelte-1n46o8q"><!> <!> <!> <!></div></main> <div role="group"><!> <!></div> <!> <!> <!>`,1);/* Bluelium : quinze favoris, le reste dans un dossier. */function blueliumTiles(e){return Array.isArray(e)?e.length>16?[...e.slice(0,15),{title:Z(`bookmarks_more`),url:``,items:e.slice(15)}]:e:[]}/* Bluelium : attend que la page soit vraiment à l\'écran. */function blueliumVisible(e){let t=()=>requestAnimationFrame(()=>requestAnimationFrame(e));if(!document.hidden)return t();let n=()=>{document.hidden||(document.removeEventListener(`visibilitychange`,n),t())};document.addEventListener(`visibilitychange`,n)}/* Bluelium : le fond se lève en lames, du centre vers les bords. */function blueliumBlades(e,t){if(Do())return;let n=innerWidth,r=innerHeight,i=Math.max(1,Math.round(n/Jo)),a=(i-1)/2,o=t?620:420,s=t?38:22,c=t?60:40,l=c+o+s*Math.ceil(a),u=Math.ceil(r*1.18),d=Math.ceil(n/i)+1,f=e.style,p=[];for(let e=0;e<=40;e++){let t=e/40*l;p.push({maskPosition:Array.from({length:i},(e,l)=>{let f=Math.min(1,Math.max(0,(t-c-s*Math.abs(l-a))/o));return`${Math.floor(l*n/i)}px ${Math.round(r-(1-(1-f)**4)*u)}px`}).join(`, `)})}f.maskImage=Array(i).fill(`linear-gradient(to top, #000 85%, transparent)`).join(`, `),f.maskSize=`${d}px ${u}px`,f.maskRepeat=`no-repeat`,f.maskPosition=p[0].maskPosition;let m=()=>{f.maskImage=f.maskSize=f.maskRepeat=f.maskPosition=``};blueliumVisible(()=>{let t=e.animate(p,{duration:Mo(l),easing:`linear`});t.onfinish=t.oncancel=m})}function Ng('),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '.animSpeed;jo(',
     '.animSpeed;W(i).browserTheme&&glypheBrowserTheme&&(glypheFollowBrowser=!0,Wh(glypheBrowserTheme.seed)),jo('),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'let ce=W(y)===`stars`&&W(i)',
     'let ce=W(i)'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     ',de=ce?setTimeout((',
     ',de;ce&&blueliumVisible(()=>{de=setTimeout(('),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'Mo(1e3)):void 0;function fe(',
     'Mo(W(y)===`stars`?1e3:window.glypheOpening?260:140))});let blueliumFirst=ce;function fe('),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '{let t=e=>{',
     '{blueliumFirst&&(blueliumFirst=!1,W(y)!==`stars`&&blueliumBlades(e,!!window.glypheOpening));let t=e=>{'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     ',dt=P(',
     ',blueliumMarks=P(on(blueliumTiles(window.glypheInitialBookmarks))),dt=P('),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     '=>{os.topSites,',
     '=>{if(!W(i).bookmarks||!window.glypheBrowser?.getBookmarks)return;let e=()=>window.glypheBrowser.getBookmarks().then(e=>{let t=blueliumTiles(e);JSON.stringify(t)!==JSON.stringify(W(blueliumMarks))&&F(blueliumMarks,t,!0)});return e(),addEventListener(`glyphe-bookmarks-changed`,e),()=>removeEventListener(`glyphe-bookmarks-changed`,e)}),B(()=>{os.topSites,'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     ';var Lt=z(Ft,2),',
     ';var blueliumRow=z(Ft,2);J(blueliumRow,e=>{W(i).bookmarks&&W(blueliumMarks).length&&!W(i).quiet&&e(e=>{var t=Dg(),n=I(t);J(n,e=>{W(i).shortcuts&&e(e=>{var t=Eg(),n=R(I(t),!0);j(t),V(e=>q(n,e),[()=>Z(`bookmarks`)]),K(e,t)})});var r=z(n,2);{let e=M(()=>W(i).iconStyle===`contained`),t=M(()=>Z(`bookmarks`));Vm(r,{get items(){return W(blueliumMarks)},set items(e){},readonly:!0,get contained(){return W(e)},get titles(){return W(i).shortcutTitles},get tint(){return W(b)},get label(){return W(t)}})}j(t),Y(3,t,()=>Lo,()=>({from:.96,duration:200})),K(e,t)})});var Lt=z(blueliumRow,2),'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'e=>{W(i).shortcuts&&e(r)',
     'e=>{(W(i).shortcuts||W(i).bookmarks&&W(blueliumMarks).length)&&e(r)'),
  ('third_party/shimmer/assets/index-DwBHeBUD.js',
     'dt).length)',
     'dt).length||W(i).bookmarks&&W(blueliumMarks).length)'),
  ('ui/views/animation/bluelium_entrance.cc',
     '#include "build/build_config.h"\n'
     '#include "ui/compositor/layer.h"\n',
     '#include "build/build_config.h"\n'
     '#include "ui/compositor/compositor.h"\n'
     '#include "ui/compositor/layer.h"\n'),
  ('ui/views/animation/bluelium_entrance.cc',
     '\n'
     'void BlueliumEnter(View* view,\n'
     '                   base::TimeDelta delay,\n'
     '                   base::TimeDelta duration,\n'
     '                   const gfx::Transform& from) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  const bool added_layer = EnsureLayer(view);\n'
     '  view->layer()->SetOpacity(0.f);\n',
     '\n'
     'namespace {\n'
     '\n'
     'void EnterOnLayer(View* view,\n'
     '                  bool added_layer,\n'
     '                  base::TimeDelta delay,\n'
     '                  base::TimeDelta duration,\n'
     '                  const gfx::Transform& from) {\n'
     '  view->layer()->SetOpacity(0.f);\n'),
  ('ui/views/animation/bluelium_entrance.cc',
     '\n'
     'void BlueliumReveal(View* view,\n'
     '                    base::TimeDelta delay,\n'
     '                    base::TimeDelta duration,\n'
     '                    const gfx::Rect& from) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  const bool added_layer = EnsureLayer(view);\n'
     '  view->layer()->SetOpacity(0.f);\n',
     '\n'
     'void RevealOnLayer(View* view,\n'
     '                   bool added_layer,\n'
     '                   base::TimeDelta delay,\n'
     '                   base::TimeDelta duration,\n'
     '                   const gfx::Rect& from) {\n'
     '  view->layer()->SetOpacity(0.f);\n'),
  ('ui/views/animation/bluelium_entrance.cc',
     '      .SetClipRect(view, view->GetLocalBounds(), kCurve);\n'
     '}\n',
     '      .SetClipRect(view, view->GetLocalBounds(), kCurve);\n'
     '}\n'
     '\n'
     '}  // namespace\n'
     '\n'
     'void BlueliumEnter(View* view,\n'
     '                   base::TimeDelta delay,\n'
     '                   base::TimeDelta duration,\n'
     '                   const gfx::Transform& from) {\n'
     '  if (!gfx::BlueliumMotionEnabled()) {\n'
     '    return;\n'
     '  }\n'
     '  const bool added_layer = EnsureLayer(view);\n'
     '  EnterOnLayer(view, added_layer, delay, duration, from);\n'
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
     '  RevealOnLayer(view, added_layer, delay, duration, from);\n'
     '}\n'
     '\n'
     'struct BlueliumOpening::Step {\n'
     '  ViewTracker tracker;\n'
     '  bool added_layer = false;\n'
     '  bool reveal = false;\n'
     '  base::TimeDelta delay;\n'
     '  base::TimeDelta duration;\n'
     '  gfx::Transform from;\n'
     '};\n'
     '\n'
     'BlueliumOpening::BlueliumOpening() = default;\n'
     'BlueliumOpening::~BlueliumOpening() = default;\n'
     '\n'
     'void BlueliumOpening::Enter(View* view,\n'
     '                            base::TimeDelta delay,\n'
     '                            base::TimeDelta duration,\n'
     '                            const gfx::Transform& from) {\n'
     '  auto step = std::make_unique<Step>();\n'
     '  step->added_layer = EnsureLayer(view);\n'
     '  step->tracker.SetView(view);\n'
     '  step->delay = delay;\n'
     '  step->duration = duration;\n'
     '  step->from = from;\n'
     '  view->layer()->SetOpacity(0.f);\n'
     '  steps_.push_back(std::move(step));\n'
     '}\n'
     '\n'
     'void BlueliumOpening::Reveal(View* view,\n'
     '                             base::TimeDelta delay,\n'
     '                             base::TimeDelta duration) {\n'
     '  Enter(view, delay, duration, gfx::Transform());\n'
     '  steps_.back()->reveal = true;\n'
     '}\n'
     '\n'
     'void BlueliumOpening::Start() {\n'
     '  for (const auto& step : steps_) {\n'
     '    View* const view = step->tracker.view();\n'
     '    if (!view || !view->layer()) {\n'
     '      continue;\n'
     '    }\n'
     '    if (step->reveal) {\n'
     '      // La taille du moment : la fenêtre a pu changer depuis Show().\n'
     '      RevealOnLayer(view, step->added_layer, step->delay, step->duration,\n'
     '                    gfx::Rect(view->width() / 2, 0, 1, view->height()));\n'
     '    } else {\n'
     '      EnterOnLayer(view, step->added_layer, step->delay, step->duration,\n'
     '                   step->from);\n'
     '    }\n'
     '  }\n'
     '  steps_.clear();\n'
     '}\n'
     '\n'
     '// static\n'
     'void BlueliumOpening::StartWhenDrawn(std::unique_ptr<BlueliumOpening> opening,\n'
     '                                     Widget* widget) {\n'
     '  // Le premier des deux gagne : une image présentée, ou une seconde (fenêtre\n'
     '  // ouverte cachée derrière une autre). Start() ne fait rien la seconde fois.\n'
     '  const auto runner = base::SequencedTaskRunner::GetCurrentDefault();\n'
     '  if (ui::Compositor* const compositor = widget->GetCompositor()) {\n'
     '    compositor->RequestSuccessfulPresentationTimeForNextFrame(base::BindOnce(\n'
     '        [](scoped_refptr<base::SequencedTaskRunner> runner,\n'
     '           base::OnceClosure start, const viz::FrameTimingDetails& details) {\n'
     '          runner->PostTask(FROM_HERE, std::move(start));\n'
     '        },\n'
     '        runner,\n'
     '        base::BindOnce(&BlueliumOpening::Start,\n'
     '                       opening->weak_factory_.GetWeakPtr())));\n'
     '  }\n'
     '  runner->PostDelayedTask(\n'
     '      FROM_HERE,\n'
     '      base::BindOnce(&BlueliumOpening::Start, std::move(opening)),\n'
     '      base::Seconds(1));\n'
     '}\n'),
  ('ui/views/animation/bluelium_entrance.h',
     '\n'
     '#include "base/time/time.h"\n',
     '\n'
     '#include <memory>\n'
     '#include <vector>\n'
     '\n'
     '#include "base/memory/weak_ptr.h"\n'
     '#include "base/time/time.h"\n'),
  ('ui/views/animation/bluelium_entrance.h',
     '\n'
     '// À appeler juste avant de montrer `widget` : il apparaît en grandissant de\n',
     '\n'
     "// Ouverture d'une fenêtre : les vues ajoutées sont cachées tout de suite, et\n"
     "// n'entrent qu'une fois la fenêtre vraiment dessinée à l'écran. Lancées avant,\n"
     '// les animations finissaient pendant le démarrage, sans être vues.\n'
     'class VIEWS_EXPORT BlueliumOpening {\n'
     ' public:\n'
     '  BlueliumOpening();\n'
     '  BlueliumOpening(const BlueliumOpening&) = delete;\n'
     '  BlueliumOpening& operator=(const BlueliumOpening&) = delete;\n'
     '  ~BlueliumOpening();\n'
     '\n'
     '  // Mêmes effets que BlueliumEnter() et BlueliumReveal().\n'
     '  void Enter(View* view,\n'
     '             base::TimeDelta delay,\n'
     '             base::TimeDelta duration,\n'
     '             const gfx::Transform& from);\n'
     '  void Reveal(View* view, base::TimeDelta delay, base::TimeDelta duration);\n'
     '\n'
     '  // À appeler après Show().\n'
     '  static void StartWhenDrawn(std::unique_ptr<BlueliumOpening> opening,\n'
     '                             Widget* widget);\n'
     '\n'
     ' private:\n'
     '  struct Step;\n'
     '  void Start();\n'
     '  std::vector<std::unique_ptr<Step>> steps_;\n'
     '  base::WeakPtrFactory<BlueliumOpening> weak_factory_{this};\n'
     '};\n'
     '\n'
     '// À appeler juste avant de montrer `widget` : il apparaît en grandissant de\n'),
  ('ui/views/bluelium_haptics_mac.mm',
     '  }\n'
     '  [NSHapticFeedbackManager.defaultPerformer\n'
     '      performFeedbackPattern:pattern\n'
     '             performanceTime:NSHapticFeedbackPerformanceTimeNow];\n'
     '}\n',
     '  }\n'
     '  // Une validation suit un clic, dont le propre retour du trackpad couvrirait\n'
     '  // le nôtre : il est joué juste après, quand le bouton se pose.\n'
     '  const int64_t delay =\n'
     '      kind == BlueliumHapticKind::kGeneric ? 140 * NSEC_PER_MSEC : 0;\n'
     '  void (^play)(void) = ^{\n'
     '    [NSHapticFeedbackManager.defaultPerformer\n'
     '        performFeedbackPattern:pattern\n'
     '               performanceTime:NSHapticFeedbackPerformanceTimeNow];\n'
     '  };\n'
     '  if (delay == 0) {\n'
     '    play();\n'
     '    return;\n'
     '  }\n'
     '  dispatch_after(dispatch_time(DISPATCH_TIME_NOW, delay),\n'
     '                 dispatch_get_main_queue(), play);\n'
     '}\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '\n'
     '#include <cmath>\n'
     '#include <memory>\n',
     '\n'
     '#include <algorithm>\n'
     '#include <memory>\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/rect_conversions.h"\n',
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/cubic_bezier.h"\n'
     '#include "ui/gfx/geometry/rect_conversions.h"\n'),
  ('ui/views/controls/button/toggle_button.cc',
     'constexpr int kThumbInsetSelected = -2;\n'
     "// Bluelium : allongement du bouton à l'appui et étirement en trajet.\n"
     'constexpr int kThumbPressedStretch = 8;\n'
     'constexpr double kThumbTravelStretch = 10;\n'
     'constexpr int kHoverDiameter = 20;\n',
     'constexpr int kThumbInsetSelected = -2;\n'
     "// Bluelium : allongement du bouton à l'appui, et amincissement en trajet.\n"
     'constexpr float kThumbPressedStretch = 8.f;\n'
     'constexpr float kThumbTravelSquash = 2.f;\n'
     'constexpr int kHoverDiameter = 20;\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '  void Update(const gfx::Rect& bounds,\n'
     '              float color_ratio,\n',
     '  void Update(const gfx::Rect& bounds,\n'
     '              const gfx::RectF& thumb,\n'
     '              float color_ratio,\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '    SetBoundsRect(bounds);\n'
     '    color_ratio_ = color_ratio;\n',
     '    SetBoundsRect(bounds);\n'
     '    thumb_ = thumb - bounds.OffsetFromOrigin();\n'
     '    color_ratio_ = color_ratio;\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '\n'
     '    // We want the circle to have an integer pixel diameter and to be aligned\n'
     '    // with pixel boundaries, so we scale dip bounds to pixel bounds and round.\n'
     '    gfx::RectF thumb_bounds(GetLocalBounds());\n'
     '    thumb_bounds.Inset(-gfx::InsetsF(GetShadowOutsets()));\n'
     '    thumb_bounds.Inset(0.5f);\n'
     '    thumb_bounds.Scale(dsf);\n'
     '    thumb_bounds = gfx::RectF(gfx::ToEnclosingRect(thumb_bounds));\n'
     '    canvas->DrawRoundRect(thumb_bounds, thumb_bounds.height() / 2.f,\n',
     '\n'
     "    // Bluelium : pas d'arrondi au pixel, la forme glisse sans à-coups.\n"
     '    gfx::RectF thumb_bounds = thumb_;\n'
     '    thumb_bounds.Scale(dsf);\n'
     '    canvas->DrawRoundRect(thumb_bounds, thumb_bounds.height() / 2.f,\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '\n'
     '  // Color ratio between 0 and 1 that controls the thumb color.\n',
     '\n'
     '  // Bluelium : le bouton, dans les coordonnées de cette vue.\n'
     '  gfx::RectF thumb_;\n'
     '\n'
     '  // Color ratio between 0 and 1 that controls the thumb color.\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '    : Button(std::move(callback)) {\n'
     '  // Bluelium : les étapes sont dans GetThumbBounds().\n'
     '  slide_animation_.SetSlideDuration(base::Milliseconds(420));\n',
     '    : Button(std::move(callback)) {\n'
     '  // Bluelium : les courbes sont dans GetThumbBoundsF().\n'
     '  slide_animation_.SetSlideDuration(base::Milliseconds(420));\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '  hover_animation_.SetTweenType(gfx::Tween::LINEAR);\n'
     '  thumb_view_ = AddChildView(std::make_unique<ThumbView>(has_thumb_shadow));\n',
     '  hover_animation_.SetTweenType(gfx::Tween::LINEAR);\n'
     '  press_animation_.SetSlideDuration(base::Milliseconds(180));\n'
     '  press_animation_.SetTweenType(gfx::Tween::EASE_OUT_3);\n'
     '  thumb_view_ = AddChildView(std::make_unique<ThumbView>(has_thumb_shadow));\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '  }\n'
     '  if (is_on) {\n',
     '  }\n'
     "  // Bluelium : repartir de la forme affichée, même au milieu d'un trajet.\n"
     '  const gfx::RectF thumb = GetThumbBoundsF();\n'
     '  thumb_from_left_ = thumb.x() - GetTrackBounds().x();\n'
     '  thumb_from_right_ = thumb.right() - GetTrackBounds().x();\n'
     '  slide_from_ = static_cast<float>(slide_animation_.GetCurrentValue());\n'
     '  if (is_on) {\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '\n'
     'gfx::Rect ToggleButton::GetThumbBounds() const {\n'
     "  // Bluelium : le bouton s'allonge à l'appui, traverse en pilule, puis\n"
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
     "    // Toujours vers l'intérieur de la piste.\n"
     '    stretch = kThumbPressedStretch;\n'
     '    from_start = GetIsOn() ? travel - stretch : 0;\n'
     '  }\n'
     '  const int width = diameter + static_cast<int>(std::round(stretch));\n'
     '  const int offset = static_cast<int>(std::round(from_start));\n'
     '  gfx::Rect thumb_bounds(\n'
     '      to_on ? track.x() + offset : track.right() - offset - width, track.y(),\n'
     '      width, diameter);\n'
     '  thumb_bounds.Inset(thumb_view_->GetShadowOutsets());\n',
     '\n'
     'gfx::RectF ToggleButton::GetThumbBoundsF() const {\n'
     '  // Bluelium : les deux bords du bouton avancent chacun à son rythme. Celui de\n'
     "  // tête part le premier, l'autre le rattrape : la pilule s'étire, puis se\n"
     "  // referme en rond, d'un seul mouvement. Mêmes courbes que cr_toggle.css.\n"
     '  gfx::RectF track(GetTrackBounds());\n'
     '  const float origin = track.x();\n'
     '  track.Inset(static_cast<float>(-GetThumbInset(GetIsOn())));\n'
     '  const float diameter = track.height();\n'
     '  const float pressed = kThumbPressedStretch *\n'
     '                        static_cast<float>(press_animation_.GetCurrentValue());\n'
     '  float left = GetIsOn() ? track.right() - diameter - pressed : track.x();\n'
     '  float right = GetIsOn() ? track.right() : track.x() + diameter + pressed;\n'
     '  float squash = 0.f;\n'
     '  if (slide_animation_.is_animating()) {\n'
     '    const float target = GetIsOn() ? 1.f : 0.f;\n'
     '    const float span = target - slide_from_;\n'
     '    const double progress =\n'
     '        span == 0.f\n'
     '            ? 1.0\n'
     '            : std::clamp((slide_animation_.GetCurrentValue() - slide_from_) /\n'
     '                             span,\n'
     '                         0.0, 1.0);\n'
     '    const double lead = gfx::CubicBezier(.2, .8, .2, 1).Solve(progress);\n'
     '    const double trail = gfx::CubicBezier(.55, 0, .15, 1).Solve(progress);\n'
     '    left = gfx::Tween::FloatValueBetween(GetIsOn() ? trail : lead,\n'
     '                                         origin + thumb_from_left_, left);\n'
     '    right = gfx::Tween::FloatValueBetween(GetIsOn() ? lead : trail,\n'
     '                                          origin + thumb_from_right_, right);\n'
     '    constexpr double kPeak = 0.35;\n'
     '    squash = kThumbTravelSquash *\n'
     '             static_cast<float>(gfx::Tween::CalculateValue(\n'
     '                 gfx::Tween::EASE_IN_OUT,\n'
     '                 progress < kPeak ? progress / kPeak\n'
     '                                  : (1 - progress) / (1 - kPeak)));\n'
     '  }\n'
     '  return gfx::RectF(left, track.y() + squash / 2,\n'
     '                    std::max(right - left, diameter - squash),\n'
     '                    diameter - squash);\n'
     '}\n'
     '\n'
     'gfx::Rect ToggleButton::GetThumbBounds() const {\n'
     '  gfx::Rect thumb_bounds = gfx::ToEnclosingRect(GetThumbBoundsF());\n'
     '  thumb_bounds.Inset(thumb_view_->GetShadowOutsets());\n'),
  ('ui/views/controls/button/toggle_button.cc',
     'void ToggleButton::UpdateThumb() {\n'
     '  thumb_view_->Update(GetThumbBounds(),\n'
     '                      static_cast<float>(slide_animation_.GetCurrentValue()),\n',
     'void ToggleButton::UpdateThumb() {\n'
     '  thumb_view_->Update(GetThumbBounds(), GetThumbBoundsF(),\n'
     '                      static_cast<float>(slide_animation_.GetCurrentValue()),\n'),
  ('ui/views/controls/button/toggle_button.cc',
     '  if (GetState() == STATE_PRESSED || old_state == STATE_PRESSED) {\n'
     '    UpdateThumb();\n',
     '  if (GetState() == STATE_PRESSED || old_state == STATE_PRESSED) {\n'
     '    if (GetState() == STATE_PRESSED) {\n'
     '      press_animation_.Show();\n'
     '    } else {\n'
     '      press_animation_.Hide();\n'
     '    }\n'
     '    UpdateThumb();\n'),
  ('ui/views/controls/button/toggle_button.cc',
     'void ToggleButton::AnimationEnded(const gfx::Animation* animation) {\n'
     '  if (animation == &slide_animation_ && IsMouseHovered()) {\n',
     'void ToggleButton::AnimationEnded(const gfx::Animation* animation) {\n'
     '  UpdateThumb();  // Bluelium : forme de repos exacte.\n'
     '  if (animation == &slide_animation_ && IsMouseHovered()) {\n'),
  ('ui/views/controls/button/toggle_button.cc',
     'void ToggleButton::AnimationProgressed(const gfx::Animation* animation) {\n'
     '  if (animation == &slide_animation_ || animation == &hover_animation_) {\n'
     '    // TODO(varkha, estade): The thumb is using its own view. Investigate if\n',
     'void ToggleButton::AnimationProgressed(const gfx::Animation* animation) {\n'
     '  if (animation == &slide_animation_ || animation == &hover_animation_ ||\n'
     '      animation == &press_animation_) {\n'
     '    // TODO(varkha, estade): The thumb is using its own view. Investigate if\n'),
  ('ui/views/controls/button/toggle_button.h',
     '#include "ui/color/color_variant.h"\n'
     '#include "ui/gfx/animation/slide_animation.h"\n',
     '#include "ui/color/color_variant.h"\n'
     '#include "ui/gfx/geometry/rect_f.h"\n'
     '#include "ui/gfx/animation/slide_animation.h"\n'),
  ('ui/views/controls/button/toggle_button.h',
     '\n'
     '  // Gets current slide animation progress.\n',
     '\n'
     '  // Bluelium : place exacte du bouton, sans arrondi au pixel.\n'
     '  gfx::RectF GetThumbBoundsF() const;\n'
     '\n'
     '  // Gets current slide animation progress.\n'),
  ('ui/views/controls/button/toggle_button.h',
     '  gfx::SlideAnimation hover_animation_{this};\n'
     '  raw_ptr<ThumbView> thumb_view_;\n',
     '  gfx::SlideAnimation hover_animation_{this};\n'
     '  // Bluelium : appui, de 0 (rond) à 1 (allongé), et bords du bouton au départ\n'
     '  // du trajet en cours.\n'
     '  gfx::SlideAnimation press_animation_{this};\n'
     '  float thumb_from_left_ = 0.f;\n'
     '  float thumb_from_right_ = 0.f;\n'
     '  float slide_from_ = 0.f;\n'
     '  raw_ptr<ThumbView> thumb_view_;\n'),
  ('ui/views/controls/webview/webview.cc',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '#include "ui/views/controls/webview/web_contents_set_background_color.h"\n',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '#include "ui/views/bluelium_haptics.h"\n'
     '#include "ui/views/controls/webview/web_contents_set_background_color.h"\n'),
  ('ui/views/controls/webview/webview.cc',
     '\n'
     'void WebView::WebContentsDestroyed() {\n',
     '\n'
     'void WebView::OnPageScaleFactorChanged(float page_scale_factor) {\n'
     '  const bool zoomed = page_scale_factor > 1.001f;\n'
     '  if (bluelium_page_scale_ > 1.001f && !zoomed) {\n'
     '    BlueliumHaptic(BlueliumHapticKind::kAlignment);\n'
     '  }\n'
     '  bluelium_page_scale_ = page_scale_factor;\n'
     '}\n'
     '\n'
     'void WebView::WebContentsDestroyed() {\n'),
  ('ui/views/controls/webview/webview.h',
     '  void WebContentsDestroyed() override;\n'
     '\n',
     '  void WebContentsDestroyed() override;\n'
     '  // Bluelium : retour haptique quand un pincement revient à la taille normale.\n'
     '  void OnPageScaleFactorChanged(float page_scale_factor) override;\n'
     '\n'),
  ('ui/views/controls/webview/webview.h',
     '  bool lock_child_ax_tree_id_override_ = false;\n'
     '  std::string host_node_replacement_id_;\n',
     '  bool lock_child_ax_tree_id_override_ = false;\n'
     '  float bluelium_page_scale_ = 1.f;\n'
     '  std::string host_node_replacement_id_;\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.css',
     '\n'
     '#knob {\n'
     '  /* Distance between knob center to the edge of the control is the same\n'
     '     for both checked and unchecked. */\n'
     '  --cr-toggle-knob-center-edge-distance_: calc(\n'
     '      var(--bluelium-toggle-knob-inset) +\n'
     '      0.5 * var(--bluelium-toggle-knob-width));\n'
     '\n'
     '  /* Direction for on/off states\n'
     "      - +1 means 'off' to the left, 'on' to the right, used in LTR.\n"
     "      - -1 means 'off' to the right, 'on' to the left, used in RTL. */\n"
     '  --cr-toggle-knob-direction_: 1;\n'
     '\n'
     '  /* Absolute distance from the center position to either left or\n'
     '     right. */\n'
     '  --cr-toggle-knob-travel-distance_: calc(\n'
     '      0.5 * var(--cr-toggle-bar-width) -\n'
     '      var(--cr-toggle-knob-center-edge-distance_));\n'
     '\n'
     '  /* Positions in the horizontal (x-axis) dimension that the knob can be\n'
     '    in. The center position is only used for calculations, and is never\n'
     '    presented to the user. */\n'
     '  --cr-toggle-knob-position-center_: calc(\n'
     '      0.5 * var(--cr-toggle-bar-width) + -50%);\n'
     '  --cr-toggle-knob-position-start_: calc(\n'
     '      var(--cr-toggle-knob-position-center_) -\n'
     '      var(--cr-toggle-knob-direction_) *\n'
     '      var(--cr-toggle-knob-travel-distance_));\n'
     '  --cr-toggle-knob-position-end_: calc(\n'
     '      var(--cr-toggle-knob-position-center_) +\n'
     '      var(--cr-toggle-knob-direction_) *\n'
     '      var(--cr-toggle-knob-travel-distance_));\n'
     '\n'
     '  background-color: var(--cr-toggle-unchecked-button-color);\n'
     '  box-shadow: none;\n'
     '  display: block;\n'
     '  height: var(--cr-toggle-knob-diameter);\n'
     '  position: absolute;\n'
     '  top: 50%;\n'
     '  transform: translate(var(--cr-toggle-knob-position-start_), -50%);\n'
     "  /* Bluelium : rond au repos, pilule à l'appui et en trajet. */\n"
     '  border-radius: 8px;\n'
     '  transition: transform 160ms ease-out, width 160ms ease-out;\n'
     '  animation: bluelium-toggle-off 420ms ease-out;\n'
     '  width: var(--bluelium-toggle-knob-width);\n'
     '  z-index: 1;\n',
     '\n'
     '/* Bluelium : les deux bords du bouton avancent chacun à son rythme. Celui de\n'
     "   tête part le premier, l'autre le rattrape : la pilule s'étire, puis se\n"
     "   referme en rond, d'un seul mouvement. Mêmes courbes que toggle_button.cc. */\n"
     '#knob {\n'
     '  --bluelium-toggle-lead: 420ms cubic-bezier(.2, .8, .2, 1);\n'
     '  --bluelium-toggle-trail: 420ms cubic-bezier(.55, 0, .15, 1);\n'
     '  --bluelium-toggle-far: calc(var(--cr-toggle-bar-width) -\n'
     '      var(--bluelium-toggle-knob-inset) - var(--bluelium-toggle-knob-width));\n'
     '\n'
     '  background-color: var(--cr-toggle-unchecked-button-color);\n'
     '  border-radius: 8px;\n'
     '  box-shadow: none;\n'
     '  display: block;\n'
     '  height: var(--cr-toggle-knob-diameter);\n'
     '  inset-inline-end: var(--bluelium-toggle-far);\n'
     '  inset-inline-start: var(--bluelium-toggle-knob-inset);\n'
     '  position: absolute;\n'
     '  top: calc(50% - 0.5 * var(--cr-toggle-knob-diameter));\n'
     '  z-index: 1;\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.css',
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
     '  }\n',
     '  background-color: var(--cr-toggle-checked-button-color);\n'
     '  inset-inline-end: var(--bluelium-toggle-knob-inset);\n'
     '  inset-inline-start: var(--bluelium-toggle-far);\n'
     '}\n'
     '\n'
     '/* Rien ne bouge avant le premier geste, ni au chargement de la page. */\n'
     ':host([bluelium-live]) #knob {\n'
     '  transition: inset-inline-start 180ms cubic-bezier(.2, .8, .2, 1),\n'
     '      inset-inline-end 180ms cubic-bezier(.2, .8, .2, 1);\n'
     '}\n'
     '\n'
     ':host([bluelium-toggled]:not(:active)) #knob {\n'
     '  animation: bluelium-toggle-off 420ms;\n'
     '  transition: inset-inline-start var(--bluelium-toggle-lead),\n'
     '      inset-inline-end var(--bluelium-toggle-trail);\n'
     '}\n'
     '\n'
     ':host([bluelium-toggled][checked]:not(:active)) #knob {\n'
     '  animation-name: bluelium-toggle-on;\n'
     '  transition: inset-inline-start var(--bluelium-toggle-trail),\n'
     '      inset-inline-end var(--bluelium-toggle-lead);\n'
     '}\n'
     '\n'
     "/* Un peu plus fine en chemin. Deux noms : l'animation repart à chaque fois. */\n"
     '@keyframes bluelium-toggle-on {\n'
     '  0%,\n'
     '  100% {\n'
     '    animation-timing-function: ease-in-out;\n'
     '    scale: 1 1;\n'
     '  }\n'
     '  35% {\n'
     '    animation-timing-function: ease-in-out;\n'
     '    scale: 1 .875;\n'
     '  }\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.css',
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
     "/* Pas d'étirement au premier affichage de la page. */\n"
     ':host(:not([bluelium-toggled])) #knob {\n'
     '  animation: none;\n'
     '}\n',
     '@keyframes bluelium-toggle-off {\n'
     '  0%,\n'
     '  100% {\n'
     '    animation-timing-function: ease-in-out;\n'
     '    scale: 1 1;\n'
     '  }\n'
     '  35% {\n'
     '    animation-timing-function: ease-in-out;\n'
     '    scale: 1 .875;\n'
     '  }\n'
     '}\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.css',
     '    animation: none !important;\n'
     '    transition: none !important;\n'
     '  }\n'
     '}\n'
     '\n'
     ':host-context([dir=rtl]) #knob {\n'
     '  left: 0;\n'
     "  /* Flip the knob's on/off direction for RTL */\n"
     '  --cr-toggle-knob-direction_: -1;\n'
     '}\n'
     '\n'
     '/* Bluelium : plat, pas de halo ni de teinte au survol. */\n',
     '    animation: none !important;\n'
     '    transition: none !important;\n'
     '  }\n'
     '}\n'
     '\n'
     '/* Bluelium : plat, pas de halo ni de teinte au survol. */\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.ts',
     '    this.setPointerCapture(e.pointerId);\n'
     '    this.pointerDownX_ = e.clientX;\n',
     '    this.setPointerCapture(e.pointerId);\n'
     "    this.setAttribute('bluelium-live', '');  // Bluelium : formes animées\n"
     '    this.pointerDownX_ = e.clientX;\n'),
  ('ui/webui/resources/cr_elements/cr_toggle/cr_toggle.ts',
     "    this.setAttribute('bluelium-toggled', '');  // Bluelium\n"
     '\n',
     "    this.setAttribute('bluelium-toggled', '');  // Bluelium\n"
     '    // Bluelium : retour haptique, là où la page sait le demander.\n'
     "    if (isMac && !fromKeyboard && window.location.host === 'settings') {\n"
     '      (window as unknown as {chrome: {send: (message: string) => void}})\n'
     "          .chrome.send('blueliumHaptic');\n"
     '    }\n'
     '\n'),
]

# Un build Windows repris depuis un arbre d'avant cette spec les rejoue.
REPRISE = EDITS
