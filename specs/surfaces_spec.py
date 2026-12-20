"""Bluelium : surfaces, menus et boutons aux règles de la planche unifiée.

- Bulles, boîtes de dialogue et menus : rayon 14 (Helium : 8).
- Boutons : en pilule (Helium : rayon 7).
- Bouton secondaire (style par défaut) : fond teinté à 8 % de la couleur du
  texte, sans contour. Le bouton principal reste plein, à l'accent.
- Menus (⋯, clic droit, listes) : survol inséré de 6 px de chaque côté, coins
  de 6, au lieu d'une bande d'un bord à l'autre.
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
        '    // Bluelium : boutons en pilule (jeton kFull de Chromium).\n'
        '    case kButtonRadius:\n'
        '      return std::nullopt;\n'
        '    // Bluelium : surfaces à 14.\n'
        '    case kDialogRadius:\n'
        '    case kMenuRadius:\n'
        '    case kMenuAuxRadius:\n'
        '    case kMenuTouchRadius:\n'
        '      return 14;\n',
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
    # --- Menus : survol inséré et arrondi -----------------------------------
    (
        'ui/views/controls/menu/menu_config.cc',
        '  separator_spacing_height = 4;\n'
        '  use_outer_border = false;\n',
        '  separator_spacing_height = 4;\n'
        '  use_outer_border = false;\n'
        '  item_corner_radius = 6;  // Bluelium : survol arrondi\n',
    ),
    (
        'ui/views/controls/menu/menu_item_view.cc',
        '  } else if (paint_as_selected) {\n'
        '    gfx::Rect item_bounds = GetLocalBounds();\n'
        '    item_bounds.Inset(GetHighlightInsets());\n',
        '  } else if (paint_as_selected) {\n'
        '    gfx::Rect item_bounds = GetLocalBounds();\n'
        '    item_bounds.Inset(GetHighlightInsets());\n'
        '    // Bluelium : survol inséré de 6 px, coins de 6 (MenuConfig).\n'
        '    if (!menu_item_background_.has_value()) {\n'
        '      item_bounds.Inset(gfx::Insets::VH(0, 6));\n'
        '    }\n',
    ),
]
