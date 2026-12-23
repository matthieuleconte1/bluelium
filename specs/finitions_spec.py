"""Bluelium : derniers écarts avec les planches validées.

- Barre d'outils : boutons au rayon 10 (ils étaient ronds), survol à 8 % et
  appui à 14 % de la couleur du texte partout.
- Pastille des extensions : boutons de 22, marge de 4, 2 px entre eux.
- Barre d'adresse : puces et icônes de 22 au rayon 6.
- Recherche dans la page : surface à 16, champ de 30, boutons de 30.
- Téléchargements : survol inséré de 6 au rayon 10, titre 13 demi-gras.
- Thèmes : le choix est marqué par un anneau, sans coche.
- Paramètres : entrées du menu de 34 au rayon 10, champ de recherche de 38.
- Nouvel onglet : tuiles au rayon 16 et ombre fine, comme le champ.

En dernier : modifie des lignes écrites par d'autres specs.
"""

NEW_FILES = {}

V = 'chrome/browser/ui/views/'
E = V + 'extensions/extensions_toolbar_desktop.cc'
LC = 'chrome/browser/ui/layout_constants.cc'
MIX = 'chrome/browser/ui/color/chrome_color_mixers.cc'
PRISM = 'ui/color/glyphe_prism.cc'
FIND = V + 'find_bar_view.cc'
ROW = V + 'download/bubble/download_bubble_row_view.cc'
DIALOG = V + 'download/bubble/download_dialog_view.cc'
CR = 'ui/webui/resources/cr_elements/'
PICKER = 'ui/webui/resources/cr_components/theme_color_picker/'
CC = 'chrome/browser/resources/side_panel/customize_chrome/'
SHIMMER = 'third_party/shimmer/assets/index-Df-yEg5a.css'

OMBRE = ('box-shadow:0 1px 2px rgba(13,28,100,.12),'
         '0 0 0 .5px rgba(13,28,100,.08)')

