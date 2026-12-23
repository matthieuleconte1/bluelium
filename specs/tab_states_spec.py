"""Bluelium : états d'onglet (planche « Améliorations »).

- Onglet : rayon 10, comme tout contrôle.
- Groupe : une seule pastille teintée à 16 % de sa couleur tient le nom et les
  onglets ensemble, sans trait sous la barre. Dedans, nom et onglets font 22
  (30 − 2 × 4) au rayon 6 (10 − 4).
- Chargement : un anneau fin de 12 remplace l'icône du site jusqu'à l'arrivée
  de la page.
- Veille : un contour seul et une lune, la page a libéré sa mémoire.
"""
import runpy
from pathlib import Path

# Même conversion SVG → .icon que les autres icônes.
_icones = runpy.run_path(str(Path(__file__).with_name('icons_spec.py')))
_icones['SVG']['veille'] = (
    'M19.5 14.2A8 8 0 1 1 9.8 4.5a6.4 6.4 0 0 0 9.7 9.7z')

T = 'chrome/browser/ui/views/tabs/'
H = T + 'common/horizontal_tab_style_views.cc'
G = T + 'common/tab_group_style.cc'
U = T + 'tab_group_underline.cc'
I = T + 'tab/tab_icon.cc'
V = 'chrome/app/vector_icons/'

NEW_FILES = {
    V + 'bluelium_veille.icon': _icones['icone']('veille', 16),
}

