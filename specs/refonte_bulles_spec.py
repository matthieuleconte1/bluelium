"""Bluelium : bulles de traduction, d'infos du site, d'extensions et de profil,
aperçu d'onglet au survol.

S'applique après finitions.
"""

NEW_FILES = {
  'chrome/app/vector_icons/glyphe_pin.icon': (
     '// Bluelium : epingle (specs/icons_spec.py).\n'
     'CANVAS_DIMENSIONS, 24,\n'
     'STROKE, 1.8f,\n'
     'MOVE_TO, 9, 4,\n'
     'R_H_LINE_TO, 6,\n'
     'R_LINE_TO, -0.8f, 6,\n'
     'R_LINE_TO, 3.3f, 3.2f,\n'
     'H_LINE_TO, 6.5f,\n'
     'LINE_TO, 9.8f, 10,\n'
     'CLOSE,\n'
     'MOVE_TO, 12, 13.2f,\n'
     'V_LINE_TO, 20\n'),
  'chrome/app/vector_icons/glyphe_pin_filled.icon': (
     '// Bluelium : épingle pleine (extension visible dans la barre).\n'
     'CANVAS_DIMENSIONS, 24,\n'
     'MOVE_TO, 9, 4,\n'
     'R_H_LINE_TO, 6,\n'
     'R_LINE_TO, -0.8f, 6,\n'
     'R_LINE_TO, 3.3f, 3.2f,\n'
     'H_LINE_TO, 6.5f,\n'
     'LINE_TO, 9.8f, 10,\n'
     'CLOSE,\n'
     'NEW_PATH,\n'
     'STROKE, 1.8f,\n'
     'MOVE_TO, 9, 4,\n'
     'R_H_LINE_TO, 6,\n'
     'R_LINE_TO, -0.8f, 6,\n'
     'R_LINE_TO, 3.3f, 3.2f,\n'
     'H_LINE_TO, 6.5f,\n'
     'LINE_TO, 9.8f, 10,\n'
     'CLOSE,\n'
     'MOVE_TO, 12, 13.2f,\n'
     'V_LINE_TO, 20\n'),
}