EDITS = [
    # --- Survol 8 %, appui 14 % de la couleur du texte ------------------------
    (PRISM,
     '  const SkColor tint = p->dark ? p->text : p->accent;\n',
     '  const SkColor tint = p->text;  // Bluelium : l’accent reste aux actions\n'),
    (PRISM,
     '  mixer[kColorSysStateRippleNeutralOnSubtle] = {SkColorSetA(tint, 0x29)};\n'
     '  mixer[kColorSysStateHeaderHover] = {SkColorSetA(tint, 0x1a)};\n',
     '  mixer[kColorSysStateRippleNeutralOnSubtle] = {SkColorSetA(tint, 0x24)};\n'
     '  mixer[kColorSysStateHeaderHover] = {SkColorSetA(tint, 0x14)};\n'),
    (PRISM,
     '    const SkColor header_tint = h.dark ? h.text : h.accent;\n',
     '    const SkColor header_tint = h.text;  // Bluelium\n'),
    (PRISM,
     '    header[kColorSysStateHeaderHover] = {SkColorSetA(header_tint, 0x1a)};\n',
     '    header[kColorSysStateHeaderHover] = {SkColorSetA(header_tint, 0x14)};\n'),
    (MIX,
     '        prism->dark ? prism->text : prism->accent, prism->field,\n'
     '        SkAlpha{0x14})};\n',
     '        prism->text, prism->field, SkAlpha{0x14})};  // Bluelium\n'),
    (MIX,
     '    p[kColorOmniboxIconHover] = {SkColorSetA(prism->text, 0x1a)};\n'
     '    p[kColorOmniboxIconPressed] = {SkColorSetA(prism->text, 0x2e)};\n',
     '    p[kColorOmniboxIconHover] = {SkColorSetA(prism->text, 0x14)};\n'
     '    p[kColorOmniboxIconPressed] = {SkColorSetA(prism->text, 0x24)};\n'),
    (MIX,
     '      p[kColorToolbarInkDropRipple] = {SkColorSetA(prism->text, 0x1f)};\n',
     '      p[kColorToolbarInkDropRipple] = {SkColorSetA(prism->text, 0x24)};\n'),
    # --- Barre d'outils : rayon 10 --------------------------------------------
    (V + 'toolbar/toolbar_button.cc',
     '  return GetTargetSize().height() / 2;  // Glyphe: boutons circulaires de 30px\n',
     '  // Bluelium : rayon des contrôles.\n'
     '  return std::min(10, GetTargetSize().height() / 2);\n'),
    (V + 'toolbar/toolbar_ink_drop_util.cc',
     '    const int radii = ChromeLayoutProvider::Get()->GetCornerRadiusMetric(\n'
     '        views::Emphasis::kHigh, rect.size());\n',
     '    // Bluelium : rayon des contrôles.\n'
     '    const int radii = std::min(10, rect.height() / 2);\n'),
    (V + 'toolbar/toolbar_action_view.cc',
     '      views::InstallRoundRectHighlightPathGenerator(this, gfx::Insets(), 15);\n',
     '      views::InstallRoundRectHighlightPathGenerator(this, gfx::Insets(), 10);\n'),
    # --- Pastille des extensions ----------------------------------------------
    (E,
     'constexpr int kBlueliumGroupHorizontalPadding = 4;\n'
     'constexpr float kBlueliumGroupCornerRadius = 10.0f;\n',
     'constexpr int kBlueliumGroupHorizontalPadding = 4;\n'
     'constexpr float kBlueliumGroupCornerRadius = 10.0f;\n'
     'constexpr int kBlueliumGroupButtonSize = 22;\n'
     '\n'
     '// Bluelium : survol de 22 au rayon 6 (10 − 4) dans la pastille ; un bouton\n'
     '// avec du texte garde sa largeur.\n'
     'class BlueliumGroupHighlightPathGenerator\n'
     '    : public views::HighlightPathGenerator {\n'
     ' public:\n'
     '  SkPath GetHighlightPath(const views::View* view) override {\n'
     '    gfx::Rect rect(view->size());\n'
     '    const int width = rect.width() <= 30\n'
     '                          ? std::min(rect.width(), kBlueliumGroupButtonSize)\n'
     '                          : rect.width();\n'
     '    rect.ClampToCenteredSize(gfx::Size(width, kBlueliumGroupButtonSize));\n'
     '    return SkPath::RRect(\n'
     '        SkRRect::MakeRectXY(gfx::RectToSkRect(rect), 6, 6));\n'
     '  }\n'
     '};\n'),
    (E,
     '#include "ui/color/bluelium_dark_outline.h"\n',
     '#include "third_party/skia/include/core/SkPath.h"\n'
     '#include "third_party/skia/include/core/SkRRect.h"\n'
     '#include "ui/color/bluelium_dark_outline.h"\n'
     '#include "ui/gfx/geometry/skia_conversions.h"\n'
     '#include "ui/views/controls/highlight_path_generator.h"\n'),
    (E,
     '  if (details.is_add && details.parent == this) {\n',
     '  if (details.is_add && details.parent == this) {\n'
     '    // Le bouclier du bloqueur garde son propre survol.\n'
     '    auto* const action = views::AsViewClass<ToolbarActionView>(details.child);\n'
     '    if (action ? action->view_model()->GetId() != kBlueliumBlockerActionId\n'
     '               : views::IsViewClass<ToolbarButton>(details.child)) {\n'
     '      views::HighlightPathGenerator::Install(\n'
     '          details.child,\n'
     '          std::make_unique<BlueliumGroupHighlightPathGenerator>());\n'
     '    }\n'),
    (E,
     '  return browser_view\n'
     '             ? browser_view->toolbar_button_provider()->GetToolbarButtonSize()\n'
     '             : kDefaultSize;\n',
     '  // Bluelium : 22 de large dans la pastille, hauteur de la barre.\n'
     '  gfx::Size size =\n'
     '      browser_view\n'
     '          ? browser_view->toolbar_button_provider()->GetToolbarButtonSize()\n'
     '          : kDefaultSize;\n'
     '  size.set_width(kBlueliumGroupButtonSize);\n'
     '  return size;\n'),
    # --- Barre d'adresse : puces de 22 ----------------------------------------
    (LC,
     '    case LayoutConstant::kLocationBarPageInfoIconVerticalPadding:\n'
     '      return touch_ui ? 3 : 2;\n',
     '    case LayoutConstant::kLocationBarPageInfoIconVerticalPadding:\n'
     '      return touch_ui ? 3 : 4;  // Bluelium : 30 − 2 × 4 = 22\n'),
    (LC,
     '    case LayoutConstant::kLocationBarTrailingDecorationEdgePadding:\n'
     '      return touch_ui ? 3 : 2;\n',
     '    case LayoutConstant::kLocationBarTrailingDecorationEdgePadding:\n'
     '      return touch_ui ? 3 : 4;  // Bluelium\n'),
    (LC,
     '      return gfx::Insets::VH(2, spacious ? 2 : 3);\n',
     '      return gfx::Insets::VH(3, 3);  // Bluelium : 16 + 2 × 3 = 22\n'),
    # --- Recherche dans la page -----------------------------------------------
    (FIND,
     '  views::ConfigureVectorImageButton(button);\n'
     '  views::InstallCircleHighlightPathGenerator(button);\n',
     '  views::ConfigureVectorImageButton(button);\n'
     '  // Bluelium : boutons de 30 au rayon 10.\n'
     '  button->SetBorder(nullptr);\n'
     '  button->SetPreferredSize(gfx::Size(30, 30));\n'
     '  button->SetImageHorizontalAlignment(views::ImageButton::ALIGN_CENTER);\n'
     '  button->SetImageVerticalAlignment(views::ImageButton::ALIGN_MIDDLE);\n'
     '  views::InstallRoundRectHighlightPathGenerator(button, gfx::Insets(), 10);\n'),
    (FIND,
     '  const auto image_button_margins =\n'
     '      toast_control_vertical_margin + vector_button_horizontal_margin;\n',
     '  // Bluelium : 2 px entre les boutons.\n'
     '  const auto image_button_margins = gfx::Insets::TLBR(0, 2, 0, 0);\n'),
    (FIND,
     '  const auto vector_button_horizontal_margin =\n'
     '      gfx::Insets::TLBR(0, horizontal_margin.left() - vector_button.left(), 0,\n'
     '                        horizontal_margin.right() - vector_button.right());\n'
     '  const auto toast_control_vertical_margin = gfx::Insets::VH(kBasePadding, 0);\n',
     '  // Bluelium : marges des boutons fixées plus bas.\n'),
    (FIND,
     '  textfield_hover_padding.set_top_bottom(0, 0);\n',
     '  textfield_hover_padding = gfx::Insets::VH(5, 10);  // Bluelium\n'),
    (FIND,
     '              gfx::Insets::VH(0, kBasePadding * 2))\n',
     '              gfx::Insets(6))  // Bluelium : 16 − 10\n'),
    (FIND,
     '                               toast_control_vertical_margin +\n'
     '                                   horizontal_margin - textfield_hover_padding)\n',
     '                               gfx::Insets())\n'),
    (FIND,
     '  const float corner_radius = layout_provider->GetCornerRadiusMetric(\n'
     '      ChromeShapeContextTokens::kFindBarViewRadius);\n',
     '  const float corner_radius = 16;  // Bluelium : surface\n'),
    (FIND,
     '  find_text_->SetFontList(\n',
     '  // Bluelium : champ de 30 au rayon 10.\n'
     '  find_text_->SetBackgroundEnabled(false);\n'
     '  find_text_->SetBackground(\n'
     '      views::CreateRoundedRectBackground(ui::kColorSysOmniboxContainer, 10));\n'
     '  find_text_->SetFontList(\n'),
    # --- Téléchargements ------------------------------------------------------
    (LC,
     '      return gfx::Insets::VH(8, 20);\n',
     '      return gfx::Insets::VH(8, 14);  // Bluelium : 6 + 8\n'),
    (ROW,
     '  views::InstallRectHighlightPathGenerator(this);\n',
     '  // Bluelium : survol inséré de 6, au rayon 10 (16 − 6).\n'
     '  views::InstallRoundRectHighlightPathGenerator(this, gfx::Insets::VH(0, 6),\n'
     '                                                10);\n'),
    (DIALOG,
     '  title->SetTextStyle(views::style::STYLE_HEADLINE_4);\n',
     '  title->SetTextStyle(views::style::STYLE_BODY_3_BOLD);  // Bluelium\n'),
    # --- Thèmes : anneau, sans coche ------------------------------------------
    (PICKER + 'theme_color.css',
     '  --cr-theme-color-border-radius: 8px;\n',
     '  --cr-theme-color-border-radius: 10px;  /* Bluelium */\n'),
    (PICKER + 'theme_color.css',
     '#background {\n'
     '  fill: var(--cr-theme-color-background-color);\n',
     '/* Bluelium : choix marqué par un anneau d’accent, à 2 px de la tuile. */\n'
     ':host([checked]) svg {\n'
     '  outline: 2px solid var(--color-theme-color-picker-checkmark-background,\n'
     '      var(--cr-fallback-color-primary));\n'
     '  outline-offset: 2px;\n'
     '}\n'
     '\n'
     '#background {\n'
     '  fill: var(--cr-theme-color-background-color);\n'),
    (PICKER + 'check_mark_wrapper.css',
     ':host(:not([checked])) svg {\n',
     '/* Bluelium : l’anneau de la tuile suffit. */\n'
     ':host > svg {\n'),
    (CC + 'check_mark_wrapper.css',
     ':host(:not([checked])) #circle {\n',
     '/* Bluelium : l’anneau suffit quand il est affiché. */\n'
     ':host(:not([checkmark-border-hidden])) #circle,\n'
     ':host(:not([checked])) #circle {\n'),
    (CC + 'check_mark_wrapper.css',
     '  border: 2px solid\n'
     '      var(--customize-chrome-check-mark-wrapper-background) !important;\n',
     '  outline: 2px solid\n'
     '      var(--customize-chrome-check-mark-wrapper-background) !important;\n'
     '  outline-offset: 2px;\n'),
] + [
    # La tuile ne rétrécit plus : l'anneau est autour d'elle.
    (CC + fichier,
     f'{selecteur}[checked] .image-container {{\n'
     '  padding-top: calc(100% - 4px);\n'
     '  width: calc(100% - 4px);\n'
     '}\n',
     '/* Bluelium : l’anneau est autour de la tuile, qui garde sa taille. */\n')
    for fichier, selecteur in (
        ('themes.css', 'customize-chrome-check-mark-wrapper'),
        ('categories.css', 'customize-chrome-check-mark-wrapper'),
        ('wallpaper_search/wallpaper_search.css', '.image-check-mark'))
] + [
    # --- Paramètres -----------------------------------------------------------
    ('chrome/browser/resources/settings/settings_menu/settings_menu.css',
     ':host * {\n'
     '  -webkit-tap-highlight-color: transparent;\n'
     '}\n',
     ':host * {\n'
     '  -webkit-tap-highlight-color: transparent;\n'
     '}\n'
     '\n'
     '/* Bluelium : entrées de 34 au rayon 10, choix en carte claire. */\n'
     ':host .cr-nav-menu-item {\n'
     '  --cr-nav-menu-item-color: var(--cr-primary-text-color);\n'
     '  --cr-nav-menu-item-color-selected: var(--cr-primary-text-color);\n'
     '  --cr-nav-menu-item-icon-color: var(--cr-secondary-text-color);\n'
     '  --cr-nav-menu-item-icon-color-hover: var(--cr-primary-text-color);\n'
     '  --cr-nav-menu-item-icon-color-selected: var(--cr-primary-text-color);\n'
     '  --cr-nav-menu-item-background-color-hover: color-mix(in srgb,\n'
     '      var(--cr-primary-text-color) 8%, transparent);\n'
     '  --cr-nav-menu-item-background-color-selected:\n'
     '      var(--cr-card-background-color);\n'
     '  --iron-icon-height: 18px;\n'
     '  --iron-icon-width: 18px;\n'
     '  border-radius: 10px;\n'
     '  font-size: 13px;\n'
     '  margin-block-end: 2px;\n'
     '  min-height: 34px;\n'
     '  padding-block: 0;\n'
     '  padding-inline: 10px;\n'
     '}\n'
     '\n'
     ':host .cr-nav-menu-item cr-icon {\n'
     '  margin-inline-end: 10px;\n'
     '}\n'
     '\n'
     ':host .cr-nav-menu-item[selected] {\n'
     '  box-shadow: 0 1px 2px rgba(13, 28, 100, .12),\n'
     '      0 0 0 .5px rgba(13, 28, 100, .08);\n'
     '}\n'),
    (CR + 'cr_toolbar/cr_toolbar_search_field.css',
     '  height: 36px;\n',
     '  height: 38px;  /* Bluelium */\n'),
    (CR + 'cr_toolbar/cr_toolbar_search_field.css',
     '  --cr-toolbar-search-field-border-radius: 6px;\n',
     '  --cr-toolbar-search-field-border-radius: 10px;  /* Bluelium */\n'),
    ('ui/color/material_ui_color_mixer.cc',
     '  mixer[kColorToolbarSearchFieldBackground] = {kColorSysBaseContainerElevated};\n',
     '  // Bluelium : même fond que la barre d’adresse.\n'
     '  mixer[kColorToolbarSearchFieldBackground] = {kColorSysOmniboxContainer};\n'),
    # --- Nouvel onglet --------------------------------------------------------
    (SHIMMER,
     'border-radius:calc(var(--size) * .28);flex-shrink:0;',
     f'border-radius:calc(var(--size) / 3);{OMBRE};flex-shrink:0;'),
    (SHIMMER,
     '.search.svelte-1n46o8q .keyword .input-accessory{',
     f'.search.svelte-1n46o8q .input-field{{{OMBRE}}}'
     '.search.svelte-1n46o8q .keyword .input-accessory{'),
]
