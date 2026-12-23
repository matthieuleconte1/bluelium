"""Bluelium : coins de fenêtre et de page par système.

macOS 16 / marge 6 / page 10 (12 / 6 / 6 avant macOS 26), Windows 11 8 / 4 / 4,
Linux 16 / 6 / 10. Agrandie, plein écran ou Windows 10 : page à 10.

S'applique après finitions.
"""

NEW_FILES = {
}

EDITS = [
  ('chrome/browser/ui/layout_constants.cc',
     '    case LayoutConstant::kLocationBarTrailingIconSize:\n'
     '      return spacious ? 20 : 18;\n'
     '    case LayoutConstant::kNewTabButtonLeadingMargin:\n',
     '    case LayoutConstant::kLocationBarTrailingIconSize:\n'
     '      return spacious ? 20 : 16;  // Bluelium : 22 avec sa marge\n'
     '    case LayoutConstant::kNewTabButtonLeadingMargin:\n'),
  ('chrome/browser/ui/layout_constants.cc',
     '    case LayoutConstant::kPageInfoIconSize:\n'
     '      return 20;\n'
     '    case LayoutConstant::kDownloadIconSize:\n',
     '    case LayoutConstant::kPageInfoIconSize:\n'
     '      return 18;  // Bluelium\n'
     '    case LayoutConstant::kDownloadIconSize:\n'),
  ('chrome/browser/ui/layout_constants.cc',
     '    case LayoutConstant::kToolbarCornerRadius:\n'
     '    case LayoutConstant::kVerticalTabCornerRadius:\n'
     '      return 8;\n'
     '    case LayoutConstant::kVerticalTabHeight:\n',
     '    case LayoutConstant::kToolbarCornerRadius:\n'
     '      return 8;\n'
     '    case LayoutConstant::kVerticalTabCornerRadius:\n'
     '      return 10;  // Bluelium\n'
     '    case LayoutConstant::kVerticalTabHeight:\n'),
  ('chrome/browser/ui/layout_constants.cc',
     '    case LayoutConstant::kVerticalTabPinnedHeight:\n'
     '      // Pinned tabs are square.\n'
     '      return GetLayoutConstant(LayoutConstant::kVerticalTabMinWidth);\n'
     '    case LayoutConstant::kVerticalTabMinWidth:\n',
     '    case LayoutConstant::kVerticalTabPinnedHeight:\n'
     '      return 38;  // Bluelium : tuiles de 38\n'
     '    case LayoutConstant::kVerticalTabMinWidth:\n'),
  ('chrome/browser/ui/layout_constants.cc',
     '      // Glyphe Onglet IA: URL y=41, h=30; page y=78.\n'
     '      return gfx::Insets::TLBR(base + 3, base + 5, base + 3, base + 5);\n'
     '    }\n',
     '      // Glyphe Onglet IA: URL y=41, h=30; page y=78.\n'
     '      // Bluelium : 2 px de moins sous Windows, dont la fenêtre est moins ronde.\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '      const int side = base + 3;\n'
     '#else\n'
     '      const int side = base + 5;\n'
     '#endif\n'
     '      return gfx::Insets::TLBR(base + 3, side, base + 3, side);\n'
     '    }\n'),
  ('chrome/browser/ui/views/frame/contents_container_view.cc',
     '\n'
     '  const int frame_radius = GetPaddedFrameRadius();\n'
     '  const int generic_radius = GetGenericFrameRadius();\n'
     '\n',
     '\n'
     '  // Bluelium : le contour ajoute son épaisseur autour de la page.\n'
     '  const int frame_radius =\n'
     '      GetPaddedFrameRadius() + ContentsContainerOutline::kThickness;\n'
     '  const int generic_radius =\n'
     '      GetGenericFrameRadius() + ContentsContainerOutline::kThickness;\n'
     '\n'),
  ('chrome/browser/ui/views/frame/multi_contents_view.cc',
     '#include "chrome/browser/ui/views/frame/themed_background.h"\n'
     '#include "chrome/browser/ui/views/new_tab_footer/footer_web_view.h"\n',
     '#include "chrome/browser/ui/views/frame/themed_background.h"\n'
     '#include "chrome/browser/ui/views/helium/frame_corner_radius.h"\n'
     '#include "chrome/browser/ui/views/new_tab_footer/footer_web_view.h"\n'),
  ('chrome/browser/ui/views/frame/multi_contents_view.cc',
     '  const bool can_use_system_corners =\n'
     '      (is_in_split || should_round_single_contents) && !is_fullscreen;\n'
     '  const bool leading_edge_is_window_edge =\n',
     '  const bool can_use_system_corners =\n'
     '      (is_in_split || should_round_single_contents) && !is_fullscreen &&\n'
     '      // Bluelium : fenêtre agrandie, donc carrée : la page garde son arrondi.\n'
     '      GetWindowEdgeRadius(widget) == GetPaddedFrameRadius();\n'
     '  const bool leading_edge_is_window_edge =\n'),
  ('chrome/browser/ui/views/frame/multi_contents_view.h',
     '#include "base/memory/raw_ptr.h"\n'
     '#include "chrome/browser/ui/tabs/split_tab_highlight_controller.h"\n',
     '#include "base/memory/raw_ptr.h"\n'
     '#include "build/build_config.h"\n'
     '#include "chrome/browser/ui/tabs/split_tab_highlight_controller.h"\n'),
  ('chrome/browser/ui/views/frame/multi_contents_view.h',
     '\n'
     '  static constexpr int kSplitViewContentInset = 5;  // Glyphe: 1px native border + 5px = 6px\n'
     '\n',
     '\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '  static constexpr int kSplitViewContentInset = 3;  // Bluelium : 1 + 3 = 4\n'
     '#else\n'
     '  static constexpr int kSplitViewContentInset = 5;  // Bluelium : 1 + 5 = 6\n'
     '#endif\n'
     '\n'),
  ('chrome/browser/ui/views/helium/BUILD.gn',
     '    "//build:buildflag_header_h",\n'
     '    "//chrome/browser/ui:layout_constants",\n'
     '  ]\n',
     '    "//build:buildflag_header_h",\n'
     '    "//ui/views",\n'
     '  ]\n'),
  ('chrome/browser/ui/views/helium/frame_corner_radius.cc',
     '#include "build/build_config.h"\n'
     '#include "chrome/browser/ui/layout_constants.h"\n'
     '\n',
     '#include "build/build_config.h"\n'
     '#include "ui/views/widget/widget.h"\n'
     '\n'),
  ('chrome/browser/ui/views/helium/frame_corner_radius.cc',
     'int GetSystemWindowRadius() {\n'
     '  return 8;\n'
     '}\n'
     '#endif\n'
     '\n'
     'int GetPaddedFrameRadius() {\n'
     '  return GetSystemWindowRadius() -\n'
     '         GetLayoutConstant(LayoutConstant::kHeliumBasePadding);\n'
     '}\n',
     'int GetSystemWindowRadius() {\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '  return 8;  // Imposé par Windows 11.\n'
     '#else\n'
     '  return 16;  // Bluelium dessine lui-même les coins sous Linux.\n'
     '#endif\n'
     '}\n'
     '#endif\n'
     '\n'
     'int GetFrameInset() {\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '  return 4;\n'
     '#else\n'
     '  return 6;\n'
     '#endif\n'
     '}\n'
     '\n'
     'int GetPaddedFrameRadius() {\n'
     '  // Bluelium : même centre que le coin de la fenêtre.\n'
     '  return GetSystemWindowRadius() - GetFrameInset();\n'
     '}\n'
     '\n'
     'int GetWindowEdgeRadius(const views::Widget* widget) {\n'
     '  if (!widget || widget->IsFullscreen()) {\n'
     '    return GetGenericFrameRadius();\n'
     '  }\n'
     '#if !BUILDFLAG(IS_MAC)\n'
     '  if (widget->IsMaximized()) {\n'
     '    return GetGenericFrameRadius();\n'
     '  }\n'
     '#endif\n'
     '  return GetPaddedFrameRadius();\n'
     '}\n'),
  ('chrome/browser/ui/views/helium/frame_corner_radius.h',
     '\n'
     'int GetGenericFrameRadius();\n'
     'int GetSystemWindowRadius();\n'
     'int GetPaddedFrameRadius();\n'
     '\n',
     '\n'
     'namespace views {\n'
     'class Widget;\n'
     '}\n'
     '\n'
     'int GetGenericFrameRadius();\n'
     'int GetSystemWindowRadius();\n'
     '// Bluelium : écart entre le bord de la fenêtre et la page.\n'
     'int GetFrameInset();\n'
     'int GetPaddedFrameRadius();\n'
     "// Bluelium : arrondi d'un coin qui touche celui de la fenêtre. Une fenêtre\n"
     '// agrandie, en plein écran ou en mosaïque est carrée : rayon courant.\n'
     'int GetWindowEdgeRadius(const views::Widget* widget);\n'
     '\n'),
  ('chrome/browser/ui/views/helium/frame_corner_radius_mac.mm',
     'int GetSystemWindowRadius() {\n'
     '  if (@available(macOS 26, *)) {\n'
     '    return 17;\n'
     '  }\n',
     'int GetSystemWindowRadius() {\n'
     "  // Bluelium : rayon mesuré sur une fenêtre sans barre d'outils AppKit, le\n"
     '  // même sous macOS 26 et 27.\n'
     '  if (@available(macOS 26, *)) {\n'
     '    return 16;\n'
     '  }\n'),
  ('chrome/browser/ui/views/side_panel/side_panel.cc',
     '\n'
     'constexpr int kContentMargin = 5;\n'
     'constexpr int kResizeAreaMargin = 5;\n',
     '\n'
     '#if BUILDFLAG(IS_WIN)\n'
     'constexpr int kContentMargin = 3;  // Bluelium : 4 px du bord avec le trait\n'
     '#else\n'
     'constexpr int kContentMargin = 5;\n'
     '#endif\n'
     'constexpr int kResizeAreaMargin = 5;\n'),
  ('chrome/browser/ui/views/side_panel/side_panel.cc',
     '  const int generic_radius = GetGenericFrameRadius();\n'
     '  const bool is_fullscreen =\n'
     '      side_panel->GetWidget() && side_panel->GetWidget()->IsFullscreen();\n'
     '  const int window_edge_radius =\n'
     '      is_fullscreen ? generic_radius : GetPaddedFrameRadius();\n'
     '  const bool vertical_tabstrip_touches_window_edge =\n',
     '  const int generic_radius = GetGenericFrameRadius();\n'
     '  const int window_edge_radius = GetWindowEdgeRadius(side_panel->GetWidget());\n'
     '  const bool vertical_tabstrip_touches_window_edge =\n'),
  ('chrome/browser/ui/views/tabs/common/horizontal_tab_style_views.cc',
     '      bottom_left_corner_radius = 0;\n'
     '    }\n'
     '\n',
     '      bottom_left_corner_radius = 0;\n'
     '    }\n'
     '\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '    // Bluelium : le premier onglet touche le coin de la fenêtre, il le suit.\n'
     '    const views::Widget* const widget = delegate_->GetView()->GetWidget();\n'
     '    if (path_type != TabStyle::PathType::kHitTest && widget &&\n'
     '        !widget->IsMaximized() && !widget->IsFullscreen() &&\n'
     '        !delegate_->GetGroup().has_value() &&\n'
     '        !delegate_->GetAdjacentTab(/*leading=*/true)) {\n'
     '      top_left_corner_radius =\n'
     '          std::min(top_left_corner_radius, 4.0f * scale);\n'
     '    }\n'
     '#endif\n'
     '\n'),
  ('chrome/browser/ui/views/tabs/common/horizontal_tab_style_views.cc',
     '\n'
     '  const bool adjacent_to_header =\n',
     '\n'
     "  // Bluelium : le fond d'un groupe le sépare déjà de ses voisins.\n"
     '  if (left_tab->GetGroup() != right_tab->GetGroup()) {\n'
     '    return 0.0f;\n'
     '  }\n'
     '\n'
     '  const bool adjacent_to_header =\n'),
]