EDITS = [
    # --- Rayon 10 -----------------------------------------------------------
    (
        'chrome/browser/ui/tabs/tab_style.cc',
        'int TabStyle::GetTopCornerRadius() const {\n  return 8;\n',
        'int TabStyle::GetTopCornerRadius() const {\n'
        '  return 10;  // Bluelium : rayon des contrôles\n',
    ),
    (
        T + 'tab_strip.cc',
        '  canvas->DrawRoundRect(bounds, 8.f, flags);\n',
        '  // Bluelium : 10, ou 6 dans la pastille d’un groupe.\n'
        '  canvas->DrawRoundRect(bounds, bounds.height() < 28.f ? 6.f : 10.f, flags);\n',
    ),
    # --- Onglet peint de 30, même centre ; la zone de clic garde 32 ----------
    (
        H,
        '      // Glyphe: 30px painted height; top padding is outside this height.\n'
        '      tab_height -=\n'
        '          GetLayoutConstant(LayoutConstant::kTabstripToolbarOverlap) * scale;\n',
        '      tab_height = 30 * scale;  // Bluelium : hauteur des contrôles\n',
    ),
    (
        H,
        '    float top = aligned_bounds.y() + 4.0f * scale;  // Glyphe : 4 px au-dessus, 4 px avant l’adresse\n',
        '    // Bluelium : onglet peint de 30, centré sur la zone de clic de 32.\n'
        '    float top = aligned_bounds.y() +\n'
        '                (path_type == TabStyle::PathType::kHitTest ? 4.0f : 5.0f) * scale;\n',
    ),
    # --- Groupe : onglets de 22 dans la pastille ------------------------------
    (
        H,
        '    // Glyphe : vue divisée, les deux moitiés forment une seule pastille.\n'
        '    if (delegate_->IsLeftSplitTab()) {\n',
        '    // Bluelium : dans un groupe, l’onglet tient dans la pastille (marge 4).\n'
        '    if (path_type != TabStyle::PathType::kHitTest &&\n'
        '        delegate_->GetGroup().has_value() &&\n'
        '        !delegate_->IsInFocusedGroup()) {\n'
        '      top += 4.0f * scale;\n'
        '      bottom -= 4.0f * scale;\n'
        '      // 2 px entre deux onglets du groupe, 4 px avant le bord de la pastille.\n'
        '      const TabStyleViewDelegate* const next =\n'
        '          delegate_->GetAdjacentTab(/*leading=*/false);\n'
        '      const bool last = !next || next->GetGroup() != delegate_->GetGroup();\n'
        '      left = aligned_bounds.x();\n'
        '      right = aligned_bounds.right() - (last ? 5.0f : 3.0f) * scale;\n'
        '      top_left_corner_radius = top_right_corner_radius =\n'
        '          bottom_left_corner_radius = bottom_right_corner_radius =\n'
        '              std::min(content_corner_radius, 6.0f * scale);\n'
        '    }\n'
        '\n'
        '    // Glyphe : vue divisée, les deux moitiés forment une seule pastille.\n'
        '    if (delegate_->IsLeftSplitTab()) {\n',
    ),
    (
        H,
        '    float right = aligned_bounds.right() - extension_corner_radius;\n'
        '    const int bottom = top + tab_height;\n',
        '    float right = aligned_bounds.right() - extension_corner_radius;\n'
        '    float bottom = std::floor(top + tab_height);  // Bluelium\n',
    ),
    (
        G,
        'constexpr int kEmptyChipSize = 20;\n',
        'constexpr int kEmptyChipSize = 22;  // Bluelium : 30 − 2 × 4\n',
    ),
    (
        G,
        '  return gfx::Point(TabStyle::Get()->GetTabOverlap() + 2, total_space / 2);\n',
        '  // Bluelium : même centre que les onglets peints (4 px au-dessus).\n'
        '  return gfx::Point(TabStyle::Get()->GetTabOverlap() + 2,\n'
        '                    total_space / 2 + 1);\n',
    ),
    (
        G,
        '             ? gfx::Insets::VH(kHeaderChipVerticalInset, kCornerRadius)\n',
        '             ? gfx::Insets::VH(kHeaderChipVerticalInset, 9)  // Bluelium\n',
    ),
    (
        G,
        'constexpr int kHeaderChipVerticalInset = 2;\n',
        'constexpr int kHeaderChipVerticalInset = 1;  // Bluelium : 20 + 2 × 1\n',
    ),
    (
        T + 'tab_group_header.cc',
        '  title_->SetLineHeight(20);\n',
        '  title_->SetLineHeight(20);\n'
        '  // Bluelium : nom du groupe en 12, demi-gras.\n'
        '  title_->SetFontList(title_->font_list().Derive(\n'
        '      12 - title_->font_list().GetFontSize(), gfx::Font::NORMAL,\n'
        '      gfx::Font::Weight::SEMIBOLD));\n',
    ),
    # L’onglet peint commence 4 px plus à gauche dans un groupe.
    (
        H,
        '    split_insets = gfx::Insets::TLBR(0, 2, 0, 2);\n'
        '  }\n',
        '    split_insets = gfx::Insets::TLBR(0, 2, 0, 2);\n'
        '  } else if (delegate_->GetGroup().has_value() &&\n'
        '             !delegate_->IsInFocusedGroup()) {\n'
        '    split_insets = gfx::Insets::TLBR(0, -4, 0, 0);  // Bluelium\n'
        '  }\n',
    ),
    # --- Groupe : la pastille, à la place du trait ----------------------------
    (
        U,
        '  SkPath path = style_->GetUnderlinePath(GetLocalBounds());\n'
        '  cc::PaintFlags flags;\n'
        '  flags.setAntiAlias(true);\n'
        '  flags.setColor(tab_group_views_->GetGroupColor());\n'
        '  flags.setStyle(cc::PaintFlags::kFill_Style);\n'
        '  canvas->DrawPath(path, flags);\n',
        '  // Bluelium : pastille teintée à 16 %, sous le nom et les onglets.\n'
        '  cc::PaintFlags flags;\n'
        '  flags.setAntiAlias(true);\n'
        '  flags.setColor(SkColorSetA(tab_group_views_->GetGroupColor(), 0x29));\n'
        '  flags.setStyle(cc::PaintFlags::kFill_Style);\n'
        '  canvas->DrawRoundRect(gfx::RectF(GetLocalBounds()), 10.0f, flags);\n',
    ),
    (
        U,
        '  const int left_offset = 8;\n'
        '  const int right_offset = left_offset - 3;\n'
        '  if (header) {\n'
        '    return gfx::Insets::TLBR(0, TabGroupUnderline::GetStrokeInset() + left_offset,\n'
        '                             0, TabGroupUnderline::GetStrokeInset() + right_offset);\n'
        '  }\n',
        '  // Bluelium : 4 px avant le nom du groupe.\n'
        '  if (header) {\n'
        '    return gfx::Insets::TLBR(\n'
        '        0, TabGroupStyle::GetTitleChipOffset(std::nullopt).x() - 4, 0, 0);\n'
        '  }\n',
    ),
    (
        U,
        '  // Inactive tabs are inset like group headers.\n'
        '  const int left_inset = TabGroupUnderline::GetStrokeInset() + left_offset;\n'
        '  const int right_inset = TabGroupUnderline::GetStrokeInset() + right_offset;\n'
        '\n'
        '  return gfx::Insets::TLBR(0, left_inset, 0, right_inset);\n',
        '  // Bluelium : 4 px après l’onglet peint (HorizontalTabStyleViews::GetPath).\n'
        '  return gfx::Insets::TLBR(0, 0, 0, 1);\n',
    ),
    (
        U,
        '  int y = group_bounds.bottom() -\n'
        '          GetLayoutConstant(LayoutConstant::kTabstripToolbarOverlap);\n'
        '\n'
        '  return gfx::Rect(group_bounds.x(), y - kStrokeThickness, group_bounds.width(),\n'
        '                   kStrokeThickness);\n',
        '  // Bluelium : mêmes 30 px que les onglets hors groupe, 5 px au-dessus.\n'
        '  return gfx::Rect(group_bounds.x(), group_bounds.y() + 5,\n'
        '                   group_bounds.width(), 30);\n',
    ),
    (
        T + 'z_orderable_tab_container_element.cc',
        '  if (header || underline) {\n',
        '  // Bluelium : la pastille du groupe reste sous les onglets.\n'
        '  if (header) {\n',
    ),
    (
        H,
        '#include "chrome/browser/ui/views/tabs/tab_strip.h"\n',
        '#include "chrome/browser/ui/views/tabs/tab.h"  // Bluelium\n'
        '#include "chrome/browser/ui/views/tabs/tab_strip.h"\n',
    ),
    # --- Veille : contour seul ------------------------------------------------
    (
        H,
        '  PaintBackgroundStroke(canvas, group_color.value_or(tab_stroke_color));\n',
        '  // Bluelium : onglet en veille, un contour seul.\n'
        '  const Tab* const bluelium_tab =\n'
        '      views::AsViewClass<Tab>(delegate_->GetView());\n'
        '  if (bluelium_tab && bluelium_tab->IsDiscarded() &&\n'
        '      GetSelectionState() == TabStyle::TabSelectionState::kInactive) {\n'
        '    gfx::ScopedCanvas scoped_canvas(canvas);\n'
        '    const float image_scale = canvas->image_scale();\n'
        '    const SkPath path = GetPath(TabStyle::PathType::kHighlight, image_scale,\n'
        '                                {.should_paint_extension = false});\n'
        '    canvas->UndoDeviceScaleFactor();\n'
        '    // Moitié intérieure d’un trait double : le contour reste dans l’onglet.\n'
        '    canvas->ClipPath(path, true);\n'
        '    cc::PaintFlags flags;\n'
        '    flags.setAntiAlias(true);\n'
        '    flags.setStyle(cc::PaintFlags::kStroke_Style);\n'
        '    flags.setStrokeWidth(2 * image_scale);\n'
        '    flags.setColor(\n'
        '        widget->GetColorProvider()->GetColor(kColorTabDividerFrameActive));\n'
        '    canvas->DrawPath(path, flags);\n'
        '  }\n'
        '\n'
        '  PaintBackgroundStroke(canvas, group_color.value_or(tab_stroke_color));\n',
    ),
    # --- Veille : lune --------------------------------------------------------
    (
        V + 'BUILD.gn',
        '    "astrophotography_mode.icon",\n',
        '    "astrophotography_mode.icon",\n'
        '    "bluelium_veille.icon",\n',
    ),
    (
        I,
        '#include "chrome/browser/browser_process.h"\n',
        '#include "chrome/app/vector_icons/vector_icons.h"\n'
        '#include "chrome/browser/browser_process.h"\n',
    ),
    (
        I,
        '#include "ui/gfx/paint_throbber.h"\n',
        '#include "ui/gfx/geometry/skia_conversions.h"\n'
        '#include "ui/gfx/paint_vector_icon.h"\n',
    ),
    (
        I,
        '  const double discard_fraction = tab_discard_animation_.GetCurrentValue();\n',
        '  const double discard_fraction = tab_discard_animation_.GetCurrentValue();\n'
        '  // Bluelium : une lune prend la place de l’icône du site.\n'
        '  if (discard_fraction > 0.0) {\n'
        '    const gfx::ImageSkia moon = gfx::CreateVectorIcon(\n'
        '        kBlueliumVeilleIcon, bounds.width(),\n'
        '        GetColorProvider()->GetColor(kColorTabForegroundInactiveFrameActive));\n'
        '    cc::PaintFlags moon_flags;\n'
        '    moon_flags.setAlphaf(static_cast<float>(0.7 * discard_fraction));\n'
        '    canvas->DrawImageInt(moon, bounds.x(), bounds.y(), moon_flags);\n'
        '  }\n',
    ),
    (
        I,
        'constexpr float kDiscardedFaviconOpacity = 0.5f;\n',
        'constexpr float kDiscardedFaviconOpacity = 0.0f;  // Bluelium : lune\n',
    ),
    # --- Chargement -----------------------------------------------------------
    (
        I,
        '    // Never paint the favicon during the waiting animation.\n'
        '    if (network_state_ == tabs::TabNetworkState::kWaiting) {\n'
        '      return;\n'
        '    }\n'
        '    // Don\'t paint the default favicon while we\'re still loading.\n'
        '    if (!GetNonDefaultFavicon()) {\n'
        '      return;\n'
        '    }\n',
        '    // Bluelium : l’anneau remplace l’icône jusqu’à l’arrivée de la page.\n'
        '    return;\n',
    ),
    (
        I,
        '  gfx::PaintThrobberSpinningWithSweepEasedIn(\n'
        '      canvas, bounds, spinning_color,\n'
        '      current_time - loading_animation_start_time_,\n'
        '      kLoadingAnimationStrokeWidthDp);\n',
        '  // Bluelium : anneau de 12, un quart à l’accent, un tour en 900 ms.\n'
        '  gfx::RectF ring(bounds);\n'
        '  ring.Inset((bounds.width() - 12) / 2.0f + kLoadingAnimationStrokeWidthDp / 2.0f);\n'
        '  cc::PaintFlags flags;\n'
        '  flags.setAntiAlias(true);\n'
        '  flags.setStyle(cc::PaintFlags::kStroke_Style);\n'
        '  flags.setStrokeWidth(kLoadingAnimationStrokeWidthDp);\n'
        '  flags.setColor(GetColorProvider()->GetColor(kColorTabDividerFrameActive));\n'
        '  canvas->DrawCircle(ring.CenterPoint(), ring.width() / 2.0f, flags);\n'
        '  constexpr base::TimeDelta kTurn = base::Milliseconds(900);\n'
        '  const base::TimeDelta elapsed =\n'
        '      (current_time - loading_animation_start_time_) % kTurn;\n'
        '  flags.setColor(spinning_color);\n'
        '  flags.setStrokeCap(cc::PaintFlags::kRound_Cap);\n'
        '  canvas->sk_canvas()->drawArc(\n'
        '      gfx::RectFToSkRect(ring),\n'
        '      static_cast<float>(360.0 * (elapsed / kTurn)) - 135.0f, 90.0f,\n'
        '      flags);\n',
    ),
]
