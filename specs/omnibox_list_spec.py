"""Bluelium : liste de la barre d'adresse aux règles unifiées (planche 3).

Le champ s'ouvre en liste : surface à 16, marge de 6, lignes de 38 aux coins
de 10 (16 − 6, même centre). Icônes et textes restent alignés sur ceux du
champ : la marge passe de 4 à 6, leurs retraits perdent donc 2.
"""

V = 'chrome/browser/ui/views/'
O = V + 'omnibox/'

NEW_FILES = {}

EDITS = [
    (
        V + 'chrome_layout_provider.cc',
        '    case kOmniboxExpandedRadius:\n'
        '      return GetCornerRadiusMetric(GetShapeSysToken(token));\n',
        '      return GetCornerRadiusMetric(GetShapeSysToken(token));\n'
        '    case kOmniboxExpandedRadius:\n'
        '      return 16;  // Bluelium : surfaces à 16\n',
    ),
    (
        O + 'omnibox_result_view.cc',
        'constexpr float kIPHBackgroundBorderRadius = 8;\n',
        'constexpr float kIPHBackgroundBorderRadius = 10;  // Bluelium\n',
    ),
    (
        O + 'omnibox_row_view.cc',
        '  return gfx::Insets::TLBR(2, 4, 0, 4);\n',
        '  return gfx::Insets::TLBR(2, 6, 0, 6);  // Bluelium : marge de 6\n',
    ),
    (
        O + 'omnibox_popup_view_views.cc',
        '  if (popup_height != 0) {\n'
        '    popup_height += 4;\n',
        '  if (popup_height != 0) {\n'
        '    popup_height += 6;  // Bluelium : comme les côtés\n',
    ),
    (
        O + 'omnibox_match_cell_view.cc',
        '  return IsSpaciousUiDensity() ? 40 : 28;\n',
        '  // Bluelium : lignes de 38.\n'
        '  return IsSpaciousUiDensity() ? 40 : 38;\n',
    ),
    (
        O + 'omnibox_match_cell_view.cc',
        '  return GetLocationBarIconX() - 3 + kUniformRowHeightIconSize / 2 -\n',
        '  // Bluelium : -5 au lieu de -3, la marge des lignes a pris 2.\n'
        '  return GetLocationBarIconX() - 5 + kUniformRowHeightIconSize / 2 -\n',
    ),
    (
        O + 'omnibox_match_cell_view.cc',
        '  return GetLocationBarTextX() - 1;\n',
        '  return GetLocationBarTextX() - 3;  // Bluelium : même raison\n',
    ),
]
