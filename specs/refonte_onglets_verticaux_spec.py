"""Bluelium : onglets verticaux, épingles pleines, groupes en carte teintée.

S'applique après finitions.
"""

NEW_FILES = {
}

EDITS = [
  ('chrome/browser/ui/views/frame/BUILD.gn',
     '    "//chrome/browser/ui/views/animations",\n'
     '    "//chrome/browser/ui/views/tabs/common:impl",\n',
     '    "//chrome/browser/ui/views/animations",\n'
     '    "//chrome/browser/ui/views/glyphe:profile_row",\n'
     '    "//chrome/browser/ui/views/tabs/common:impl",\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.cc',
     '#include "chrome/browser/ui/views/frame/tab_strip_region_view.h"\n'
     '#include "chrome/browser/ui/views/tabs/common/pinned_tab_container_view.h"\n',
     '#include "chrome/browser/ui/views/frame/tab_strip_region_view.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_profile_row.h"\n'
     '#include "chrome/browser/ui/views/tabs/common/pinned_tab_container_view.h"\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.cc',
     '      content_area_view_->AddChildView(std::make_unique<views::View>());\n'
     '\n',
     '      content_area_view_->AddChildView(std::make_unique<views::View>());\n'
     '\n'
     '  // Bluelium : le profil ouvert, sous les onglets.\n'
     '  profile_row_ = content_area_view_->AddChildView(\n'
     '      std::make_unique<glyphe::ProfileRow>(browser_view->browser()));\n'
     '  profile_row_->SetProperty(\n'
     '      views::kFlexBehaviorKey,\n'
     '      views::FlexSpecification(views::MinimumFlexSizeRule::kPreferred,\n'
     '                               views::MaximumFlexSizeRule::kPreferred));\n'
     '  profile_row_->SetProperty(\n'
     '      views::kMarginsKey,\n'
     '      gfx::Insets::TLBR(kBottomContainerGap, region_horizontal_padding, 0,\n'
     '                        region_horizontal_padding));\n'
     '\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.cc',
     '\n'
     '  if (tab_strip_view()) {\n',
     '\n'
     '  profile_row_->SetCollapsed(collapsed);\n'
     '\n'
     '  if (tab_strip_view()) {\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.cc',
     '      bottom_button_container_->GetMinimumSize().height() -\n'
     '      GetLayoutConstant(\n',
     '      bottom_button_container_->GetMinimumSize().height() -\n'
     '      (profile_row_->GetVisible()\n'
     '           ? profile_row_->height() + kBottomContainerGap\n'
     '           : 0) -\n'
     '      GetLayoutConstant(\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.h',
     '#include "ui/views/layout/delegating_layout_manager.h"\n'
     '\n',
     '#include "ui/views/layout/delegating_layout_manager.h"\n'
     '\n'
     'namespace glyphe {\n'
     'class ProfileRow;\n'
     '}\n'
     '\n'),
  ('chrome/browser/ui/views/frame/vertical_tab_strip_region_view.h',
     '  raw_ptr<views::View> gemini_button_ = nullptr;\n'
     '  raw_ptr<views::ResizeArea> resize_area_ = nullptr;\n',
     '  raw_ptr<views::View> gemini_button_ = nullptr;\n'
     '  // Bluelium : profil ouvert, en bas de la colonne.\n'
     '  raw_ptr<glyphe::ProfileRow> profile_row_ = nullptr;\n'
     '  raw_ptr<views::ResizeArea> resize_area_ = nullptr;\n'),
  ('chrome/browser/ui/views/tabs/common/pinned_tab_container_view.cc',
     '// The outline around the pins of the vertical tab strip.\n'
     'constexpr int kBorderThickness = 1;\n'
     'constexpr int kBorderPadding = 2;\n'
     '\n',
     '// The outline around the pins of the vertical tab strip.\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/pinned_tab_container_view.cc',
     '  if (orientation_ == TabStripOrientation::kVertical) {\n'
     '    // The pins are outlined like the contents of the window. The outline\n'
     '    // follows the corners of the pins inside it.\n'
     '    const int corner_radius =\n'
     '        GetLayoutConstant(LayoutConstant::kVerticalTabCornerRadius) +\n'
     '        kBorderPadding + kBorderThickness;\n'
     '    SetBorder(views::CreatePaddedBorder(\n'
     '        views::CreateRoundedRectBorder(kBorderThickness, corner_radius,\n'
     '                                       kColorToolbarContentAreaSeparator),\n'
     '        gfx::Insets(kBorderPadding)));\n'
     '\n'
     '    auto* state_controller =\n',
     '  if (orientation_ == TabStripOrientation::kVertical) {\n'
     '    // Bluelium : chaque épinglé est une tuile, sans cadre autour.\n'
     '    auto* state_controller =\n'),
  ('chrome/browser/ui/views/tabs/common/pinned_tab_container_view.h',
     '\n'
     '  static constexpr int kTabPadding = 2;\n'
     '\n'
     '  // The minimum width of a pin in the uncollapsed vertical tab strip.\n'
     '  static constexpr int kUncollapsedTabMinWidth = 42;\n'
     '\n',
     '\n'
     '  static constexpr int kTabPadding = 4;  // Bluelium\n'
     '\n'
     '  // The minimum width of a pin in the uncollapsed vertical tab strip.\n'
     '  static constexpr int kUncollapsedTabMinWidth = 38;\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.cc',
     '#include "ui/views/layout/layout_types.h"\n'
     '#include "ui/views/view.h"\n',
     '#include "ui/views/layout/layout_types.h"\n'
     '#include "ui/views/style/typography.h"\n'
     '#include "ui/views/view.h"\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.cc',
     '\n'
     'TabGroupHeaderView::TabGroupHeaderView(\n',
     '\n'
     'bool TabGroupHeaderView::Delegate::UsesTintedCard() const {\n'
     '  return false;\n'
     '}\n'
     '\n'
     'TabGroupHeaderView::TabGroupHeaderView(\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.cc',
     '  SetNotifyEnterExitOnChild(true);\n'
     '\n',
     '  SetNotifyEnterExitOnChild(true);\n'
     '\n'
     '  if (orientation_ == TabStripOrientation::kVertical) {\n'
     '    group_header_label_->SetTextStyle(views::style::STYLE_BODY_3_BOLD);\n'
     '  }\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.cc',
     '  }\n'
     '  return color_utils::GetColorWithMaxContrast(GetBackgroundColor());\n',
     '  }\n'
     '  if (delegate_->UsesTintedCard()) {\n'
     '    const bool frame_active = GetWidget() && GetWidget()->ShouldPaintAsActive();\n'
     '    return GetColorProvider()->GetColor(\n'
     '        frame_active ? kColorTabForegroundInactiveFrameActive\n'
     '                     : kColorTabForegroundInactiveFrameInactive);\n'
     '  }\n'
     '  return color_utils::GetColorWithMaxContrast(GetBackgroundColor());\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.cc',
     'void TabGroupHeaderView::UpdateBackground() {\n'
     '  if (!GetColorProvider()) {\n'
     '    return;\n',
     'void TabGroupHeaderView::UpdateBackground() {\n'
     '  if (!GetColorProvider()) {\n'
     '    return;\n'
     '  }\n'
     '  if (delegate_->UsesTintedCard()) {\n'
     '    SetBackground(nullptr);  // Bluelium\n'
     '    return;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_header_view.h',
     '    virtual bool CanShowEditorBubbleButton() const = 0;\n'
     '    virtual HorizontalTabClosingHelper* GetTabClosingHelper() const = 0;\n',
     '    virtual bool CanShowEditorBubbleButton() const = 0;\n'
     '    // Bluelium : le nom est écrit sur la carte teintée du groupe, sans pastille.\n'
     '    virtual bool UsesTintedCard() const;\n'
     '    virtual HorizontalTabClosingHelper* GetTabClosingHelper() const = 0;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.cc',
     '#include "chrome/browser/ui/tabs/tab_group_data.h"\n'
     '#include "chrome/browser/ui/tabs/tab_style.h"\n',
     '#include "chrome/browser/ui/tabs/tab_group_data.h"\n'
     '#include "chrome/browser/ui/tabs/tab_group_theme.h"\n'
     '#include "chrome/browser/ui/tabs/tab_style.h"\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.cc',
     '#include "ui/base/models/list_selection_model.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/rect.h"\n'
     '#include "ui/views/controls/button/label_button.h"\n',
     '#include "ui/base/models/list_selection_model.h"\n'
     '#include "ui/color/color_provider.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'
     '#include "ui/gfx/geometry/rect.h"\n'
     '#include "ui/views/background.h"\n'
     '#include "ui/views/controls/button/label_button.h"\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.cc',
     '  group_line_->SchedulePaint();\n'
     '\n',
     '  group_line_->SchedulePaint();\n'
     '  UpdateTintedCard();\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.cc',
     '    BrowserAnimationUpdate status) {\n'
     '  const FocusTransitionRole role = GetFocusTransitionRole();\n',
     '    BrowserAnimationUpdate status) {\n'
     '  UpdateTintedCard();\n'
     '  const FocusTransitionRole role = GetFocusTransitionRole();\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.cc',
     '    tabs::VerticalTabStripCollapseState state) {\n'
     '  InvalidateLayout();\n'
     '}\n',
     '    tabs::VerticalTabStripCollapseState state) {\n'
     '  OnDataChanged();\n'
     '  InvalidateLayout();\n'
     '}\n'
     '\n'
     'bool TabGroupView::UsesTintedCard() const {\n'
     '  return IsValid() && orientation_ == TabStripOrientation::kVertical &&\n'
     '         !is_ephemeral_ && !ShouldUseFocusedHeaderStyle() &&\n'
     '         GetTabStripCollapseState() ==\n'
     '             tabs::VerticalTabStripCollapseState::kExpanded;\n'
     '}\n'
     '\n'
     'void TabGroupView::UpdateTintedCard() {\n'
     '  if (!UsesTintedCard() || !GetColorProvider() || !GetWidget()) {\n'
     '    SetBackground(nullptr);\n'
     '    return;\n'
     '  }\n'
     '  const SkColor color = GetColorProvider()->GetColor(GetTabGroupTabStripColorId(\n'
     '      tab_group_visual_data_.color(), GetWidget()->ShouldPaintAsActive()));\n'
     '  SetBackground(\n'
     '      views::CreateRoundedRectBackground(SkColorSetA(color, 0x29), 10));\n'
     '}\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.h',
     ' public:\n'
     '  static constexpr int kTabLeadingPadding = 6;\n'
     '  static constexpr int kFocusSwitchSlideOffset = 12;\n',
     ' public:\n'
     '  static constexpr int kTabLeadingPadding = 4;  // Bluelium\n'
     '  static constexpr int kFocusSwitchSlideOffset = 12;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.h',
     '  bool CanShowEditorBubbleButton() const override;\n'
     '  HorizontalTabClosingHelper* GetTabClosingHelper() const override;\n',
     '  bool CanShowEditorBubbleButton() const override;\n'
     '  bool UsesTintedCard() const override;\n'
     '  HorizontalTabClosingHelper* GetTabClosingHelper() const override;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view.h',
     '  bool ShouldShowGroupLine() const;\n'
     '  bool ShouldShowUnfocusButton() const;\n',
     '  bool ShouldShowGroupLine() const;\n'
     '  // Bluelium : fond teinté du groupe dans la colonne verticale.\n'
     '  void UpdateTintedCard();\n'
     '  bool ShouldShowUnfocusButton() const;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     'constexpr int kGroupLineCollapsedLeadingPadding = 2;\n'
     'constexpr int kGroupHeaderHeight = 26;\n'
     'constexpr int kGroupHeaderVerticalMargin = 3;\n'
     'constexpr int kFocusedHeadersGap = 2;\n',
     'constexpr int kGroupLineCollapsedLeadingPadding = 2;\n'
     '// Bluelium : carte teintée, marge de 4, nom de 22.\n'
     'constexpr int kGroupHeaderHeight = 22;\n'
     'constexpr int kGroupHeaderVerticalMargin = 4;\n'
     'constexpr int kFocusedHeadersGap = 2;\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '        GetLayoutConstant(LayoutConstant::kVerticalTabStripHorizontalPadding));\n'
     '  }\n'
     '\n',
     '        GetLayoutConstant(LayoutConstant::kVerticalTabStripHorizontalPadding));\n'
     '  }\n'
     '  // Marge à droite, la même que celle des onglets du groupe.\n'
     '  const int trailing_margin =\n'
     '      tab_strip_collapse_state ==\n'
     '                  tabs::VerticalTabStripCollapseState::kExpanded &&\n'
     '              !TabGroupView().is_ephemeral()\n'
     '          ? gfx::Tween::LinearIntValueBetween(\n'
     '                focus_progress, TabGroupView::kTabLeadingPadding, 0)\n'
     '          : 0;\n'
     '  if (trailing_margin > 0) {\n'
     '    header_bounds.set_x(trailing_margin);\n'
     '  }\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '  if (size_bounds.width().is_bounded()) {\n'
     '    header_bounds.set_width(size_bounds.width().value() - header_bounds.x());\n'
     '  }\n',
     '  if (size_bounds.width().is_bounded()) {\n'
     '    header_bounds.set_width(size_bounds.width().value() - header_bounds.x() -\n'
     '                            trailing_margin);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '        header_bounds.height() +\n'
     '        scale_for_ephemeral(kGroupHeaderVerticalMargin + kTabVerticalPadding);\n'
     '    width = std::max(width, header_bounds.width() + header_bounds.x());\n'
     '  }\n',
     '        header_bounds.height() +\n'
     '        scale_for_ephemeral(kTabVerticalPadding);\n'
     '    width = std::max(\n'
     '        width, header_bounds.width() + header_bounds.x() + trailing_margin);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '    if (size_bounds.width().is_bounded()) {\n'
     '      bounds.set_width(size_bounds.width().value() - base_child_x);\n'
     '    }\n'
     '    layouts.child_layouts.emplace_back(child, child->GetVisible(), bounds);\n'
     '    height += bounds.height() + kTabVerticalPadding;\n'
     '    width = std::max(width, bounds.width() + base_child_x);\n'
     '  }\n',
     '    if (size_bounds.width().is_bounded()) {\n'
     '      bounds.set_width(size_bounds.width().value() - base_child_x -\n'
     '                       trailing_margin);\n'
     '    }\n'
     '    layouts.child_layouts.emplace_back(child, child->GetVisible(), bounds);\n'
     '    height += bounds.height() + kTabVerticalPadding;\n'
     '    width = std::max(width, bounds.width() + base_child_x + trailing_margin);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '  }\n'
     '  const bool show_group_line = TabGroupView().ShouldShowGroupLine();\n'
     '  if (TabGroupView().group_line_) {\n',
     '  }\n'
     '  // La carte teintée remplace le trait, sauf quand la colonne est repliée.\n'
     '  const bool show_group_line =\n'
     '      TabGroupView().ShouldShowGroupLine() && !TabGroupView().UsesTintedCard();\n'
     '  if (TabGroupView().group_line_) {\n'),
  ('chrome/browser/ui/views/tabs/common/tab_group_view_vertical_layout.cc',
     '  if (!is_group_collapsed) {\n'
     '    height += scale_for_ephemeral(kTabVerticalPadding);\n'
     '  }\n',
     '  if (!is_group_collapsed) {\n'
     '    height += scale_for_ephemeral(kGroupHeaderVerticalMargin);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/common/tab_view_vertical_layout.cc',
     '  const int height = GetLayoutConstant(\n'
     '      TabView().pinned_ ? LayoutConstant::kVerticalTabPinnedHeight\n'
     '                        : LayoutConstant::kVerticalTabHeight);\n'
     '  views::ProposedLayout layouts;\n',
     '  const int height = GetLayoutConstant(\n'
     '      // Bluelium : colonne repliée, les épinglés gardent la case des onglets.\n'
     '      TabView().pinned_ && !TabView().collapsed_\n'
     '          ? LayoutConstant::kVerticalTabPinnedHeight\n'
     '          : LayoutConstant::kVerticalTabHeight);\n'
     '  views::ProposedLayout layouts;\n'),
  ('chrome/browser/ui/views/tabs/common/vertical_tab_style_views.cc',
     '\n'
     '#include "chrome/browser/ui/views/helium/native_frame_materials.h"\n',
     '\n'
     '#include "chrome/browser/ui/color/chrome_color_id.h"\n'
     '#include "chrome/browser/ui/views/helium/native_frame_materials.h"\n'),
  ('chrome/browser/ui/views/tabs/common/vertical_tab_style_views.cc',
     '\n'
     '  if (ShouldPaintTabBackgroundColor(selection_state, fill_id.has_value(),\n',
     '\n'
     '  // Bluelium : un épinglé est une tuile, visible même au repos.\n'
     '  if (delegate_->IsPinned() &&\n'
     '      selection_state == TabStyle::TabSelectionState::kInactive) {\n'
     '    if (const auto* color_provider =\n'
     '            delegate_->GetView()->GetColorProvider()) {\n'
     '      cc::PaintFlags tile;\n'
     '      tile.setAntiAlias(true);\n'
     '      tile.setColor(SkColorSetA(\n'
     '          color_provider->GetColor(kColorTabForegroundInactiveFrameActive),\n'
     '          0x14));\n'
     '      canvas->DrawRect(gfx::ScaleToEnclosingRect(\n'
     '                           delegate_->GetView()->GetLocalBounds(), scale),\n'
     '                       tile);\n'
     '    }\n'
     '  }\n'
     '\n'
     '  if (ShouldPaintTabBackgroundColor(selection_state, fill_id.has_value(),\n'),
  ('chrome/browser/ui/views/tabs/common/vertical_tab_style_views.cc',
     'SkScalar VerticalTabStyleViews::GetCornerRadius() const {\n'
     '  return SkIntToScalar(\n',
     'SkScalar VerticalTabStyleViews::GetCornerRadius() const {\n'
     "  // Bluelium : 6 dans la carte d'un groupe (10 - 4), 10 sinon.\n"
     '  if (delegate_->GetGroup().has_value() && !delegate_->IsSplit()) {\n'
     '    return SkIntToScalar(6);\n'
     '  }\n'
     '  return SkIntToScalar(\n'),
]
