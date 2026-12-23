"""Bluelium : surfaces, menus et boutons aux règles de la planche unifiée.

- Bulles, boîtes de dialogue et menus : rayon 16 (Helium : 8).
- Boutons : principal en pilule, les autres à 10 (Helium : rayon 7).
- Bouton secondaire (style par défaut) : fond teinté à 8 % de la couleur du
  texte, sans contour. Le bouton principal reste plein, à l'accent.
- Menus (⋯, clic droit, listes) : survol inséré de 6 px de chaque côté, coins
  de 10 (16 − 6, même centre que le menu), au lieu d'une bande d'un bord à l'autre.
"""

NEW_FILES = {}

EDITS = [
    (
        'ui/views/layout/helium_metrics.cc',
        '    case kButtonRadius:\n'
        '      return 7;\n'
        '    case kDialogRadius:\n'
        '    case kMenuRadius:\n'
        '    case kMenuAuxRadius:\n'
        '    case kMenuTouchRadius:\n'
        '      return 8;\n',
        '    // Bluelium : pilule par défaut ; MdTextButton met 10 aux secondaires.\n'
        '    case kButtonRadius:\n'
        '      return std::nullopt;\n'
        '    // Bluelium : surfaces à 16.\n'
        '    case kDialogRadius:\n'
        '    case kMenuRadius:\n'
        '    case kMenuAuxRadius:\n'
        '    case kMenuTouchRadius:\n'
        '      return 16;\n',
    ),
    # --- Bouton secondaire : teinté, sans contour ---------------------------
    (
        'ui/views/controls/button/md_text_button.cc',
        '  } else if (style_ == ui::ButtonStyle::kTonal) {\n'
        '    bg_color = color_provider->GetColor(\n'
        '        HasFocus() ? ui::kColorButtonBackgroundTonalFocused\n'
        '                   : ui::kColorButtonBackgroundTonal);\n'
        '    if (is_disabled) {\n'
        '      bg_color =\n'
        '          color_provider->GetColor(ui::kColorButtonBackgroundTonalDisabled);\n'
        '    }\n'
        '  }\n',
        '  } else if (style_ == ui::ButtonStyle::kTonal) {\n'
        '    bg_color = color_provider->GetColor(\n'
        '        HasFocus() ? ui::kColorButtonBackgroundTonalFocused\n'
        '                   : ui::kColorButtonBackgroundTonal);\n'
        '    if (is_disabled) {\n'
        '      bg_color =\n'
        '          color_provider->GetColor(ui::kColorButtonBackgroundTonalDisabled);\n'
        '    }\n'
        '    // Bluelium : même teinte que les autres boutons secondaires.\n'
        '    bg_color = SkColorSetA(\n'
        '        color_provider->GetColor(ui::kColorButtonForegroundTonal),\n'
        '        is_disabled ? 0x0A : 0x14);\n'
        '  } else if (style_ == ui::ButtonStyle::kDefault) {\n'
        '    // Bluelium : bouton secondaire teinté (8 % du texte), sans contour.\n'
        '    bg_color = SkColorSetA(\n'
        '        color_provider->GetColor(ui::kColorButtonForeground),\n'
        '        is_disabled ? 0x0A : 0x14);\n'
        '  }\n',
    ),
    (
        'ui/views/controls/button/md_text_button.cc',
        '  } else if (style_ == ui::ButtonStyle::kProminent ||\n'
        '             style_ == ui::ButtonStyle::kText ||\n'
        '             style_ == ui::ButtonStyle::kTonal) {\n'
        '    stroke_color = SK_ColorTRANSPARENT;\n',
        '  } else if (style_ == ui::ButtonStyle::kProminent ||\n'
        '             style_ == ui::ButtonStyle::kText ||\n'
        '             style_ == ui::ButtonStyle::kTonal ||\n'
        '             style_ == ui::ButtonStyle::kDefault) {  // Bluelium\n'
        '    stroke_color = SK_ColorTRANSPARENT;\n',
    ),
    # Principal et boutons de boîte de dialogue (tonal) en pilule.
    (
        'ui/views/controls/button/md_text_button.cc',
        '    return radii_.value();\n'
        '  }\n',
        '    return radii_.value();\n'
        '  }\n'
        '  // Bluelium : boutons secondaires au rayon des contrôles.\n'
        '  if (style_ != ui::ButtonStyle::kProminent &&\n'
        '      style_ != ui::ButtonStyle::kTonal) {\n'
        '    return gfx::RoundedCornersF(10.0f);\n'
        '  }\n',
    ),
    # --- Menus : survol inséré et arrondi -----------------------------------
    (
        'ui/views/controls/menu/menu_config.cc',
        '  separator_spacing_height = 4;\n'
        '  use_outer_border = false;\n',
        '  separator_spacing_height = 4;\n'
        '  use_outer_border = false;\n'
        '  item_corner_radius = 10;  // Bluelium : survol arrondi\n'
        '  rounded_menu_vertical_border_size = 6;  // Bluelium : comme les côtés\n'
        '  minimum_text_item_height = 30;  // Bluelium\n'
        '  separator_horizontal_border_padding = 16;  // Bluelium\n',
    ),
    (
        'ui/views/controls/menu/menu_config.cc',
        '  item_horizontal_border_padding = 12;\n',
        '  item_horizontal_border_padding = 16;  // Bluelium : 6 + 10\n',
    ),
    (
        'ui/views/controls/menu/menu_config.cc',
        '  separator_height = 17;\n',
        '  separator_height = 13;  // Bluelium : 6 px de chaque côté\n',
    ),
    # --- Boutons : 30 de haut, demi-gras, marges 14 (principal) et 12 --------
    (
        'ui/views/controls/button/md_text_button.cc',
        '  int target_height = LayoutProvider::GetControlHeightForFont(\n'
        '      label()->GetTextContext(), style::STYLE_PRIMARY, label()->font_list());\n'
        '\n'
        '  int label_height = label()->GetPreferredSize({}).height();\n',
        '  int label_height = label()->GetPreferredSize({}).height();\n'
        '  // Bluelium : contrôles de 30 (32 moins le bord retiré plus bas).\n'
        '  int target_height = std::max(32, label_height);\n',
    ),
    (
        'ui/views/controls/button/md_text_button.cc',
        '      DISTANCE_BUTTON_HORIZONTAL_PADDING);\n'
        '  int left_padding = right_padding;\n',
        '      DISTANCE_BUTTON_HORIZONTAL_PADDING);\n'
        '  // Bluelium : bouton secondaire un peu plus étroit.\n'
        '  if (style_ != ui::ButtonStyle::kProminent) {\n'
        '    right_padding = std::min(right_padding, 12);\n'
        '  }\n'
        '  int left_padding = right_padding;\n',
    ),
    (
        'ui/views/controls/button/md_text_button.cc',
        '              button_style == ui::ButtonStyle::kProminent);\n'
        '  UpdateColors();\n',
        '              button_style == ui::ButtonStyle::kProminent);\n'
        '  UpdatePadding();  // Bluelium : la marge dépend du style\n'
        '  UpdateColors();\n',
    ),
    (
        'ui/views/style/typography_provider.cc',
        '      details.size_delta = gfx::PlatformFont::GetFontSizeDelta(13);\n'
        '      details.weight = MediumWeightForUI();\n',
        '      details.size_delta = gfx::PlatformFont::GetFontSizeDelta(13);\n'
        '      details.weight = gfx::Font::Weight::SEMIBOLD;  // Bluelium\n',
    ),
    (
        'ui/views/controls/menu/menu_item_view.cc',
        '  } else if (paint_as_selected) {\n'
        '    gfx::Rect item_bounds = GetLocalBounds();\n'
        '    item_bounds.Inset(GetHighlightInsets());\n',
        '  } else if (paint_as_selected) {\n'
        '    gfx::Rect item_bounds = GetLocalBounds();\n'
        '    item_bounds.Inset(GetHighlightInsets());\n'
        '    // Bluelium : survol inséré de 6 px, coins de 10 (MenuConfig).\n'
        '    if (!menu_item_background_.has_value()) {\n'
        '      item_bounds.Inset(gfx::Insets::VH(0, 6));\n'
        '    }\n',
    ),
]
