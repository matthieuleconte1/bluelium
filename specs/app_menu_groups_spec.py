"""Bluelium : menu ⋯, le zoom et l'édition chacun dans un seul groupe.

Groupe de 30 teinté à 8 %, rayon 10, marge 4 ; boutons de 22 au rayon 6. Plus
de traits entre les boutons ni de pastille derrière chacun au repos.
"""

F = 'chrome/browser/ui/views/toolbar/app_menu.cc'
FULL = '        fullscreen_button_->GetPreferredSize().width() + kFullscreenPadding;\n'

NEW_FILES = {}

EDITS = [
    (
        F,
        '// Extra horizontal space to reserve for the fullscreen button.\n'
        'constexpr int kFullscreenPadding = 74;\n',
        '// Bluelium : bouton plein écran de la même largeur que les autres.\n',
    ),
    (
        F,
        '#else\n'
        'constexpr int kFullscreenPadding = 38;\n'
        'constexpr int kZoomLabelHorizontalPadding = 2;\n'
        '#endif\n',
        '#else\n'
        'constexpr int kZoomLabelHorizontalPadding = 2;\n'
        '#endif\n'
        '\n'
        '// Bluelium : groupe de boutons du menu (30, rayon 10, marge 4).\n'
        'constexpr int kGroupHeight = 30;\n'
        'constexpr int kGroupRadius = 10;\n'
        'constexpr int kGroupPadding = 4;\n'
        '// Du groupe au bord du menu : 6 (survol inséré) + 10.\n'
        'constexpr int kGroupEndMargin = 16;\n'
        'constexpr int kGroupButtonWidth = 26;\n'
        'constexpr int kGroupButtonHeight = 22;\n'
        'constexpr int kGroupButtonRadius = 6;\n'
        'constexpr int kZoomLabelMinWidth = 48;\n',
    ),
    # --- Boutons : rien au repos, survol 26 × 22 au rayon 6 -----------------
    (
        F,
        '    if (state == views::Button::STATE_DISABLED) {\n'
        '      return;\n'
        '    }\n'
        '\n'
        '    gfx::Rect bounds_rect = bounds;\n',
        '    if (state == views::Button::STATE_DISABLED) {\n'
        '      return;\n'
        '    }\n'
        '    // Bluelium : le groupe est peint par AppMenuView.\n'
        '    if (state == views::Button::STATE_NORMAL &&\n'
        '        shape_ == ButtonShape::kCircular) {\n'
        '      return;\n'
        '    }\n'
        '\n'
        '    gfx::Rect bounds_rect = bounds;\n',
    ),
    (
        F,
        '      constexpr int kCircularButtonSize = 28;\n'
        '      bounds_rect.ClampToCenteredSize(\n'
        '          gfx::Size(kCircularButtonSize, kCircularButtonSize));\n'
        '      menu_item.corner_radius = 8;\n',
        '      // Bluelium : 26 × 22, rayon 6 (10 − 4).\n'
        '      bounds_rect.ClampToCenteredSize(\n'
        '          gfx::Size(kGroupButtonWidth, kGroupButtonHeight));\n'
        '      menu_item.corner_radius = kGroupButtonRadius;\n',
    ),
    (
        F,
        '        InMenuButtonBackground::ButtonType::kLeadingBorder,\n'
        '        InMenuButtonBackground::ButtonShape::kCircular));\n',
        '        InMenuButtonBackground::ButtonType::kNoBorder,  // Bluelium\n'
        '        InMenuButtonBackground::ButtonShape::kCircular));\n',
    ),
    (
        F,
        '    SetBackground(std::make_unique<InMenuButtonBackground>(type, shape));\n'
        '    SetBorder(views::CreateEmptyBorder(\n'
        '        gfx::Insets::TLBR(0, kHorizontalPadding, 0, kHorizontalPadding)));\n',
        '    SetBackground(std::make_unique<InMenuButtonBackground>(type, shape));\n'
        '    // Bluelium : 26 de large avec une icône de 16.\n'
        '    SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(0, 5)));\n',
    ),
    # --- Le groupe ----------------------------------------------------------
    (
        F,
        '  AppMenuView(const AppMenuView&) = delete;\n'
        '  AppMenuView& operator=(const AppMenuView&) = delete;\n'
        '  ~AppMenuView() override = default;\n',
        '  AppMenuView(const AppMenuView&) = delete;\n'
        '  AppMenuView& operator=(const AppMenuView&) = delete;\n'
        '  ~AppMenuView() override = default;\n'
        '\n'
        '  // Bluelium : un seul fond, à 8 % du texte, derrière tous les boutons.\n'
        '  void OnPaintBackground(gfx::Canvas* canvas) override {\n'
        '    gfx::Rect group(0, 0, width() - kGroupEndMargin, height());\n'
        '    group.ClampToCenteredSize(gfx::Size(group.width(), kGroupHeight));\n'
        '    cc::PaintFlags flags;\n'
        '    flags.setAntiAlias(true);\n'
        '    flags.setColor(SkColorSetA(\n'
        '        GetColorProvider()->GetColor(ui::kColorMenuItemForeground), 0x14));\n'
        '    canvas->DrawRoundRect(gfx::RectF(GetMirroredRect(group)), kGroupRadius,\n'
        '                          flags);\n'
        '  }\n',
    ),
] + [
    (
        F,
        f'        IDS_{nom}, InMenuButtonBackground::ButtonType::kLeadingBorder,{fin}',
        f'        IDS_{nom}, InMenuButtonBackground::ButtonType::kNoBorder,{fin}',
    )
    for nom, fin in (('CUT', ' menu_model,\n'), ('COPY', '\n'), ('PASTE', '\n'))
] + [
    (
        F,
        '        GetMaxChildViewPreferredWidth() * static_cast<int>(children().size()),\n'
        '        0};\n',
        '        // Bluelium : marges du groupe comprises.\n'
        '        GetMaxChildViewPreferredWidth() * static_cast<int>(children().size()) +\n'
        '            2 * kGroupPadding + kGroupEndMargin,\n'
        '        0};\n',
    ),
    (
        F,
        '    int width = GetMaxChildViewPreferredWidth();\n'
        '    int x = 0;\n',
        '    int width = GetMaxChildViewPreferredWidth();\n'
        '    int x = kGroupPadding;  // Bluelium\n',
    ),
    # --- Zoom : −, pourcentage centré, +, plein écran ------------------------
    (
        F,
        '    zoom_label->SetHorizontalAlignment(gfx::ALIGN_RIGHT);\n',
        '    zoom_label->SetHorizontalAlignment(gfx::ALIGN_CENTER);  // Bluelium\n',
    ),
    (
        F,
        '    // The increment/decrement button are forced to the same width.\n'
        '    int button_width = std::max(increment_button_->GetPreferredSize().width(),\n'
        '                                decrement_button_->GetPreferredSize().width());\n'
        '    int fullscreen_width =\n' + FULL,
        '    // Bluelium : les trois boutons ont la même largeur.\n',
    ),
    (
        F,
        '        button_width + GetZoomLabelMaxWidth() + button_width + fullscreen_width,\n'
        '        0);\n',
        '        3 * kGroupButtonWidth + GetZoomLabelMaxWidth() + 2 * kGroupPadding +\n'
        '            kGroupEndMargin,\n'
        '        0);\n',
    ),
    (
        F,
        '    int x = 0;\n'
        '    int button_width = std::max(increment_button_->GetPreferredSize().width(),\n'
        '                                decrement_button_->GetPreferredSize().width());\n'
        '    gfx::Rect bounds(0, 0, button_width, height());\n',
        '    int x = kGroupPadding;  // Bluelium\n'
        '    const int button_width = kGroupButtonWidth;\n'
        '    gfx::Rect bounds(x, 0, button_width, height());\n',
    ),
    (
        F,
        '    bounds.set_width(fullscreen_button_->GetPreferredSize().width() +\n'
        '                     kFullscreenPadding);\n',
        '    bounds.set_width(button_width);  // Bluelium\n',
    ),
    (
        F,
        '      zoom_label_max_width_ = max_w + border_width;\n',
        '      // Bluelium : 48 au moins, le groupe ne bouge pas avec le zoom.\n'
        '      zoom_label_max_width_ =\n'
        '          std::max(kZoomLabelMinWidth, max_w + border_width);\n',
    ),
]