EDITS = [
  ('chrome/app/vector_icons/BUILD.gn',
     '    "info_old.icon",\n'
     '    "input.icon",\n',
     '    "info_old.icon",\n'
     '    "glyphe_pin.icon",\n'
     '    "glyphe_pin_filled.icon",\n'
     '    "input.icon",\n'),
  ('chrome/browser/ui/views/extensions/BUILD.gn',
     '    "//chrome/browser/ui/views:bubble_menu_item_factory",\n'
     '    "//chrome/browser/ui/views:layout_provider",\n'
     '    "//chrome/browser/ui/views/controls",\n'
     '    "//components/vector_icons",\n'
     '    "//extensions/common",\n',
     '    "//chrome/browser/ui/views:bubble_menu_item_factory",\n'
     '    "//chrome/browser/ui/views:layout_provider",\n'
     '    "//chrome/browser/ui/views/controls",\n'
     '    "//chrome/browser/ui/views/glyphe:controls",  # Bluelium\n'
     '    "//components/vector_icons",\n'
     '    "//extensions/common",\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_button.cc',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/button/button.h"\n',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/highlight_path_generator.h"\n'
     '#include "ui/views/controls/button/button.h"\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_button.cc',
     '    // horizontal insets was previously added to the parent view.\n'
     '    const int vertical_inset =\n'
     '        provider->GetDistanceMetric(DISTANCE_EXTENSIONS_MENU_BUTTON_MARGIN) -\n'
     '        provider->GetDistanceMetric(DISTANCE_EXTENSIONS_MENU_ICON_SPACING);\n'
     '    SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(vertical_inset, 0)));\n'
     '}\n',
     '    // horizontal insets was previously added to the parent view.\n'
     "    // Bluelium : ligne de 38, survol au rayon 10. L'icône de 16 est centrée\n"
     '    // dans une image de 28 : 4 + 6 donnent les 10 de marge.\n'
     '    SetBorder(views::CreateEmptyBorder(\n'
     '        gfx::Insets::TLBR((38 - icon_size) / 2, 4, (38 - icon_size) / 2, 4)));\n'
     '    SetImageLabelSpacing(4);\n'
     '    views::InstallRoundRectHighlightPathGenerator(this, gfx::Insets(), 10);\n'
     '}\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '#include "ui/color/color_id.h"\n'
     '#include "ui/gfx/paint_vector_icon.h"\n',
     '#include "ui/color/color_id.h"\n'
     '#include "ui/compositor/layer.h"\n'
     '#include "ui/gfx/paint_vector_icon.h"\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/button/menu_button_controller.h"\n',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/highlight_path_generator.h"\n'
     '#include "ui/views/controls/button/menu_button_controller.h"\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '  }\n'
     '};\n'
     '\n',
     '  }\n'
     '\n'
     "  // Bluelium : le bouton ⋯ n'apparaît qu'au survol de la ligne ou au clavier.\n"
     '  void OnFocus() override {\n'
     '    HoverButton::OnFocus();\n'
     '    UpdateOpacity();\n'
     '  }\n'
     '  void OnBlur() override {\n'
     '    HoverButton::OnBlur();\n'
     '    UpdateOpacity();\n'
     '  }\n'
     '  void UpdateOpacity() {\n'
     '    if (GetID() == EXTENSION_CONTEXT_MENU && layer()) {\n'
     '      layer()->SetOpacity(HasFocus() || (parent() && parent()->IsMouseHovered())\n'
     '                              ? 1.0f\n'
     '                              : 0.0f);\n'
     '    }\n'
     '  }\n'
     '};\n'
     '\n'
     '// Bluelium : boutons de 30 au rayon 10, icône de 18.\n'
     'constexpr int kGlypheIconSize = 18;\n'
     'constexpr int kGlypheIconInset = 6;\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '      extensions_features::kExtensionsMenuAccessControl));\n'
     '\n'
     '  const int icon_size = ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '      DISTANCE_EXTENSIONS_MENU_BUTTON_ICON_SIZE);\n'
     '\n',
     '      extensions_features::kExtensionsMenuAccessControl));\n'
     '\n'
     '  const int icon_size = kGlypheIconSize;  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '          .SetOrientation(views::LayoutOrientation::kHorizontal)\n'
     '          .SetIgnoreDefaultMainAxisMargins(true)\n',
     '          .SetOrientation(views::LayoutOrientation::kHorizontal)\n'
     '          .SetCrossAxisAlignment(views::LayoutAlignment::kCenter)  // Bluelium\n'
     '          .SetInteriorMargin(gfx::Insets::TLBR(0, 0, 0, 4))\n'
     '          .SetIgnoreDefaultMainAxisMargins(true)\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '                  .SetID(EXTENSION_CONTEXT_MENU)\n'
     '                  .SetBorder(views::CreateEmptyBorder(\n'
     '                      ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '                          DISTANCE_EXTENSIONS_MENU_BUTTON_MARGIN)))\n'
     '                  .SetTooltipText(l10n_util::GetStringUTF16(\n',
     '                  .SetID(EXTENSION_CONTEXT_MENU)\n'
     '                  .SetBorder(views::CreateEmptyBorder(kGlypheIconInset))\n'
     '                  .SetTooltipText(l10n_util::GetStringUTF16(\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '            .SetID(EXTENSION_PINNING)\n'
     '            .SetBorder(views::CreateEmptyBorder(\n'
     '                ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '                    DISTANCE_EXTENSIONS_MENU_BUTTON_MARGIN))),\n'
     '        index);\n',
     '            .SetID(EXTENSION_PINNING)\n'
     '            .SetBorder(views::CreateEmptyBorder(kGlypheIconInset)),\n'
     '        index);\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '  SetupContextMenuButton();\n'
     '}\n',
     '  SetupContextMenuButton();\n'
     '\n'
     '  // Bluelium\n'
     '  for (HoverButton* button : {pin_button_.get(), context_menu_button_.get()}) {\n'
     '    if (button) {\n'
     '      views::InstallRoundRectHighlightPathGenerator(button, gfx::Insets(), 10);\n'
     '    }\n'
     '  }\n'
     '  context_menu_button_->SetPaintToLayer();\n'
     '  context_menu_button_->layer()->SetFillsBoundsOpaquely(false);\n'
     '  context_menu_button_->layer()->SetOpacity(0.0f);\n'
     '}\n'
     '\n'
     'void ExtensionMenuItemView::OnMouseEntered(const ui::MouseEvent& event) {\n'
     '  views::FlexLayoutView::OnMouseEntered(event);\n'
     '  context_menu_button_->layer()->SetOpacity(1.0f);\n'
     '}\n'
     '\n'
     'void ExtensionMenuItemView::OnMouseExited(const ui::MouseEvent& event) {\n'
     '  views::FlexLayoutView::OnMouseExited(event);\n'
     '  context_menu_button_->layer()->SetOpacity(\n'
     '      IsMouseHovered() || context_menu_button_->HasFocus() ? 1.0f : 0.0f);\n'
     '}\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.cc',
     '  // Update the icon based on whether the extension is pinned.\n'
     '  const gfx::VectorIcon& icon =\n'
     '      is_pinned\n'
     '          ? features::IsRoundedIconsEnabled() ? kKeepOffIcon : kKeepOffOldIcon\n'
     '      : features::IsRoundedIconsEnabled() ? kKeepIcon\n'
     '                                          : kKeepOldIcon;\n'
     '  const ui::ColorId icon_color_id =\n'
     '      is_pinned ? kColorExtensionMenuPinButtonIcon : kColorExtensionMenuIcon;\n'
     '  const ui::ColorId disabled_icon_color_id =\n'
     '      is_pinned ? kColorExtensionMenuPinButtonIconDisabled\n'
     '                : kColorExtensionMenuIconDisabled;\n'
     '  const int icon_size = ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '      DISTANCE_EXTENSIONS_MENU_BUTTON_ICON_SIZE);\n'
     '\n',
     '  // Update the icon based on whether the extension is pinned.\n'
     "  // Bluelium : l'épingle pleine, à l'accent, dit ce qui reste dans la barre.\n"
     '  const gfx::VectorIcon& icon =\n'
     '      is_pinned ? kGlyphePinFilledIcon : kGlyphePinIcon;\n'
     '  const ui::ColorId icon_color_id =\n'
     '      is_pinned ? ui::kColorSysPrimary : ui::kColorSysOnSurfaceSubtle;\n'
     '  const ui::ColorId disabled_icon_color_id =\n'
     '      is_pinned ? kColorExtensionMenuPinButtonIconDisabled\n'
     '                : kColorExtensionMenuIconDisabled;\n'
     '  const int icon_size = kGlypheIconSize;  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_item_view.h',
     '  ~ExtensionMenuItemView() override;\n'
     '\n',
     '  ~ExtensionMenuItemView() override;\n'
     '\n'
     '  // Bluelium : montre le bouton ⋯ au survol de la ligne.\n'
     '  void OnMouseEntered(const ui::MouseEvent& event) override;\n'
     '  void OnMouseExited(const ui::MouseEvent& event) override;\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '#include "chrome/browser/ui/views/extensions/extensions_menu_item_view.h"\n'
     '#include "chrome/grit/generated_resources.h"\n',
     '#include "chrome/browser/ui/views/extensions/extensions_menu_item_view.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_controls.h"\n'
     '#include "chrome/grit/generated_resources.h"\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/label.h"\n',
     '#include "ui/views/border.h"\n'
     '#include "ui/views/controls/highlight_path_generator.h"\n'
     '#include "ui/views/controls/label.h"\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '  }\n'
     '  set_margins(gfx::Insets(0));\n'
     '\n'
     '  SetButtons(static_cast<int>(ui::mojom::DialogButton::kNone));\n'
     '  SetShowCloseButton(true);\n'
     '  SetTitle(IDS_EXTENSIONS_MENU_TITLE);\n',
     '  }\n'
     '  set_margins(gfx::Insets(glyphe::kSurfacePadding));  // Bluelium\n'
     '\n'
     '  SetButtons(static_cast<int>(ui::mojom::DialogButton::kNone));\n'
     '  // Bluelium : titre dans la surface, comme la première ligne.\n'
     '  SetShowCloseButton(false);\n'
     '  SetShowTitle(false);\n'
     '  SetTitle(IDS_EXTENSIONS_MENU_TITLE);\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '\n'
     '  auto extension_buttons = CreateExtensionButtonsContainer();\n',
     '\n'
     '  auto title = std::make_unique<views::Label>(\n'
     '      l10n_util::GetStringUTF16(IDS_EXTENSIONS_MENU_TITLE),\n'
     '      views::style::CONTEXT_LABEL, views::style::STYLE_BODY_3_BOLD);\n'
     '  title->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '  title->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(6, glyphe::kRowPadding)));\n'
     '  AddChildView(std::move(title));\n'
     '\n'
     '  auto extension_buttons = CreateExtensionButtonsContainer();\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '\n'
     '  AddChildView(std::make_unique<views::Separator>());\n'
     '\n',
     '\n'
     '  AddChildView(glyphe::CreateSeparator());  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '\n'
     '  ChromeLayoutProvider* provider = ChromeLayoutProvider::Get();\n'
     '  views::LayoutProvider* layout_provider = views::LayoutProvider::Get();\n'
     '\n'
     '  const gfx::Insets dialog_insets =\n'
     '      layout_provider->GetInsetsMetric(views::InsetsMetric::INSETS_DIALOG);\n'
     '  // TODO(emiliapaz): Note that `DISTANCE_EXTENSIONS_MENU_ICON_SPACING` relies\n'
     '  // on CreateBubbleMenuItem() using the same inset as\n'
     '  // `DISTANCE_EXTENSIONS_MENU_BUTTON_MARGIN`.\n'
     '  const int icon_spacing =\n'
     '      provider->GetDistanceMetric(DISTANCE_EXTENSIONS_MENU_ICON_SPACING);\n'
     '\n'
     '  footer->SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(\n'
     '      footer->GetInsets().top(), dialog_insets.left() + icon_spacing)));\n'
     '  footer->SetImageLabelSpacing(footer->GetImageLabelSpacing() + icon_spacing);\n'
     '  footer->SetImageModel(views::Button::STATE_NORMAL,\n',
     '\n'
     '  // Bluelium : ligne de 30, même alignement que les extensions.\n'
     '  footer->SetImageModel(views::Button::STATE_NORMAL,\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '                                : vector_icons::kSettingsChromeRefreshOldIcon,\n'
     '                            ui::kColorIcon,\n'
     '                            provider->GetDistanceMetric(\n'
     '                                DISTANCE_EXTENSIONS_MENU_BUTTON_ICON_SIZE)));\n'
     '\n',
     '                                : vector_icons::kSettingsChromeRefreshOldIcon,\n'
     '                            ui::kColorIcon, 16));\n'
     '  footer->SetImageLabelSpacing(10);\n'
     '  footer->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(6, glyphe::kRowPadding)));\n'
     '  views::InstallRoundRectHighlightPathGenerator(footer.get(), gfx::Insets(),\n'
     '                                                glyphe::kControlRadius);\n'
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     'ExtensionsMenuView::CreateExtensionButtonsContainer() {\n'
     '  views::LayoutProvider* layout_provider = views::LayoutProvider::Get();\n'
     '  const gfx::Insets dialog_insets =\n'
     '      layout_provider->GetInsetsMetric(views::InsetsMetric::INSETS_DIALOG);\n'
     '\n'
     '  auto extension_buttons = std::make_unique<views::View>();\n'
     '  extension_buttons->SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
     '      views::BoxLayout::Orientation::kVertical));\n'
     '  // Horizontal dialog margins are added inside the scroll view contents to have\n'
     '  // the scroll bar by the dialog border.\n'
     '  extension_buttons->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(0, dialog_insets.left())));\n'
     '\n'
     '  auto create_section = [&extension_buttons](Section* section) {\n',
     'ExtensionsMenuView::CreateExtensionButtonsContainer() {\n'
     '  auto extension_buttons = std::make_unique<views::View>();\n'
     '  extension_buttons->SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
     '      views::BoxLayout::Orientation::kVertical));\n'
     '  auto create_section = [&extension_buttons](Section* section) {\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '\n'
     '    // Add an emphasized short header explaining the section.\n'
     '    auto header = std::make_unique<views::Label>(\n'
     '        l10n_util::GetStringUTF16(section->header_string_id),\n'
     '        ChromeTextContext::CONTEXT_DIALOG_BODY_TEXT_SMALL,\n'
     '        views::style::STYLE_EMPHASIZED);\n'
     '    header->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '    header->SetBorder(views::CreateEmptyBorder(\n'
     '        gfx::Insets::TLBR(ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '                              views::DISTANCE_CONTROL_LIST_VERTICAL),\n'
     '                          0, 0, 0)));\n'
     '    container->AddChildView(std::move(header));\n'
     '\n'
     '    // Add longer text that explains the section in more detail.\n'
     '    auto description = std::make_unique<views::Label>(\n'
     '        l10n_util::GetStringUTF16(section->description_string_id),\n'
     '        ChromeTextContext::CONTEXT_DIALOG_BODY_TEXT_SMALL,\n'
     '        views::style::STYLE_PRIMARY);\n'
     '    description->SetMultiLine(true);\n'
     '    description->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '    container->AddChildView(std::move(description));\n'
     '\n',
     '\n'
     "    // Bluelium : une seule liste, sans titre par niveau d'accès (le clic droit\n"
     "    // et la bulle du site donnent l'accès de chaque extension).\n"
     '\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '    extensions::SitePermissionsHelper::SiteInteraction site_interaction) {\n'
     '  Section* section = nullptr;\n'
     '  switch (site_interaction) {\n'
     '    case extensions::SitePermissionsHelper::SiteInteraction::kNone:\n'
     '      section = &cant_access_;\n'
     '      break;\n'
     '    case extensions::SitePermissionsHelper::SiteInteraction::kWithheld:\n'
     '    case extensions::SitePermissionsHelper::SiteInteraction::kActiveTab:\n'
     '      section = &wants_access_;\n'
     '      break;\n'
     '    case extensions::SitePermissionsHelper::SiteInteraction::kGranted:\n'
     '      section = &has_access_;\n'
     '      break;\n'
     '  }\n'
     '  CHECK(section, base::NotFatalUntil::M162);\n'
     '  return section;\n'
     '}\n',
     '    extensions::SitePermissionsHelper::SiteInteraction site_interaction) {\n'
     '  // Bluelium : toutes les extensions dans la même liste, par ordre alphabétique.\n'
     '  return &has_access_;\n'
     '}\n'),
  ('chrome/browser/ui/views/extensions/extensions_menu_view.cc',
     '              menu_item->view_model()->GetSiteInteraction(web_contents);\n'
     '          if (site_interaction == section->site_interaction) {\n'
     '            continue;\n',
     '              menu_item->view_model()->GetSiteInteraction(web_contents);\n'
     '          if (GetSectionForSiteInteraction(site_interaction) == section) {\n'
     '            continue;\n'),
  ('chrome/browser/ui/views/page_info/BUILD.gn',
     '    "//chrome/browser/ui/views/frame:browser_view_header",\n'
     '    "//chrome/browser/vr",\n',
     '    "//chrome/browser/ui/views/frame:browser_view_header",\n'
     '    "//chrome/browser/ui/views/glyphe:controls",  # Bluelium\n'
     '    "//chrome/browser/vr",\n'),
  ('chrome/browser/ui/views/page_info/page_info_bubble_view.cc',
     '  CHECK(web_contents(), base::NotFatalUntil::M162);\n'
     '  ChromeLayoutProvider* layout_provider = ChromeLayoutProvider::Get();\n'
     '\n'
     '  // Only set the top margin. The bottom margin is set for each subpage\n'
     '  // separately, depending the content.\n'
     '  const int top_margin =\n'
     '      layout_provider->GetInsetsMetric(views::INSETS_DIALOG).top();\n'
     '  set_margins(gfx::Insets().set_top(top_margin));\n',
     '  CHECK(web_contents(), base::NotFatalUntil::M162);\n'
     '  // Only set the top margin. The bottom margin is set for each subpage\n'
     '  // separately, depending the content.\n'
     '  const int top_margin = 12;  // Bluelium\n'
     '  set_margins(gfx::Insets().set_top(top_margin));\n'),
  ('chrome/browser/ui/views/page_info/page_info_bubble_view.cc',
     '      PageInfoViewFactory::VIEW_ID_PAGE_INFO_CLOSE_BUTTON);\n'
     '  close_button->RequestFocus();\n'
     '}\n',
     '      PageInfoViewFactory::VIEW_ID_PAGE_INFO_CLOSE_BUTTON);\n'
     "  // Bluelium : la vue principale n'a plus de bouton de fermeture.\n"
     '  if (close_button) {\n'
     '    close_button->RequestFocus();\n'
     '  }\n'
     '}\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '#include "chrome/browser/ui/views/controls/rich_hover_button.h"\n'
     '#include "chrome/browser/ui/views/page_info/chosen_object_view.h"\n',
     '#include "chrome/browser/ui/views/controls/rich_hover_button.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_controls.h"\n'
     '#include "chrome/browser/ui/views/page_info/chosen_object_view.h"\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '#include "ui/views/bubble/bubble_frame_view.h"\n'
     '#include "ui/views/controls/button/md_text_button.h"\n',
     '#include "ui/views/bubble/bubble_frame_view.h"\n'
     '#include "ui/views/controls/button/label_button.h"\n'
     '#include "ui/views/controls/button/md_text_button.h"\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '\n'
     'constexpr int kMinPermissionRowHeight = 40;\n'
     'constexpr float kMaxPermissionRowCount = 10.5;\n',
     '\n'
     'constexpr int kMinPermissionRowHeight = 38;  // Bluelium\n'
     'constexpr float kMaxPermissionRowCount = 10.5;\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '      open_extensions_menu_callback_(std::move(open_extensions_menu_callback)) {\n'
     '  ChromeLayoutProvider* layout_provider = ChromeLayoutProvider::Get();\n'
     '\n'
     '  // In Harmony, the last view is a HoverButton, which overrides the bottom\n'
     '  // dialog inset in favor of its own. Note the multi-button value is used here\n'
     '  // assuming that the "Cookies" & "Site settings" buttons will always be shown.\n'
     '  const int hover_list_spacing =\n'
     '      layout_provider->GetDistanceMetric(DISTANCE_CONTENT_LIST_VERTICAL_MULTI);\n'
     '\n'
     '  SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
     '      views::BoxLayout::Orientation::kVertical,\n'
     '      gfx::Insets::TLBR(0, 0, hover_list_spacing, 0)));\n'
     '\n'
     '  header_view_ = AddChildView(CreateBubbleHeaderView());\n'
     '  header_view_->SetProperty(views::kMarginsKey,\n'
     '                            gfx::Insets::TLBR(0, 0, hover_list_spacing, 0));\n'
     '\n',
     '      open_extensions_menu_callback_(std::move(open_extensions_menu_callback)) {\n'
     '  SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
     '      views::BoxLayout::Orientation::kVertical,\n'
     '      gfx::Insets::TLBR(0, 0, 6, 0)));  // Bluelium\n'
     '\n'
     '  header_view_ = AddChildView(CreateBubbleHeaderView());\n'
     '  header_view_->SetProperty(views::kMarginsKey,\n'
     '                            gfx::Insets());  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '    // always exist when this view exists.\n'
     '    connection_button_ = security_container_view_->AddChildViewRaw(\n'
     '        std::make_unique<RichHoverButton>(\n'
     '            base::BindRepeating(&PageInfoNavigationHandler::OpenSecurityPage,\n'
     '                                base::Unretained(navigation_handler_)),\n'
     '            PageInfoViewFactory::GetConnectionSecureIcon(),\n'
     '            security_description->summary, std::u16string(),\n'
     '            PageInfoViewFactory::GetOpenSubpageIcon())\n'
     '            .release());\n'
     '    connection_button_->SetID(\n',
     '    // always exist when this view exists.\n'
     '    // Bluelium : « Connexion sécurisée » en sous-titre du nom du site ; le clic\n'
     '    // ouvre toujours le détail du certificat.\n'
     '    connection_button_ = security_container_view_->AddChildView(\n'
     '        std::make_unique<views::LabelButton>(\n'
     '            base::BindRepeating(&PageInfoNavigationHandler::OpenSecurityPage,\n'
     '                                base::Unretained(navigation_handler_)),\n'
     '            glyphe::Text(u"Connexion sécurisée",\n'
     '                         security_description->summary)));\n'
     '    connection_button_->SetLabelStyle(views::style::STYLE_BODY_3);\n'
     '    connection_button_->SetEnabledTextColors(kColorPageInfoSubtitleForeground);\n'
     '    connection_button_->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '    connection_button_->SetBorder(\n'
     '        views::CreateEmptyBorder(gfx::Insets::TLBR(0, 16, 6, 16)));\n'
     '    connection_button_->SetID(\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '        l10n_util::GetStringUTF16(IDS_PAGE_INFO_SECURITY_SUBPAGE_BUTTON));\n'
     '    connection_button_->SetTitleTextStyleAndColor(\n'
     '        views::style::STYLE_BODY_3_MEDIUM, kColorPageInfoForeground);\n'
     '\n',
     '        l10n_util::GetStringUTF16(IDS_PAGE_INFO_SECURITY_SUBPAGE_BUTTON));\n'
     '\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '  return views::Builder<views::FlexLayoutView>()\n'
     '      .SetInteriorMargin(gfx::Insets::VH(0, 20))\n'
     '      .AddChildren(\n'
     '          views::Builder<views::Label>(\n'
     '              std::make_unique<views::Label>(\n'
     '                  std::u16string(), views::style::CONTEXT_DIALOG_TITLE,\n'
     '                  views::style::STYLE_HEADLINE_4,\n'
     '                  gfx::DirectionalityMode::DIRECTIONALITY_AS_URL))\n',
     '  return views::Builder<views::FlexLayoutView>()\n'
     '      .SetInteriorMargin(gfx::Insets::VH(0, 16))  // Bluelium\n'
     '      .AddChildren(  // Bluelium : sans bouton de fermeture\n'
     '          views::Builder<views::Label>(\n'
     '              std::make_unique<views::Label>(\n'
     '                  std::u16string(), views::style::CONTEXT_LABEL,\n'
     '                  views::style::STYLE_BODY_3_BOLD,  // Bluelium\n'
     '                  gfx::DirectionalityMode::DIRECTIONALITY_AS_URL))\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.cc',
     '                               views::MaximumFlexSizeRule::kUnbounded)\n'
     '                               .WithWeight(1)),\n'
     '          views::Builder<views::View>(\n'
     '              views::BubbleFrameView::CreateCloseButton(\n'
     '                  base::BindRepeating(&PageInfoNavigationHandler::CloseBubble,\n'
     '                                      base::Unretained(navigation_handler_))))\n'
     '              .SetID(PageInfoViewFactory::VIEW_ID_PAGE_INFO_CLOSE_BUTTON)\n'
     '              .SetVisible(true)\n'
     '              .SetProperty(views::kCrossAxisAlignmentKey,\n'
     '                           views::LayoutAlignment::kStart)\n'
     '              .CustomConfigure(base::BindOnce([](views::View* button) {\n'
     '                // Set views::kInternalPaddingKey for flex layout to account for\n'
     '                // internal button padding when calculating margins.\n'
     '                button->SetProperty(views::kInternalPaddingKey,\n'
     '                                    button->GetInsets());\n'
     '              })))\n'
     '      .Build();\n',
     '                               views::MaximumFlexSizeRule::kUnbounded)\n'
     '                               .WithWeight(1)))\n'
     '      .Build();\n'),
  ('chrome/browser/ui/views/page_info/page_info_main_view.h',
     '  // The button that opens the "Connection" subpage.\n'
     '  raw_ptr<RichHoverButton> connection_button_ = nullptr;\n'
     '\n',
     '  // The button that opens the "Connection" subpage.\n'
     '  raw_ptr<views::LabelButton> connection_button_ = nullptr;  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/page_info/page_info_security_content_view.cc',
     '\n'
     '  security_view_ = AddChildView(std::make_unique<SecurityInformationView>(\n'
     '      ChromeLayoutProvider::Get()\n'
     '          ->GetInsetsMetric(views::INSETS_DIALOG)\n'
     '          .left()));\n'
     '\n',
     '\n'
     '  security_view_ = AddChildView(\n'
     '      std::make_unique<SecurityInformationView>(/*side_margin=*/16));\n'
     '\n'),
  ('chrome/browser/ui/views/page_info/page_info_view_factory.cc',
     '    int horizontal_inset) {\n'
     '  int separator_spacing = ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
     '      DISTANCE_CONTENT_LIST_VERTICAL_MULTI);\n'
     '  auto separator = std::make_unique<views::Separator>();\n'
     '  separator->SetProperty(views::kMarginsKey,\n'
     '                         gfx::Insets::VH(separator_spacing, horizontal_inset));\n'
     '  return separator;\n',
     '    int horizontal_inset) {\n'
     '  auto separator = std::make_unique<views::Separator>();\n'
     '  separator->SetProperty(views::kMarginsKey,\n'
     '                         gfx::Insets::VH(6, horizontal_inset));  // Bluelium\n'
     '  return separator;\n'),
  ('chrome/browser/ui/views/page_info/page_info_view_factory.cc',
     '                             std::make_unique<views::Label>(\n'
     '                                 title, views::style::CONTEXT_DIALOG_TITLE,\n'
     '                                 views::style::STYLE_HEADLINE_4))\n'
     '                             .SetEnabledColor(kColorPageInfoForeground)\n',
     '                             std::make_unique<views::Label>(\n'
     '                                 title, views::style::CONTEXT_LABEL,\n'
     '                                 views::style::STYLE_BODY_3_BOLD))  // Bluelium\n'
     '                             .SetEnabledColor(kColorPageInfoForeground)\n'),
  ('chrome/browser/ui/views/page_info/page_info_view_factory.cc',
     '      views::DISTANCE_RELATED_LABEL_HORIZONTAL);\n'
     '  const int side_margin =\n'
     '      layout_provider->GetInsetsMetric(views::INSETS_DIALOG).left();\n'
     '  const int bottom_margin =\n'
     '      layout_provider->GetDistanceMetric(DISTANCE_CONTENT_LIST_VERTICAL_MULTI);\n'
     '\n',
     '      views::DISTANCE_RELATED_LABEL_HORIZONTAL);\n'
     '  const int side_margin = 16;   // Bluelium : 6 + 10\n'
     '  const int bottom_margin = 0;  // Bluelium : le trait a ses 6 de marge\n'
     '\n'),
  ('chrome/browser/ui/views/page_info/page_info_view_factory.h',
     '  // Bubble width constraints.\n'
     '  static constexpr int kMinBubbleWidth = 320;\n'
     '  static constexpr int kMaxBubbleWidth = 1000;\n',
     '  // Bubble width constraints.\n'
     '  static constexpr int kMinBubbleWidth = 310;  // Bluelium\n'
     '  static constexpr int kMaxBubbleWidth = 1000;\n'),
  ('chrome/browser/ui/views/page_info/security_information_view.cc',
     '  ChromeLayoutProvider* layout_provider = ChromeLayoutProvider::Get();\n'
     '  const int icon_label_spacing = layout_provider->GetDistanceMetric(\n'
     '      views::DISTANCE_RELATED_LABEL_HORIZONTAL);\n'
     '  auto hover_button_insets = layout_provider->GetInsetsMetric(\n',
     '  ChromeLayoutProvider* layout_provider = ChromeLayoutProvider::Get();\n'
     '  const int icon_label_spacing = 8;  // Bluelium : aligné sur les lignes\n'
     '  auto hover_button_insets = layout_provider->GetInsetsMetric(\n'),
  ('chrome/browser/ui/views/page_info/security_information_view.cc',
     '      .AddColumn(views::LayoutAlignment::kCenter,\n'
     '                 views::LayoutAlignment::kCenter,\n'
     '                 views::TableLayout::kFixedSize,\n',
     '      .AddColumn(views::LayoutAlignment::kCenter,\n'
     '                 views::LayoutAlignment::kStart,  // Bluelium : 1re ligne\n'
     '                 views::TableLayout::kFixedSize,\n'),
  ('chrome/browser/ui/views/page_info/security_information_view.cc',
     '  icon_ = AddChildView(std::make_unique<NonAccessibleImageView>());\n'
     '\n',
     '  icon_ = AddChildView(std::make_unique<NonAccessibleImageView>());\n'
     '  icon_->SetBorder(views::CreateEmptyBorder(gfx::Insets::TLBR(1, 0, 0, 0)));\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/BUILD.gn',
     '      "//chrome/browser/ui/views/frame:browser_view_header",\n'
     '      "//chrome/browser/ui/views/frame:toolbar_button_provider",\n'
     '      "//chrome/browser/ui/views/toolbar",\n'
     '      "//components/feature_engagement/public",\n',
     '      "//chrome/browser/ui/views/frame:browser_view_header",\n'
     '      "//chrome/browser/ui/views/frame:toolbar_button_provider",\n'
     '      "//chrome/browser/ui/views/glyphe:controls",\n'
     '      "//chrome/browser/ui/views/interaction",\n'
     '      "//chrome/browser/ui/views/toolbar",\n'
     '      "//components/feature_engagement/public",\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_coordinator.cc',
     '#include "chrome/browser/ui/user_education/browser_user_education_interface.h"\n'
     '#include "chrome/browser/ui/views/profiles/incognito_menu_view.h"\n',
     '#include "chrome/browser/ui/user_education/browser_user_education_interface.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_controls.h"\n'
     '#include "chrome/browser/ui/views/interaction/browser_elements_views.h"\n'
     '#include "chrome/browser/ui/views/profiles/incognito_menu_view.h"\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_coordinator.cc',
     '\n'
     '  auto* bubble_ptr = bubble.get();\n',
     '\n'
     '  if (GetProfileRow()) {\n'
     '    bubble->SetArrow(views::BubbleBorder::BOTTOM_LEFT);  // Bluelium\n'
     '  }\n'
     '\n'
     '  auto* bubble_ptr = bubble.get();\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_coordinator.cc',
     '\n'
     'views::BubbleAnchor ProfileMenuCoordinator::GetAvatarToolbarButton() {\n'
     '  return AvatarToolbarButtonInterface::GetBubbleAnchor(*GetBrowser());\n',
     '\n'
     'views::View* ProfileMenuCoordinator::GetProfileRow() {\n'
     '  auto* const elements = BrowserElementsViews::From(GetBrowser());\n'
     '  return elements ? elements->GetView(kGlypheProfileRowElementId,\n'
     '                                      /*require_visible=*/true)\n'
     '                  : nullptr;\n'
     '}\n'
     '\n'
     'views::BubbleAnchor ProfileMenuCoordinator::GetAvatarToolbarButton() {\n'
     '  // Bluelium : avec les onglets verticaux, le profil est en bas de la colonne.\n'
     '  if (views::View* const row = GetProfileRow()) {\n'
     '    return views::BubbleAnchor(row);\n'
     '  }\n'
     '  return AvatarToolbarButtonInterface::GetBubbleAnchor(*GetBrowser());\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_coordinator.h',
     '  views::BubbleAnchor GetAvatarToolbarButton();\n'
     '\n',
     '  views::BubbleAnchor GetAvatarToolbarButton();\n'
     '  // Bluelium : ligne du profil des onglets verticaux, nulle si elle est cachée.\n'
     '  views::View* GetProfileRow();\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '\n'
     '  if (!is_web_app || !available_profiles.empty()) {\n'
     '    SetProfileManagementHeading(\n'
     '        l10n_util::GetStringUTF16(IDS_PROFILES_MENU_NAME));\n'
     '  }\n'
     '  BuildOtherProfilesSection(available_profiles);\n',
     '\n'
     '  // Bluelium : les profils à la suite, sans titre.\n'
     '  BuildOtherProfilesSection(available_profiles);\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '  if (!is_web_app) {\n'
     '    BuildProfileManagementFeatureButtons();\n',
     '  if (!is_web_app) {\n'
     '    AddProfileManagementFeaturesSeparator();\n'
     '    BuildProfileManagementFeatureButtons();\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '        ui::ImageModel::FromImage(profile_entry->GetAvatarIcon(\n'
     '            kOtherProfileImageSize,\n'
     '            /*use_high_res_file=*/true,\n',
     '        ui::ImageModel::FromImage(profile_entry->GetAvatarIcon(\n'
     '            kGlypheProfileImageSize,\n'
     '            /*use_high_res_file=*/true,\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '                   ->GetColorProvider(),\n'
     '              kOtherProfileImageSize));\n'
     '      if (!name.empty()) {\n',
     '                   ->GetColorProvider(),\n'
     '              kGlypheProfileImageSize));\n'
     '      if (!name.empty()) {\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '      avatar_image = ProfileMenuViewBase::GetCircularSizedImage(\n'
     '          avatar_image, kOtherProfileImageSize);\n'
     '    }\n',
     '      avatar_image = ProfileMenuViewBase::GetCircularSizedImage(\n'
     '          avatar_image, kGlypheProfileImageSize);\n'
     '    }\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '  CHECK(!profile().IsGuestSession());\n'
     '\n'
     '  AddProfileManagementManageButton(\n'
     '      l10n_util::GetStringUTF16(IDS_PROFILE_MENU_MANAGE_PROFILES),\n'
     '      base::BindRepeating(&ProfileMenuView::OnManageProfilesButtonClicked,\n'
     '                          base::Unretained(this)));\n'
     '\n'
     '  if (profiles::IsProfileCreationAllowed()) {\n',
     '  CHECK(!profile().IsGuestSession());\n'
     '\n'
     '  if (profiles::IsProfileCreationAllowed()) {\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view.cc',
     '                            base::Unretained(this)));\n'
     '  }\n'
     '}\n',
     '                            base::Unretained(this)));\n'
     '  }\n'
     "  // Bluelium : sous « Nouveau profil », au lieu d'un bouton près du titre.\n"
     '  AddProfileManagementFeatureButton(\n'
     '      features::IsRoundedIconsEnabled()\n'
     '          ? vector_icons::kSettingsIcon\n'
     '          : vector_icons::kSettingsChromeRefreshOldIcon,\n'
     '      l10n_util::GetStringUTF16(IDS_PROFILE_MENU_MANAGE_PROFILES),\n'
     '      base::BindRepeating(&ProfileMenuView::OnManageProfilesButtonClicked,\n'
     '                          base::Unretained(this)));\n'
     '}\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '#include "base/functional/bind.h"\n'
     '#include "base/memory/raw_ptr.h"\n',
     '#include "base/functional/bind.h"\n'
     '#include "base/functional/callback_helpers.h"\n'
     '#include "base/memory/raw_ptr.h"\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '#include "ui/gfx/canvas.h"\n'
     '#include "ui/gfx/image/canvas_image_source.h"\n',
     '#include "ui/gfx/canvas.h"\n'
     '#include "ui/gfx/geometry/insets_f.h"\n'
     '#include "ui/gfx/geometry/rect_f.h"\n'
     '#include "ui/gfx/image/canvas_image_source.h"\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '\n'
     'constexpr int kMenuWidth = 328;\n'
     'constexpr int kMaxImageSize = ProfileMenuViewBase::kIdentityImageSize;\n',
     '\n'
     'constexpr int kMenuWidth = 300;  // Bluelium\n'
     'constexpr int kMaxImageSize = ProfileMenuViewBase::kIdentityImageSize;\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '// edge menu margin.\n'
     'constexpr int kMenuItemLeftInternalPadding = 12;\n'
     '\n',
     '// edge menu margin.\n'
     'constexpr int kMenuItemLeftInternalPadding = 0;  // Bluelium : 6 + 10\n'
     '\n'
     '// Bluelium : hauteurs des lignes, survol inséré de 6 au rayon 10.\n'
     'constexpr int kGlypheRowHeight = 30;\n'
     'constexpr int kGlypheProfileRowHeight = 46;\n'
     'constexpr int kGlypheRowInset = 6;\n'
     'constexpr float kGlypheRowRadius = 10.0f;\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '    title()->SetBackgroundColor(kColorProfileMenuBackground);\n'
     '  }\n'
     '  ~MenuButtonRowView() override = default;\n'
     '\n',
     '    title()->SetBackgroundColor(kColorProfileMenuBackground);\n'
     '    title()->SetTextStyle(views::style::STYLE_BODY_3_MEDIUM);  // Bluelium\n'
     '    SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(0, kMenuEdgeMargin)));\n'
     '    SetPreferredSize(gfx::Size(kMenuWidth, kGlypheRowHeight));\n'
     '  }\n'
     '  ~MenuButtonRowView() override = default;\n'
     '\n'
     "  // Bluelium : profil ouvert, fond à 11 % de l'accent.\n"
     '  void SetIsCurrent() {\n'
     '    is_current_ = true;\n'
     '    SchedulePaint();\n'
     '  }\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  void OnPaintBackground(gfx::Canvas* canvas) override {\n'
     '    if (HasFocus()) {\n'
     '      cc::PaintFlags flags;\n'
     '      flags.setAntiAlias(true);\n'
     '      flags.setColor(\n'
     '          GetColorProvider()->GetColor(ui::kColorMenuItemBackgroundSelected));\n'
     '      canvas->DrawRect(GetLocalBounds(), flags);\n'
     '    }\n'
     '  }\n'
     '};\n',
     '  void OnPaintBackground(gfx::Canvas* canvas) override {\n'
     '    if (HasFocus() || is_current_) {\n'
     '      gfx::RectF bounds(GetLocalBounds());\n'
     '      bounds.Inset(gfx::InsetsF::VH(0, kGlypheRowInset));\n'
     '      cc::PaintFlags flags;\n'
     '      flags.setAntiAlias(true);\n'
     '      if (is_current_) {\n'
     '        flags.setColor(SkColorSetA(\n'
     '            GetColorProvider()->GetColor(ui::kColorSysPrimary), 0x1C));\n'
     '        canvas->DrawRoundRect(bounds, kGlypheRowRadius, flags);\n'
     '      }\n'
     '      if (HasFocus()) {\n'
     '        flags.setColor(SkColorSetA(\n'
     '            GetColorProvider()->GetColor(ui::kColorMenuItemForeground), 0x14));\n'
     '        canvas->DrawRoundRect(bounds, kGlypheRowRadius, flags);\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '\n'
     ' private:\n'
     '  bool is_current_ = false;\n'
     '};\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  identity_info_container_->RemoveAllChildViews();\n'
     '  // Vertical BoxLayout.\n',
     '  identity_info_container_->RemoveAllChildViews();\n'
     '\n'
     '  // Bluelium : sans compte connecté, le profil ouvert est la première ligne de\n'
     '  // la liste ; le clic ouvre sa personnalisation.\n'
     '  if (params.header_string.empty() && params.subtitle.empty() &&\n'
     '      params.email_subtitle.empty() && params.button_text.empty()) {\n'
     '    identity_info_container_->SetLayoutManager(\n'
     '        std::make_unique<views::BoxLayout>(\n'
     '            views::BoxLayout::Orientation::kVertical));\n'
     '    const int padding = params.profile_image_padding * kGlypheProfileImageSize /\n'
     '                        kIdentityInfoImageSize;\n'
     '    auto row = std::make_unique<MenuButtonRowView>(\n'
     '        base::BindRepeating(\n'
     '            &ProfileMenuViewBase::ButtonPressed, base::Unretained(this),\n'
     '            params.edit_action ? std::move(params.edit_action)\n'
     '                               : base::RepeatingClosure(base::DoNothing())),\n'
     '        std::make_unique<AvatarImageView>(params.profile_image,\n'
     '                                          kGlypheProfileImageSize - 2 * padding,\n'
     '                                          padding, params.avatar_ring),\n'
     '        params.title, /*icon_offset=*/0, user_education::DisplayNewBadge(),\n'
     '        std::make_unique<views::ImageView>(ui::ImageModel::FromVectorIcon(\n'
     '            views::kCheckIcon, ui::kColorMenuIcon, 16)));\n'
     '    row->SetPreferredSize(gfx::Size(kMenuWidth, kGlypheProfileRowHeight));\n'
     '    row->SetIsCurrent();\n'
     '    row->AddExtraAccessibleText(params.edit_label);\n'
     '    row->GetViewAccessibility().SetIsSelected(true);\n'
     '    identity_info_container_->AddChildView(std::move(row));\n'
     '    return;\n'
     '  }\n'
     '\n'
     '  // Vertical BoxLayout.\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '        views::BoxLayout::Orientation::kVertical));\n'
     '  }\n',
     '        views::BoxLayout::Orientation::kVertical));\n'
     '    // Bluelium : séparées des profils.\n'
     '    auto separator = std::make_unique<views::Separator>();\n'
     '    separator->SetProperty(\n'
     '        views::kMarginsKey,\n'
     '        gfx::Insets::VH(kGlypheRowInset, kMenuEdgeMargin));\n'
     '    features_container_->AddChildView(std::move(separator));\n'
     '  }\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  const int icon_offset =\n'
     '      (image_model.Size().width() - kOtherProfileImageSize) / 2;\n'
     '\n',
     '  const int icon_offset =\n'
     '      (image_model.Size().width() - kGlypheProfileImageSize) / 2;\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '      icon_offset);\n'
     '\n',
     '      icon_offset);\n'
     '  button->SetPreferredSize(gfx::Size(kMenuWidth, kGlypheProfileRowHeight));\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  profile_mgmt_features_separator_container_->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(kDefaultMargin, 0)));\n'
     '  profile_mgmt_features_separator_container_->AddChildView(\n',
     '  profile_mgmt_features_separator_container_->SetBorder(\n'
     '      views::CreateEmptyBorder(\n'
     '          gfx::Insets::VH(kGlypheRowInset, kMenuEdgeMargin)));  // Bluelium\n'
     '  profile_mgmt_features_separator_container_->AddChildView(\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '            views::BoxLayout::Orientation::kVertical));\n'
     '    profile_mgmt_features_container_->SetBorder(\n'
     '        views::CreateEmptyBorder(gfx::Insets::TLBR(0, 0, kDefaultMargin, 0)));\n'
     '  }\n',
     '            views::BoxLayout::Orientation::kVertical));\n'
     '  }\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  int available_space = screen_space.bottom() - anchor_rect.bottom();\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '  // On Windows the bubble can also be show to the top of the anchor.\n'
     '  available_space =\n'
     '      std::max(available_space, anchor_rect.y() - screen_space.y());\n'
     '#endif\n'
     '  return std::max(kMinimumScrollableContentHeight, available_space);\n',
     '  int available_space = screen_space.bottom() - anchor_rect.bottom();\n'
     "  // Bluelium : depuis les onglets verticaux, le menu s'ouvre vers le haut sur\n"
     '  // tous les systèmes.\n'
     '  available_space =\n'
     '      std::max(available_space, anchor_rect.y() - screen_space.y());\n'
     '  return std::max(kMinimumScrollableContentHeight, available_space);\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '      ->SetOrientation(views::LayoutOrientation::kVertical);\n'
     '\n',
     '      ->SetOrientation(views::LayoutOrientation::kVertical);\n'
     '  components->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(kGlypheRowInset, 0)));\n'
     '\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  // First, add the parts of the current profile.\n'
     '  identity_info_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  features_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  containers_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  // Second, add the profile management header. This includes the heading and\n',
     '  // First, add the parts of the current profile.\n'
     '  identity_info_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  // Second, add the profile management header. This includes the heading and\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.cc',
     '  profile_mgmt_features_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n',
     '  profile_mgmt_features_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  // Bluelium : les réglages après les profils.\n'
     '  containers_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'
     '  features_container_ =\n'
     '      components->AddChildView(std::make_unique<views::View>());\n'),
  ('chrome/browser/ui/views/profiles/profile_menu_view_base.h',
     '  static constexpr int kOtherProfileImageSize = 16;\n'
     '\n',
     '  static constexpr int kOtherProfileImageSize = 16;\n'
     '  // Bluelium : avatar des lignes de profil, de 46 de haut.\n'
     '  static constexpr int kGlypheProfileImageSize = 28;\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '// Spacing used to separate the title and domain labels.\n'
     'constexpr int kTitleDomainSpacing = 4;\n'
     '// Margins space surrounding the text (title and domain) in the hover card.\n'
     'constexpr auto kTextMargins = gfx::Insets::VH(12, 12);\n'
     '\n',
     '// Spacing used to separate the title and domain labels.\n'
     'constexpr int kTitleDomainSpacing = 0;  // Bluelium\n'
     '// Margins space surrounding the text (title and domain) in the hover card.\n'
     'constexpr auto kTextMargins =\n'
     '    gfx::Insets::TLBR(10, 16, 12, 16);  // Bluelium\n'
     '\n'
     "// Bluelium : l'image de la page d'abord, à 6 px du bord, arrondie à 10.\n"
     'constexpr auto kThumbnailMargins = gfx::Insets::TLBR(6, 6, 0, 6);\n'
     'constexpr int kThumbnailRadius = 10;\n'
     'constexpr int kCardWidth = 290;\n'
     'constexpr gfx::Size kThumbnailSize(kCardWidth - 12, 158);\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '  void SetRoundedCorners(bool round_corners, float radius) {\n'
     '    const gfx::RoundedCornersF corners =\n'
     '        round_corners ? gfx::RoundedCornersF(0, 0, radius, radius)\n'
     '                      : gfx::RoundedCornersF(0, 0, 0, 0);\n'
     '    image_fading_out_->layer()->SetRoundedCornerRadius(corners);\n'
     '  }\n',
     '  void SetRoundedCorners(bool round_corners, float radius) {\n'
     "    // Bluelium : les quatre coins de l'image, avec ou sans pied de carte.\n"
     '    const gfx::RoundedCornersF corners(kThumbnailRadius);\n'
     '    image_fading_out_->layer()->SetRoundedCornerRadius(corners);\n'
     '    if (!layer()) {\n'
     '      SetPaintToLayer();\n'
     '      layer()->SetFillsBoundsOpaquely(false);\n'
     '    }\n'
     '    layer()->SetRoundedCornerRadius(corners);\n'
     '    layer()->SetIsFastRoundedCorner(true);\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '        image_view->SetImageSize(GetPreviewImageSize(\n'
     '            image.size(), bubble_view_->tab_style_->GetPreviewImageSize()));\n'
     '        image_view->SetBackground(nullptr);\n',
     '        image_view->SetImageSize(GetPreviewImageSize(\n'
     '            image.size(), kThumbnailSize));\n'
     '        image_view->SetBackground(nullptr);\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '               ? gfx::Size()\n'
     '               : bubble_view_->tab_style_->GetPreviewImageSize();\n'
     '  }\n'
     '\n'
     '  gfx::Size GetMaximumSize() const override {\n'
     '    return bubble_view_->tab_style_->GetPreviewImageSize();\n'
     '  }\n',
     '               ? gfx::Size()\n'
     '               : kThumbnailSize;\n'
     '  }\n'
     '\n'
     '  gfx::Size GetMaximumSize() const override {\n'
     '    return kThumbnailSize;\n'
     '  }\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '\n'
     '    title_label_ = AddChildView(std::make_unique<FadeLabelView>(\n',
     '\n'
     "    // Bluelium : l'image au-dessus du titre et de l'adresse.\n"
     '    if (bubble_view_->bubble_params().show_image_preview) {\n'
     '      thumbnail_view_ =\n'
     '          AddChildView(std::make_unique<ThumbnailView>(bubble_view_));\n'
     '      thumbnail_view_->SetAnimationEnabled(\n'
     '          bubble_view_->bubble_params().use_animation);\n'
     '      thumbnail_view_->SetRoundedCorners(true, bubble_view_->corner_radius());\n'
     '      thumbnail_view_->SetProperty(views::kMarginsKey, kThumbnailMargins);\n'
     '    }\n'
     '\n'
     '    title_label_ = AddChildView(std::make_unique<FadeLabelView>(\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '        1, views::style::CONTEXT_DIALOG_BODY_TEXT, views::style::STYLE_BODY_4));\n'
     '    domain_label_->SetEnabledColor(kColorTabHoverCardSecondaryText);\n'
     '\n'
     '    if (bubble_view_->bubble_params().show_image_preview) {\n'
     '      thumbnail_view_ =\n'
     '          AddChildView(std::make_unique<ThumbnailView>(bubble_view_));\n'
     '      thumbnail_view_->SetAnimationEnabled(\n'
     '          bubble_view_->bubble_params().use_animation);\n'
     '      thumbnail_view_->SetRoundedCorners(true, bubble_view_->corner_radius());\n'
     '    }\n'
     '\n'
     '    footer_view_ = AddChildView(std::make_unique<FooterView>());\n',
     '        1, views::style::CONTEXT_DIALOG_BODY_TEXT, views::style::STYLE_BODY_4));\n'
     '    domain_label_->SetEnabledColor(kColorTabHoverCardSecondaryText);\n'
     '\n'
     '    footer_view_ = AddChildView(std::make_unique<FooterView>());\n'),
  ('chrome/browser/ui/views/tabs/hovercard/tab_hover_card_bubble_view.cc',
     '    const views::SizeBounds& available_size) const {\n'
     '  const int width = tab_style_->GetPreviewImageSize().width();\n'
     '  const int height =\n',
     '    const views::SizeBounds& available_size) const {\n'
     '  const int width = kCardWidth;  // Bluelium\n'
     '  const int height =\n'),
  ('chrome/browser/ui/views/translate/BUILD.gn',
     '    "//chrome/browser/ui/views/frame:toolbar_button_provider",\n'
     '    "//components/language_detection/core",\n',
     '    "//chrome/browser/ui/views/frame:toolbar_button_provider",\n'
     '    "//chrome/browser/ui/views/glyphe:controls",  # Bluelium\n'
     '    "//components/language_detection/core",\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     '#include "base/i18n/string_compare.h"\n'
     '#include "base/memory/singleton.h"\n'
     '#include "base/metrics/field_trial_params.h"\n'
     '#include "base/strings/utf_string_conversions.h"\n',
     '\n'
     '#include "base/i18n/case_conversion.h"\n'
     '#include "base/i18n/string_compare.h"\n'
     '#include "base/memory/singleton.h"\n'
     '#include "base/metrics/field_trial_params.h"\n'
     '#include "base/strings/strcat.h"\n'
     '#include "base/strings/string_util.h"\n'
     '#include "base/strings/utf_string_conversions.h"\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '#include "chrome/browser/ui/views/chrome_layout_provider.h"\n'
     '#include "chrome/browser/ui/views/controls/hover_button.h"\n'
     '#include "chrome/browser/ui/views/translate/translate_language_search_view.h"\n',
     '#include "chrome/browser/ui/views/chrome_layout_provider.h"\n'
     '#include "chrome/browser/ui/views/glyphe/glyphe_controls.h"\n'
     '#include "chrome/browser/ui/views/translate/translate_language_search_view.h"\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '#include "ui/views/controls/styled_label.h"\n'
     '#include "ui/views/controls/tabbed_pane/tabbed_pane.h"\n'
     '#include "ui/views/controls/throbber.h"\n'
     '#include "ui/views/layout/box_layout.h"\n'
     '#include "ui/views/layout/box_layout_view.h"\n'
     '#include "ui/views/layout/flex_layout_types.h"\n',
     '#include "ui/views/controls/styled_label.h"\n'
     '#include "ui/views/controls/throbber.h"\n'
     '#include "ui/views/layout/box_layout.h"\n'
     '#include "ui/views/layout/box_layout_view.h"\n'
     '#include "ui/views/layout/flex_layout.h"\n'
     '#include "ui/views/layout/flex_layout_types.h"\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '  }\n'
     '  if (auto* tabbed_pane = views::AsViewClass<views::TabbedPane>(view)) {\n'
     '    tabbed_pane->SetTabFocusBehavior(views::View::FocusBehavior::ALWAYS);\n'
     '  } else if (auto* tab_strip =\n'
     '                 views::AsViewClass<views::TabbedPaneTabStrip>(view)) {\n'
     '    tab_strip->SetTabFocusBehavior(views::View::FocusBehavior::ALWAYS);\n'
     '  } else if (view->GetFocusBehavior() ==\n'
     '             views::View::FocusBehavior::ACCESSIBLE_ONLY) {\n'
     '    view->SetFocusBehavior(views::View::FocusBehavior::ALWAYS);\n',
     '  }\n'
     '  if (view->GetFocusBehavior() ==\n'
     '      views::View::FocusBehavior::ACCESSIBLE_ONLY) {\n'
     '    view->SetFocusBehavior(views::View::FocusBehavior::ALWAYS);\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '    SetInteractiveControlsAlwaysFocusable(child);\n'
     '  }\n'
     '}\n',
     '    SetInteractiveControlsAlwaysFocusable(child);\n'
     '  }\n'
     '}\n'
     '\n'
     '// Bluelium : « l’anglais », « le portugais », « l’hébreu ».\n'
     'bool TakesElidedArticle(const std::u16string& name) {\n'
     '  return !name.empty() &&\n'
     '         (std::u16string(u"aeiouéèêîAEIOUÉÈÊÎ").find(name[0]) !=\n'
     '              std::u16string::npos ||\n'
     '          base::StartsWith(name, u"hé", base::CompareCase::SENSITIVE));\n'
     '}\n'
     '\n'
     'bool IsFrench() {\n'
     '  return glyphe::Text(u"fr", u"en") == u"fr";\n'
     '}\n'
     '\n'
     "// Bluelium : le nom tel qu'il s'écrit dans une phrase.\n"
     'std::u16string InSentence(const std::u16string& name) {\n'
     '  return IsFrench() ? base::i18n::ToLower(name) : name;\n'
     '}\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '  translate_language_search_view_ = nullptr;\n'
     '  always_translate_checkbox_ = nullptr;\n'
     '  advanced_always_translate_checkbox_ = nullptr;\n'
     '  choose_language_button_ = nullptr;\n'
     '  tabbed_pane_ = nullptr;\n'
     '  advanced_reset_button_source_ = nullptr;\n',
     '  translate_language_search_view_ = nullptr;\n'
     '  phrase_ = nullptr;\n'
     '  language_selector_ = nullptr;\n'
     '  always_translate_row_ = nullptr;\n'
     '  never_translate_site_row_ = nullptr;\n'
     '  advanced_always_translate_checkbox_ = nullptr;\n'
     '  advanced_reset_button_source_ = nullptr;\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     'void TranslateBubbleView::TabSelectedAt(int index) {\n'
     '  // Tabbed pane is indexed from left to right starting at 0.\n'
     '  if (!model_->IsPageTranslatedInCurrentLanguages() && index == 1) {\n',
     '\n'
     'void TranslateBubbleView::OnLanguageSelected(int index) {\n'
     '  if (!model_->IsPageTranslatedInCurrentLanguages() && index == 1) {\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '    advanced_view_target_ = AddChildView(CreateViewAdvancedTarget());\n'
     '  }\n'
     '\n'
     '  UpdateChildVisibilities();\n'
     '\n',
     '    advanced_view_target_ = AddChildView(CreateViewAdvancedTarget());\n'
     '  }\n'
     '\n'
     '  SwitchTabForViewState(GetViewState());  // Bluelium\n'
     '  UpdateChildVisibilities();\n'
     '\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     'views::View* TranslateBubbleView::GetInitiallyFocusedView() {\n'
     '  // Focus the selected tab of the tabbed pane (source / target language tabs)\n'
     '  // initially when visible. Focus should not fall back to default focus\n'
     '  // traversal because it may set focus to the "Choose target language" button.\n'
     '  if (tabbed_pane_ && tabbed_pane_->GetVisible() &&\n'
     '      tabbed_pane_->GetSelectedTabIndex() !=\n'
     '          views::TabbedPaneTabStrip::kNoSelectedTab) {\n'
     '    return tabbed_pane_->GetTabAt(tabbed_pane_->GetSelectedTabIndex());\n'
     '  }\n',
     'views::View* TranslateBubbleView::GetInitiallyFocusedView() {\n'
     '  // Bluelium : le segment choisi quand la vue principale est affichée.\n'
     '  if (language_selector_ && GetCurrentView() == translate_view_) {\n'
     '    return language_selector_->GetSegment(\n'
     '        language_selector_->GetSelectedIndex());\n'
     '  }\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '  }\n'
     '  return gfx::Size(width, GetCurrentView()->GetPreferredSize().height());\n',
     '  }\n'
     '  // Bluelium : 330 avec les marges.\n'
     '  width = std::max(width, 318);\n'
     '  return gfx::Size(width, GetCurrentView()->GetPreferredSize().height());\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '      source_language_code != language_detection::kUnknownLanguageCode;\n'
     '  const bool should_show_target_search_ui =\n'
     '      base::FeatureList::IsEnabled(translate::kTranslateLanguageSearchUI) &&\n'
     '      !ShouldShowAlwaysTranslate();\n'
     '\n'
     '  // Show the new entry point to change the target language if the new search UI\n'
     '  // feature flag is enabled. Only show if the "Always Translate" checkbox is\n'
     '  // not displayed. Remove the option from the three/dot menu to avoid\n'
     '  // redundancy.\n'
     '  if (!should_show_target_search_ui) {\n'
     '    options_menu_model_->AddItemWithStringId(\n'
     '        static_cast<int>(OptionsMenuItem::kChangeTargetLanguage),\n'
     '        IDS_TRANSLATE_BUBBLE_CHANGE_TARGET_LANGUAGE);\n'
     '    options_menu_model_->SetElementIdentifierAt(\n'
     '        options_menu_model_->GetItemCount() - 1, kChangeTargetLanguage);\n'
     '  }\n'
     '  // Don\'t show "Always translate <language>" in incognito mode, because it\n',
     '      source_language_code != language_detection::kUnknownLanguageCode;\n'
     '  // Bluelium : seul accès au choix de la langue cible.\n'
     '  options_menu_model_->AddItemWithStringId(\n'
     '      static_cast<int>(OptionsMenuItem::kChangeTargetLanguage),\n'
     '      IDS_TRANSLATE_BUBBLE_CHANGE_TARGET_LANGUAGE);\n'
     '  options_menu_model_->SetElementIdentifierAt(\n'
     '      options_menu_model_->GetItemCount() - 1, kChangeTargetLanguage);\n'
     '  // Don\'t show "Always translate <language>" in incognito mode, because it\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '    std::u16string target_language_name;\n'
     '    CHECK(tabbed_pane_, base::NotFatalUntil::M162);\n'
     '    UpdateLanguageNames(&source_language_name, &target_language_name);\n'
     '    tabbed_pane_->GetTabAt(0)->SetTitleText(source_language_name);\n'
     '    tabbed_pane_->GetTabAt(1)->SetTitleText(target_language_name);\n'
     '    model_->Translate();\n'
     '    tabbed_pane_->SelectTabAt(1);\n'
     '    SwitchView(TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE);\n',
     '    std::u16string target_language_name;\n'
     '    UpdateLanguageNames(&source_language_name, &target_language_name);\n'
     '    language_selector_->SetLabel(1, glyphe::Capitalized(target_language_name));\n'
     '    model_->Translate();\n'
     '    SwitchView(TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE);\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     'void TranslateBubbleView::UpdateChildVisibilities() {\n',
     '\n'
     "// Bluelium : l'interrupteur agit tout de suite.\n"
     'void TranslateBubbleView::OnAlwaysTranslateToggled(bool on) {\n'
     '  should_always_translate_ = on;\n'
     '  model_->SetAlwaysTranslate(on);\n'
     '  if (on) {\n'
     '    should_never_translate_language_ = false;\n'
     '    model_->SetNeverTranslateLanguage(false);\n'
     '    if (!model_->IsPageTranslatedInCurrentLanguages()) {\n'
     '      Translate();\n'
     '    }\n'
     '  }\n'
     '}\n'
     '\n'
     "// Bluelium : la page revient à l'original et la bulle reste ouverte.\n"
     'void TranslateBubbleView::OnNeverTranslateSiteToggled(bool on) {\n'
     '  should_never_translate_site_ = on;\n'
     '  model_->SetNeverTranslateSite(on);\n'
     '  if (!on) {\n'
     '    return;\n'
     '  }\n'
     '  if (model_->IsPageTranslatedInCurrentLanguages()) {\n'
     '    ShowOriginal();\n'
     '  } else {\n'
     '    model_->DeclineTranslation();\n'
     '  }\n'
     '}\n'
     '\n'
     'void TranslateBubbleView::UpdatePhrase(\n'
     '    TranslateBubbleModel::ViewState view_state) {\n'
     '  if (!phrase_) {\n'
     '    return;\n'
     '  }\n'
     '  if (view_state == TranslateBubbleModel::VIEW_STATE_TRANSLATING) {\n'
     '    phrase_->SetText(glyphe::Text(u"Traduction en cours…", u"Translating…"));\n'
     '    return;\n'
     '  }\n'
     '  if (model_->GetSourceLanguageCode() ==\n'
     '      language_detection::kUnknownLanguageCode) {\n'
     '    phrase_->SetText(glyphe::Text(u"Langue inconnue", u"Unknown language"));\n'
     '    return;\n'
     '  }\n'
     '  const std::u16string source = InSentence(\n'
     '      model_->GetSourceLanguageNameAt(model_->GetSourceLanguageIndex()));\n'
     '  if (view_state == TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE) {\n'
     '    phrase_->SetText(base::StrCat(\n'
     '        {glyphe::Text(TakesElidedArticle(source) ? u"Traduit de l’"\n'
     '                                                 : u"Traduit du ",\n'
     '                      u"Translated from "),\n'
     '         source}));\n'
     '  } else {\n'
     '    phrase_->SetText(base::StrCat(\n'
     '        {glyphe::Text(u"Page en ", u"Page in "), source}));\n'
     '  }\n'
     '}\n'
     '\n'
     'void TranslateBubbleView::UpdateChildVisibilities() {\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '      language_detection::kUnknownLanguageCode;\n'
     '  const bool show_always_translate_shortcut =\n'
     '      has_valid_source_language && ShouldShowAlwaysTranslate();\n'
     '  const bool show_advanced_always_translate =\n',
     '      language_detection::kUnknownLanguageCode;\n'
     '  const bool show_advanced_always_translate =\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '  }\n'
     '  if (always_translate_checkbox_) {\n'
     '    always_translate_checkbox_->SetVisible(show_always_translate_shortcut);\n'
     '    always_translate_checkbox_->SetText(l10n_util::GetStringFUTF16(\n'
     '        IDS_TRANSLATE_BUBBLE_ALWAYS_TRANSLATE_LANG,\n'
     '        model_->GetSourceLanguageNameAt(model_->GetSourceLanguageIndex())));\n'
     '    always_translate_checkbox_->SetChecked(should_always_translate_);\n'
     '  }\n'
     '  if (choose_language_button_) {\n'
     '    choose_language_button_->SetVisible(!show_always_translate_shortcut);\n'
     '  }\n'
     '  if (tabbed_pane_) {\n'
     '    tabbed_pane_->parent()->SetProperty(\n'
     '        views::kMarginsKey,\n'
     '        gfx::Insets().set_bottom(\n'
     '            show_always_translate_shortcut ? vertical_spacing : 0));\n'
     '  }\n'
     '  if (advanced_done_button_source_) {\n',
     '  }\n'
     '  if (always_translate_row_) {\n'
     '    const std::u16string source = InSentence(\n'
     '        model_->GetSourceLanguageNameAt(model_->GetSourceLanguageIndex()));\n'
     '    always_translate_row_->SetVisible(has_valid_source_language);\n'
     '    always_translate_row_->SetText(\n'
     '        IsFrench()\n'
     '            ? base::StrCat({TakesElidedArticle(source)\n'
     '                                ? u"Toujours traduire l’"\n'
     '                                : u"Toujours traduire le ",\n'
     '                            source})\n'
     '            : l10n_util::GetStringFUTF16(\n'
     '                  IDS_TRANSLATE_BUBBLE_ALWAYS_TRANSLATE_LANG, source));\n'
     '    always_translate_row_->SetIsOn(should_always_translate_);\n'
     '  }\n'
     '  if (never_translate_site_row_) {\n'
     '    never_translate_site_row_->SetVisible(\n'
     '        should_never_translate_site_ || model_->CanAddSiteToNeverPromptList());\n'
     '    never_translate_site_row_->SetIsOn(should_never_translate_site_);\n'
     '  }\n'
     '  UpdatePhrase(GetViewState());\n'
     '  if (advanced_done_button_source_) {\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     'std::unique_ptr<views::View> TranslateBubbleView::CreateEmptyPane() {\n'
     '  auto pane = std::make_unique<views::View>();\n'
     '  pane->SetBorder(\n'
     '      views::CreateEmptyBorder(ChromeLayoutProvider::Get()->GetInsetsMetric(\n'
     '          views::INSETS_DIALOG_SUBSECTION)));\n'
     '  return pane;\n'
     '}\n'
     '\n'
     'std::unique_ptr<views::View> TranslateBubbleView::CreateView() {\n',
     '\n'
     '// Bluelium : phrase, sélecteur Original/langue, puis les deux interrupteurs.\n'
     'std::unique_ptr<views::View> TranslateBubbleView::CreateView() {\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     '  ChromeLayoutProvider* provider = ChromeLayoutProvider::Get();\n'
     '\n'
     '  auto view = std::make_unique<views::View>();\n'
     '  view->SetLayoutManager(std::make_unique<views::FlexLayout>())\n'
     '      ->SetOrientation(views::LayoutOrientation::kVertical);\n'
     '\n'
     '  auto inner_view = std::make_unique<views::View>();\n'
     '  inner_view->SetLayoutManager(std::make_unique<views::FlexLayout>())\n'
     '      ->SetOrientation(views::LayoutOrientation::kHorizontal);\n'
     '  auto* horizontal_view = view->AddChildView(std::move(inner_view));\n'
     '\n'
     '  views::View* icon = nullptr;\n'
     '  if (!UseGoogleTranslateBranding()) {\n'
     '    icon = horizontal_view->AddChildView(CreateTranslateIcon());\n'
     '  }\n'
     '\n'
     "  // Tabbed pane for language selection. Can't use unique_ptr because\n"
     '  // tabs have to be added after the tabbed_pane is added to the parent,\n'
     '  // when we release ownership of the unique_ptr.\n'
     '  auto tabbed_pane = std::make_unique<views::TabbedPane>();\n'
     '  tabbed_pane_ = horizontal_view->AddChildView(std::move(tabbed_pane));\n'
     '\n'
     '  // NOTE: Panes must be added after |tabbed_pane| has been added to its\n'
     '  // parent.\n'
     '  tabbed_pane_->AddTab(source_language_name, CreateEmptyPane());\n'
     '  tabbed_pane_->AddTab(target_language_name, CreateEmptyPane());\n'
     '  tabbed_pane_->GetTabAt(0)->SetProperty(views::kElementIdentifierKey,\n'
     '                                         kSourceLanguageTab);\n'
     '  tabbed_pane_->GetTabAt(1)->SetProperty(views::kElementIdentifierKey,\n'
     '                                         kTargetLanguageTab);\n'
     '  tabbed_pane_->GetTabAt(0)->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(2, 20)));\n'
     '  tabbed_pane_->GetTabAt(1)->SetBorder(\n'
     '      views::CreateEmptyBorder(gfx::Insets::VH(2, 20)));\n'
     '  tabbed_pane_->SetListener(this);\n'
     '\n'
     '  auto* padding_view =\n'
     '      horizontal_view->AddChildView(std::make_unique<views::View>());\n'
     '  auto* options_menu = horizontal_view->AddChildView(CreateOptionsMenuButton());\n'
     '  horizontal_view->AddChildView(CreateCloseButton());\n'
     '\n'
     '  // Create the checkbox even when it is initially hidden so its visibility can\n'
     "  // follow source language changes during this bubble's lifetime.\n"
     '  if (!is_in_incognito_window_) {\n'
     '    auto before_always_translate_checkbox = std::make_unique<views::Checkbox>(\n'
     '        l10n_util::GetStringFUTF16(\n'
     '            IDS_TRANSLATE_BUBBLE_ALWAYS_TRANSLATE_LANG,\n'
     '            model_->GetSourceLanguageNameAt(model_->GetSourceLanguageIndex())),\n'
     '        base::BindRepeating(&TranslateBubbleView::AlwaysTranslatePressed,\n'
     '                            base::Unretained(this)));\n'
     '    before_always_translate_checkbox->SetID(BUTTON_ID_ALWAYS_TRANSLATE);\n'
     '    always_translate_checkbox_ =\n'
     '        view->AddChildView(std::move(before_always_translate_checkbox));\n'
     '  }\n'
     '  if (base::FeatureList::IsEnabled(translate::kTranslateLanguageSearchUI)) {\n'
     '    auto choose_language_button = std::make_unique<HoverButton>(\n'
     '        base::BindRepeating(&TranslateBubbleView::SwitchView,\n'
     '                            base::Unretained(this),\n'
     '                            TranslateBubbleModel::VIEW_STATE_TARGET_LANGUAGE),\n'
     '        /*icon_view=*/nullptr,\n'
     '        l10n_util::GetStringUTF16(\n'
     '            IDS_TRANSLATE_BUBBLE_CHOOSE_LANGUAGE_TO_TRANSLATE_TO),\n'
     '        /*subtitle=*/std::u16string(),\n'
     '        /*secondary_view=*/\n'
     '        std::make_unique<views::ImageView>(ui::ImageModel::FromVectorIcon(\n'
     '            features::IsRoundedIconsEnabled() ? kChevronRightIcon\n'
     '                                              : kChevronRightOldIcon,\n'
     '            ui::kColorIcon, 16)));\n'
     '    choose_language_button->SetProperty(views::kElementIdentifierKey,\n'
     '                                        kChangeTargetLanguage);\n'
     '    choose_language_button->SetProperty(views::kMarginsKey,\n'
     '                                        gfx::Insets::TLBR(7, 0, 0, 0));\n'
     '    choose_language_button_ =\n'
     '        view->AddChildView(std::move(choose_language_button));\n'
     '  }\n'
     '\n'
     '  const int button_horizontal_spacing =\n'
     '      provider->GetDistanceMetric(views::DISTANCE_RELATED_BUTTON_HORIZONTAL);\n'
     '  if (icon) {\n'
     '    icon->SetProperty(views::kMarginsKey,\n'
     '                      gfx::Insets().set_right(button_horizontal_spacing));\n'
     '  }\n'
     '  tabbed_pane_->SetProperty(\n'
     '      views::kFlexBehaviorKey,\n'
     '      views::FlexSpecification(views::MinimumFlexSizeRule::kScaleToMinimum,\n'
     '                               views::MaximumFlexSizeRule::kPreferred));\n'
     '  padding_view->SetProperty(\n'
     '      views::kFlexBehaviorKey,\n'
     '      views::FlexSpecification(views::LayoutOrientation::kHorizontal,\n'
     '                               views::MinimumFlexSizeRule::kScaleToZero,\n'
     '                               views::MaximumFlexSizeRule::kUnbounded)\n'
     '          .WithOrder(2));\n'
     '  options_menu->SetProperty(views::kElementIdentifierKey, kOptionsMenuButton);\n'
     '  options_menu->SetProperty(views::kMarginsKey,\n'
     '                            gfx::Insets::VH(0, button_horizontal_spacing));\n'
     '  if (always_translate_checkbox_) {\n'
     '    always_translate_checkbox_->SetProperty(views::kMarginsKey,\n'
     '                                            gfx::Insets::VH(2, 0));\n'
     '  }\n'
     '\n',
     '\n'
     '  auto view = std::make_unique<views::BoxLayoutView>();\n'
     '  view->SetOrientation(views::BoxLayout::Orientation::kVertical);\n'
     '\n'
     '  auto* const header =\n'
     '      view->AddChildView(std::make_unique<views::BoxLayoutView>());\n'
     '  header->SetOrientation(views::BoxLayout::Orientation::kVertical);\n'
     '  header->SetInsideBorderInsets(gfx::Insets::TLBR(4, 10, 10, 10));\n'
     '  header->SetBetweenChildSpacing(6);\n'
     '\n'
     '  auto* const title =\n'
     '      header->AddChildView(std::make_unique<views::BoxLayoutView>());\n'
     '  title->SetMinimumCrossAxisSize(26);\n'
     '  title->SetCrossAxisAlignment(views::BoxLayout::CrossAxisAlignment::kCenter);\n'
     '  phrase_ = title->AddChildView(std::make_unique<views::Label>(\n'
     '      std::u16string(), views::style::CONTEXT_LABEL,\n'
     '      views::style::STYLE_BODY_3_BOLD));\n'
     '  phrase_->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '  phrase_->SetElideBehavior(gfx::ELIDE_TAIL);\n'
     '  title->SetFlexForView(phrase_, 1);\n'
     '  auto* const options_menu = title->AddChildView(CreateOptionsMenuButton());\n'
     '  options_menu->SetProperty(views::kElementIdentifierKey, kOptionsMenuButton);\n'
     '  // Même bord droit que les segments (marge du groupe : 4).\n'
     '  options_menu->SetProperty(views::kMarginsKey, gfx::Insets::TLBR(0, 8, 0, 0));\n'
     '\n'
     '  language_selector_ =\n'
     '      header->AddChildView(std::make_unique<glyphe::SegmentedControl>(\n'
     '          std::vector<std::u16string>{glyphe::Text(u"Original", u"Original"),\n'
     '                                      glyphe::Capitalized(target_language_name)},\n'
     '          base::BindRepeating(&TranslateBubbleView::OnLanguageSelected,\n'
     '                              base::Unretained(this))));\n'
     '  language_selector_->GetViewAccessibility().SetName(\n'
     '      glyphe::Text(u"Langue affichée", u"Displayed language"));\n'
     '  language_selector_->GetSegment(0)->SetProperty(views::kElementIdentifierKey,\n'
     '                                                 kSourceLanguageTab);\n'
     '  language_selector_->GetSegment(1)->SetProperty(views::kElementIdentifierKey,\n'
     '                                                 kTargetLanguageTab);\n'
     '\n'
     '  if (!is_in_incognito_window_) {\n'
     '    always_translate_row_ =\n'
     '        view->AddChildView(std::make_unique<glyphe::ToggleRow>(\n'
     '            std::u16string(),\n'
     '            base::BindRepeating(&TranslateBubbleView::OnAlwaysTranslateToggled,\n'
     '                                base::Unretained(this))));\n'
     '  }\n'
     '  never_translate_site_row_ =\n'
     '      view->AddChildView(std::make_unique<glyphe::ToggleRow>(\n'
     '          glyphe::Text(u"Jamais sur ce site",\n'
     '                       l10n_util::GetStringUTF16(\n'
     '                           IDS_TRANSLATE_BUBBLE_NEVER_TRANSLATE_SITE)),\n'
     '          base::BindRepeating(&TranslateBubbleView::OnNeverTranslateSiteToggled,\n'
     '                              base::Unretained(this))));\n'
     '\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     'views::Checkbox* TranslateBubbleView::GetAlwaysTranslateCheckbox() {\n'
     '  const TranslateBubbleModel::ViewState state = GetViewState();\n'
     '  if (state == TranslateBubbleModel::VIEW_STATE_SOURCE_LANGUAGE ||\n'
     '      state == TranslateBubbleModel::VIEW_STATE_TARGET_LANGUAGE) {\n'
     '    return advanced_always_translate_checkbox_;\n'
     '  }\n'
     '  CHECK(state == TranslateBubbleModel::VIEW_STATE_BEFORE_TRANSLATE ||\n'
     '        state == TranslateBubbleModel::VIEW_STATE_TRANSLATING ||\n'
     '        state == TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE);\n'
     '  return always_translate_checkbox_;\n'
     '}\n',
     'views::Checkbox* TranslateBubbleView::GetAlwaysTranslateCheckbox() {\n'
     '  return advanced_always_translate_checkbox_;\n'
     '}\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '    TranslateBubbleModel::ViewState view_state) {\n'
     '  if ((view_state == TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE ||\n'
     '       view_state == TranslateBubbleModel::VIEW_STATE_TRANSLATING) &&\n'
     '      tabbed_pane_->GetSelectedTabIndex() != 1) {\n'
     '    // When switching to "after" or "during" translate view from something\n'
     '    // other than user interaction, |this| needs to unregister from listening\n'
     "    // to the tabbed pane events otherwise it'll trigger an additional\n"
     '    // translation as if the user had clicked the tabs.\n'
     '    tabbed_pane_->SetListener(nullptr);\n'
     '    tabbed_pane_->SelectTabAt(1, false);\n'
     '    tabbed_pane_->SetListener(this);\n'
     '  } else if (view_state == TranslateBubbleModel::VIEW_STATE_BEFORE_TRANSLATE &&\n'
     '             tabbed_pane_->GetSelectedTabIndex() != 0) {\n'
     '    tabbed_pane_->SelectTabAt(0);\n'
     '  }\n',
     '    TranslateBubbleModel::ViewState view_state) {\n'
     '  // Bluelium : ne déclenche pas OnLanguageSelected().\n'
     '  if (view_state == TranslateBubbleModel::VIEW_STATE_AFTER_TRANSLATE ||\n'
     '      view_state == TranslateBubbleModel::VIEW_STATE_TRANSLATING) {\n'
     '    language_selector_->SetSelectedIndex(1);\n'
     '  } else if (view_state == TranslateBubbleModel::VIEW_STATE_BEFORE_TRANSLATE) {\n'
     '    language_selector_->SetSelectedIndex(0);\n'
     '  }\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.cc',
     '\n'
     '  gfx::Insets kTabStateMargins =\n'
     '      gfx::Insets::TLBR(7, horizontal_spacing, 8, horizontal_spacing);\n'
     '  gfx::Insets kDialogStateMargins =\n',
     '\n'
     '  const gfx::Insets kTabStateMargins(glyphe::kSurfacePadding);  // Bluelium\n'
     '  gfx::Insets kDialogStateMargins =\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '#include "ui/views/controls/menu/menu_runner.h"\n'
     '#include "ui/views/controls/tabbed_pane/tabbed_pane.h"\n'
     '#include "ui/views/controls/tabbed_pane/tabbed_pane_listener.h"\n'
     '#include "ui/views/window/frame_view.h"\n',
     '#include "ui/views/controls/menu/menu_runner.h"\n'
     '#include "ui/views/window/frame_view.h"\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '\n'
     'class TranslateBubbleView : public LocationBarBubbleDelegateView,\n'
     '                            public ui::SimpleMenuModel::Delegate,\n'
     '                            public views::TabbedPaneListener {\n'
     '  METADATA_HEADER(TranslateBubbleView, LocationBarBubbleDelegateView)\n',
     '\n'
     'namespace glyphe {\n'
     'class SegmentedControl;\n'
     'class ToggleRow;\n'
     '}  // namespace glyphe\n'
     '\n'
     'class TranslateBubbleView : public LocationBarBubbleDelegateView,\n'
     '                            public ui::SimpleMenuModel::Delegate {\n'
     '  METADATA_HEADER(TranslateBubbleView, LocationBarBubbleDelegateView)\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '\n'
     '  // views::TabbedPaneListener:\n'
     '  void TabSelectedAt(int index) override;\n'
     '\n',
     '\n'
     '  // Bluelium : 0 = page d’origine, 1 = page traduite.\n'
     '  void OnLanguageSelected(int index);\n'
     '\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '\n'
     '  // Updates the visibilities of child views according to the current view type.\n',
     '\n'
     '  // Bluelium : interrupteurs de la vue principale.\n'
     '  void OnAlwaysTranslateToggled(bool on);\n'
     '  void OnNeverTranslateSiteToggled(bool on);\n'
     '  // Bluelium : phrase selon la langue affichée.\n'
     '  void UpdatePhrase(TranslateBubbleModel::ViewState view_state);\n'
     '\n'
     '  // Updates the visibilities of child views according to the current view type.\n'),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '  // Creates the view used before/during/after translate.\n'
     '  std::unique_ptr<views::View> CreateView();\n'
     '\n'
     '  // AddTab function requires a view element to be shown below each tab.\n'
     '  // This function creates an empty view so no extra white space below the tab.\n'
     '  std::unique_ptr<views::View> CreateEmptyPane();\n'
     '\n'
     "  // Creates the 'error' view for Button UI. Caller takes ownership of the\n",
     '  // Creates the view used before/during/after translate.\n'
     '  std::unique_ptr<views::View> CreateView();\n'
     '\n'
     "  // Creates the 'error' view for Button UI. Caller takes ownership of the\n"),
  ('chrome/browser/ui/views/translate/translate_bubble_view.h',
     '\n'
     '  raw_ptr<views::Checkbox> always_translate_checkbox_ = nullptr;\n'
     '  raw_ptr<views::Checkbox> advanced_always_translate_checkbox_ = nullptr;\n'
     '  raw_ptr<views::View> choose_language_button_ = nullptr;\n'
     '  raw_ptr<views::TabbedPane> tabbed_pane_ = nullptr;\n'
     '\n',
     '\n'
     '  // Bluelium : phrase, sélecteur Original/langue et interrupteurs.\n'
     '  raw_ptr<views::Label> phrase_ = nullptr;\n'
     '  raw_ptr<glyphe::SegmentedControl> language_selector_ = nullptr;\n'
     '  raw_ptr<glyphe::ToggleRow> always_translate_row_ = nullptr;\n'
     '  raw_ptr<glyphe::ToggleRow> never_translate_site_row_ = nullptr;\n'
     '  raw_ptr<views::Checkbox> advanced_always_translate_checkbox_ = nullptr;\n'
     '\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     '#include "base/functional/bind.h"\n'
     '#include "chrome/browser/translate/chrome_translate_client.h"\n',
     '#include "base/functional/bind.h"\n'
     '#include "base/i18n/case_conversion.h"\n'
     '#include "chrome/browser/browser_process.h"\n'
     '#include "chrome/browser/translate/chrome_translate_client.h"\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     '#include "chrome/browser/ui/views/translate/translate_bubble_controller.h"\n'
     '#include "components/tabs/public/tab_interface.h"\n',
     '#include "chrome/browser/ui/views/translate/translate_bubble_controller.h"\n'
     '#include "components/language_detection/core/constants.h"\n'
     '#include "components/tabs/public/tab_interface.h"\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     '#include "ui/actions/actions.h"\n'
     '#include "ui/base/ui_base_features.h"\n',
     '#include "ui/actions/actions.h"\n'
     '#include "ui/base/l10n/l10n_util.h"\n'
     '#include "ui/base/ui_base_features.h"\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     '  return *client;\n'
     '}\n',
     '  return *client;\n'
     '}\n'
     '\n'
     "// Nom de `code` dans la langue de l'interface, avec une majuscule. Vide si la\n"
     '// langue est inconnue.\n'
     'std::u16string DisplayedLanguage(const std::string& code) {\n'
     '  if (code.empty() || code == language_detection::kUnknownLanguageCode) {\n'
     '    return std::u16string();\n'
     '  }\n'
     '  const std::u16string name = l10n_util::GetDisplayNameForLocale(\n'
     '      code, g_browser_process->GetApplicationLocale(), /*is_for_ui=*/true);\n'
     '  return name.empty() ? name\n'
     '                      : base::i18n::ToUpper(name.substr(0, 1)) + name.substr(1);\n'
     '}\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     'void TranslatePageActionController::OnTranslateEnabledChanged(\n'
     '    content::WebContents* source) {\n',
     'void TranslatePageActionController::OnTranslateEnabledChanged(\n'
     '    content::WebContents* source) {\n'
     '  UpdatePageAction();\n'
     '}\n'
     '\n'
     '// Bluelium : la pastille suit la langue affichée.\n'
     'void TranslatePageActionController::OnIsPageTranslatedChanged(\n'
     '    content::WebContents* source) {\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.cc',
     '    page_action_controller->Show(kActionShowTranslate);\n'
     '  } else {\n'
     '    page_action_controller->Hide(kActionShowTranslate);\n',
     '    page_action_controller->Show(kActionShowTranslate);\n'
     '    // Bluelium : la pastille nomme la langue affichée, « Anglais » puis\n'
     '    // « Français » une fois la page traduite.\n'
     '    const std::u16string language =\n'
     '        DisplayedLanguage(language_state.current_language());\n'
     '    if (language.empty()) {\n'
     '      page_action_controller->HideSuggestionChip(kActionShowTranslate);\n'
     '      page_action_controller->ClearOverrideText(kActionShowTranslate);\n'
     '    } else {\n'
     '      page_action_controller->OverrideText(kActionShowTranslate, language);\n'
     '      page_action_controller->ShowSuggestionChip(\n'
     '          kActionShowTranslate,\n'
     '          {.should_animate = false, .should_announce_chip = false});\n'
     '    }\n'
     '  } else {\n'
     '    page_action_controller->HideSuggestionChip(kActionShowTranslate);\n'
     '    page_action_controller->Hide(kActionShowTranslate);\n'),
  ('chrome/browser/ui/views/translate/translate_page_action_controller.h',
     '  void OnTranslateEnabledChanged(content::WebContents* source) override;\n'
     '\n',
     '  void OnTranslateEnabledChanged(content::WebContents* source) override;\n'
     '  void OnIsPageTranslatedChanged(content::WebContents* source) override;\n'
     '\n'),
]
