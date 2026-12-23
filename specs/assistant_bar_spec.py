"""Bluelium : le choix de l'IA se fait dans la barre d'outils (planche 2).

- Panneau fermé : le bouton IA (30) porte le logo du dernier assistant.
- Panneau ouvert : il se déplie en une pastille de 120 × 30 avec les quatre
  logos ; une pastille d'accent marque l'assistant ouvert et glisse vers celui
  qu'on choisit. Un clic sur l'assistant ouvert ferme le panneau. Flèches
  gauche et droite au clavier.
- Même chose quand le panneau est celui de l'extension Claude ou ChatGPT.
- Plus de sous-menu au survol, ni d'en-tête : la page ou l'extension prend
  tout le panneau.

La largeur suit l'animation du conteneur (AnimatingLayoutManager) : le dessin
se règle sur la largeur du moment, il n'y a pas de second minuteur.

Après assistant_picker_spec.py. Le code du sous-menu reste en place, sans
appel : à retirer quand la refonte passera dans main.
"""

SP = 'chrome/browser/ui/views/side_panel/'
CC = SP + 'glyphe_assistant.cc'
H = SP + 'glyphe_assistant.h'
CO = SP + 'side_panel_coordinator.cc'
BTN = 'chrome/browser/ui/views/toolbar/pinned_action_toolbar_button'

NEW_FILES = {}

EDITS = [
    # --- API ----------------------------------------------------------------
    (
        H,
        '#include "ui/base/models/image_model.h"\n',
        '#include "chrome/browser/ui/side_panel/side_panel_entry_key.h"\n'
        '#include "ui/base/models/image_model.h"\n',
    ),
    (
        H,
        'void CloseAssistantPicker();\n',
        'void CloseAssistantPicker();\n'
        '\n'
        '// Bluelium : nom affiché de l’assistant `index`.\n'
        'const char16_t* AssistantName(int index);\n'
        '\n'
        '// Bluelium : déplie le bouton IA si le panneau `key` est celui d’un\n'
        '// assistant (onglet IA ou extension officielle), le replie sinon.\n'
        '// `key` nul : panneau fermé.\n'
        'void SyncAssistantButton(BrowserWindowInterface* browser,\n'
        '                         const SidePanelEntryKey* key);\n',
    ),
    (
        CC,
        '#include "ui/views/view_class_properties.h"\n',
        '#include "ui/views/view_class_properties.h"\n'
        '// Bluelium : choix de l’IA dans la barre.\n'
        '#include "chrome/browser/ui/views/frame/toolbar_button_provider.h"\n'
        '#include "chrome/browser/ui/views/toolbar/pinned_toolbar_actions_container.h"\n',
    ),
    (
        CC,
        'void CloseAssistantPicker() {\n'
        '  ResetPicker();\n'
        '}\n',
        'void CloseAssistantPicker() {\n'
        '  ResetPicker();\n'
        '}\n'
        '\n'
        'const char16_t* AssistantName(int index) {\n'
        '  return GetInfo(ClampIndex(index)).name;\n'
        '}\n'
        '\n'
        'void SyncAssistantButton(BrowserWindowInterface* browser,\n'
        '                         const SidePanelEntryKey* key) {\n'
        '  auto* provider = ToolbarButtonProvider::From(browser);\n'
        '  auto* actions = provider ? provider->GetPinnedToolbarActions() : nullptr;\n'
        '  if (!actions) {\n'
        '    return;\n'
        '  }\n'
        '  bool showing = key && key->id() == SidePanelEntryId::kGlypheAssistant;\n'
        '  if (key && key->id() == SidePanelEntryId::kExtension) {\n'
        '    for (int i = 0; i < kAssistantCount; ++i) {\n'
        '      const char* extension_id = ExtensionIdFor(i);\n'
        '      if (!extension_id || key->extension_id() != extension_id) {\n'
        '        continue;\n'
        '      }\n'
        '      showing = true;\n'
        '      // Panneau ouvert depuis l’icône de l’extension : suivre le choix.\n'
        '      if (CurrentAssistant(browser->GetProfile()) != i) {\n'
        '        browser->GetProfile()->GetPrefs()->SetInteger(\n'
        '            prefs::kGlypheAssistantCurrent, i);\n'
        '        UpdateToolbarAction(browser, i);\n'
        '      }\n'
        '    }\n'
        '  }\n'
        '  actions->UpdateActionState(kActionSidePanelShowGlypheAssistant, showing);\n'
        '}\n',
    ),
    (
        CC,
        '  if (side_panel->IsSidePanelEntryShowing(key) &&\n'
        '      CurrentAssistant(profile) == target) {\n',
        '  // Bluelium : le panneau de l’extension compte aussi comme ouvert.\n'
        '  const char* extension_id = ExtensionIdFor(target);\n'
        '  if (CurrentAssistant(profile) == target &&\n'
        '      (side_panel->IsSidePanelEntryShowing(key) ||\n'
        '       (extension_id &&\n'
        '        side_panel->IsSidePanelEntryShowing(SidePanelEntryKey(\n'
        '            SidePanelEntryId::kExtension, extension_id))))) {\n',
    ),
    # --- Panneau sans en-tête -----------------------------------------------
    (
        CC,
        '    header->SetPreferredSize(gfx::Size(440, 48));\n',
        '    header->SetPreferredSize(gfx::Size(440, 48));\n'
        '    // Bluelium : le choix et la fermeture sont dans la barre d’outils.\n'
        '    header->SetVisible(false);\n',
    ),
    (
        CC,
        '    separator_->SetPreferredSize(gfx::Size(440, 1));\n',
        '    separator_->SetPreferredSize(gfx::Size(440, 1));\n'
        '    separator_->SetVisible(false);  // Bluelium : plus d’en-tête\n',
    ),
    # --- Panneaux montrés et fermés -----------------------------------------
    (
        CO,
        '#include "chrome/browser/ui/views/side_panel/side_panel_coordinator.h"\n',
        '#include "chrome/browser/ui/views/side_panel/side_panel_coordinator.h"\n'
        '#include "chrome/browser/ui/views/side_panel/glyphe_assistant.h"\n',
    ),
    (
        CO,
        '          side_panel_toolbar_pinning_controller_->ShouldShowActiveInToolbar(\n'
        '              entry));\n'
        '      entry->OnEntryHideCancelled();\n',
        '          side_panel_toolbar_pinning_controller_->ShouldShowActiveInToolbar(\n'
        '              entry));\n'
        '      const SidePanelEntryKey shown_key = entry->key();  // Bluelium\n'
        '      glyphe::SyncAssistantButton(&*browser_, &shown_key);\n'
        '      entry->OnEntryHideCancelled();\n',
    ),
    (
        CO,
        '    side_panel_toolbar_pinning_controller_->UpdateActiveState(\n'
        '        current_key()->key, false);\n',
        '    side_panel_toolbar_pinning_controller_->UpdateActiveState(\n'
        '        current_key()->key, false);\n'
        '    glyphe::SyncAssistantButton(&*browser_, nullptr);  // Bluelium\n',
    ),
    (
        CO,
        '      side_panel_toolbar_pinning_controller_->UpdateActiveState(\n'
        '          previous_entry->key(), false);\n'
        '    }\n',
        '      side_panel_toolbar_pinning_controller_->UpdateActiveState(\n'
        '          previous_entry->key(), false);\n'
        '    }\n'
        '    const SidePanelEntryKey shown_key = entry->key();  // Bluelium\n'
        '    glyphe::SyncAssistantButton(&*browser_, &shown_key);\n',
    ),
    # --- Bouton : déclarations ----------------------------------------------
    (
        BTN + '.h',
        '#include "ui/views/controls/button/button.h"\n',
        '#include <array>\n'
        '\n'
        '#include "ui/gfx/animation/slide_animation.h"\n'
        '#include "ui/gfx/image/image_skia.h"\n'
        '#include "ui/views/controls/button/button.h"\n',
    ),
    (
        BTN + '.h',
        '  void OnMouseExited(const ui::MouseEvent& event) override;\n',
        '  void OnMouseExited(const ui::MouseEvent& event) override;\n'
        '  // Bluelium : choix de l’IA dans la barre.\n'
        '  void OnMouseMoved(const ui::MouseEvent& event) override;\n'
        '  void AnimationProgressed(const gfx::Animation* animation) override;\n'
        '  std::u16string GetRenderedTooltipText(const gfx::Point& p) const override;\n',
    ),
    (
        BTN + '.h',
        ' private:\n'
        '  void OnAnchorCountChanged(size_t anchor_count);\n',
        ' private:\n'
        '  // Bluelium : part dépliée du bouton IA, de 0 (30 px) à 1 (120 px).\n'
        '  float AssistantOpenFraction() const;\n'
        '  // Place de la pastille d’accent, en nombre de logos.\n'
        '  float AssistantPosition() const;\n'
        '  // Assistant sous `x`, ou -1 si le bouton n’est pas déplié.\n'
        '  int AssistantAt(int x) const;\n'
        '  void PaintAssistantBar(gfx::Canvas* canvas);\n'
        '\n'
        '  std::array<gfx::ImageSkia, 4> assistant_logos_;\n'
        '  gfx::ImageSkia assistant_active_logo_;\n'
        '  SkColor assistant_accent_ = SK_ColorTRANSPARENT;\n'
        '  SkColor assistant_hover_ = SK_ColorTRANSPARENT;\n'
        '  int assistant_current_ = -1;\n'
        '  int assistant_hovered_ = -1;\n'
        '  int assistant_pressed_ = -1;\n'
        '  float assistant_from_ = 0.0f;\n'
        '  gfx::SlideAnimation assistant_pick_{this};\n'
        '\n'
        '  void OnAnchorCountChanged(size_t anchor_count);\n',
    ),
    # --- Bouton : taille ----------------------------------------------------
    (
        BTN + '.cc',
        '#include "ui/actions/action_id.h"\n',
        '#include "skia/ext/image_operations.h"\n'
        '#include "ui/actions/action_id.h"\n',
    ),
    (
        BTN + '.cc',
        '#include "ui/color/bluelium_dark_outline.h"\n',
        '#include "ui/color/bluelium_dark_outline.h"\n'
        '#include <utility>\n'
        '#include "ui/events/keycodes/keyboard_codes.h"\n'
        '#include "ui/gfx/animation/bluelium_motion.h"\n'
        '#include "ui/gfx/scoped_canvas.h"\n',
    ),
    (
        BTN + '.cc',
        '  const gfx::Size preferred_size =\n'
        '      ToolbarButton::CalculatePreferredSize(available_size);\n',
        '  // Bluelium : le bouton IA se déplie quand son panneau est ouvert.\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    return gfx::Size(IsActive() ? toolbar_button_size.width() +\n'
        '                                      3 * kAssistantCell\n'
        '                                : toolbar_button_size.width(),\n'
        '                     toolbar_button_size.height());\n'
        '  }\n'
        '  const gfx::Size preferred_size =\n'
        '      ToolbarButton::CalculatePreferredSize(available_size);\n',
    ),
    (
        BTN + '.cc',
        'constexpr int kStatusIndicatorSpacing = 1;\n',
        'constexpr int kStatusIndicatorSpacing = 1;\n'
        '// Bluelium : place d’un logo dans le bouton IA déplié.\n'
        'constexpr int kAssistantCell = 30;\n',
    ),
    (
        BTN + '.cc',
        '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kTrue);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    UpdateColorsAndInsets();\n',
        '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kTrue);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    PreferredSizeChanged();  // Bluelium\n'
        '    UpdateColorsAndInsets();\n',
    ),
    (
        BTN + '.cc',
        '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kFalse);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    UpdateColorsAndInsets();\n',
        '  GetViewAccessibility().SetCheckedState(ax::mojom::CheckedState::kFalse);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    assistant_hovered_ = -1;\n'
        '    PreferredSizeChanged();  // Bluelium\n'
        '    UpdateColorsAndInsets();\n',
    ),
    # --- Bouton : souris et clavier -----------------------------------------
    (
        BTN + '.cc',
        '  ToolbarButton::OnMouseEntered(event);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    glyphe::OnAssistantButtonHover(browser_, this, /*entered=*/true);\n'
        '  }\n'
        '}\n',
        '  ToolbarButton::OnMouseEntered(event);\n'
        '}\n'
        '\n'
        'void PinnedActionToolbarButton::OnMouseMoved(const ui::MouseEvent& event) {\n'
        '  ToolbarButton::OnMouseMoved(event);\n'
        '  const int hovered = AssistantAt(event.x());\n'
        '  if (hovered != assistant_hovered_) {\n'
        '    assistant_hovered_ = hovered;\n'
        '    SchedulePaint();\n'
        '  }\n'
        '}\n'
        '\n'
        'std::u16string PinnedActionToolbarButton::GetRenderedTooltipText(\n'
        '    const gfx::Point& p) const {\n'
        '  const int index = AssistantAt(p.x());\n'
        '  return index >= 0 ? std::u16string(glyphe::AssistantName(index))\n'
        '                    : ToolbarButton::GetRenderedTooltipText(p);\n'
        '}\n',
    ),
    (
        BTN + '.cc',
        '  ToolbarButton::OnMouseExited(event);\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    glyphe::OnAssistantButtonHover(browser_, this, /*entered=*/false);\n'
        '  }\n',
        '  ToolbarButton::OnMouseExited(event);\n'
        '  if (assistant_hovered_ != -1) {  // Bluelium\n'
        '    assistant_hovered_ = -1;\n'
        '    SchedulePaint();\n'
        '  }\n',
    ),
    (
        BTN + '.cc',
        '  skip_execution_ = is_action_showing_bubble_;\n',
        '  skip_execution_ = is_action_showing_bubble_;\n'
        '  assistant_pressed_ = AssistantAt(event.x());  // Bluelium\n',
    ),
    (
        BTN + '.cc',
        'void PinnedActionToolbarButton::OnMouseReleased(const ui::MouseEvent& event) {\n',
        'void PinnedActionToolbarButton::OnMouseReleased(const ui::MouseEvent& event) {\n'
        '  // Bluelium : clic sur un autre assistant de la pastille.\n'
        '  const int pressed = std::exchange(assistant_pressed_, -1);\n'
        '  if (pressed >= 0 && pressed != assistant_current_ &&\n'
        '      event.IsOnlyLeftMouseButton()) {\n'
        '    const bool picked =\n'
        '        HitTestPoint(event.location()) && AssistantAt(event.x()) == pressed;\n'
        '    skip_execution_ = false;\n'
        '    OnClickCanceled(event);\n'
        '    if (picked) {\n'
        '      glyphe::OpenAssistant(browser_, pressed);\n'
        '    }\n'
        '    return;\n'
        '  }\n',
    ),
    (
        BTN + '.cc',
        '  return ToolbarButton::OnKeyPressed(event);\n',
        '  // Bluelium : flèches pour changer d’assistant, panneau ouvert.\n'
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant && IsActive() &&\n'
        '      event.flags() == ui::EF_NONE &&\n'
        '      (event.key_code() == ui::VKEY_LEFT ||\n'
        '       event.key_code() == ui::VKEY_RIGHT)) {\n'
        '    const int step = event.key_code() == ui::VKEY_RIGHT ? 1 : -1;\n'
        '    glyphe::OpenAssistant(browser_,\n'
        '                          (assistant_current_ + step +\n'
        '                           glyphe::kAssistantCount) %\n'
        '                              glyphe::kAssistantCount);\n'
        '    return true;\n'
        '  }\n'
        '\n'
        '  return ToolbarButton::OnKeyPressed(event);\n',
    ),
    # --- Bouton : couleurs et dessin ----------------------------------------
    (
        BTN + '.cc',
        '  if (glyphe_active && !ui::BlueliumDarkOutline()) {\n'
        '    SetBackground(views::CreateRoundedRectBackground(seed, 15));\n'
        '  } else if (!glyphe_active && has_page_background) {\n',
        '  // La pastille d’accent est dessinée par PaintAssistantBar.\n'
        '  if (glyphe_active) {\n'
        '    SetBackground(views::CreateRoundedRectBackground(\n'
        '        has_page_background\n'
        '            ? page_background\n'
        '            : colors->GetColor(kColorLocationBarBackground),\n'
        '        15));\n'
        '  } else if (has_page_background) {\n',
    ),
    (
        BTN + '.cc',
        '  views::InstallCircleHighlightPathGenerator(this);\n',
        '  views::InstallPillHighlightPathGenerator(this);  // Bluelium\n',
    ),
    (
        BTN + '.cc',
        '  if (status_indicator_) {\n'
        '    status_indicator_->Hide();\n'
        '  }\n'
        '}\n',
        '  if (status_indicator_) {\n'
        '    status_indicator_->Hide();\n'
        '  }\n'
        '\n'
        '  // Bluelium : les logos sont dessinés par PaintAssistantBar.\n'
        '  image_container_view()->SetVisible(false);\n'
        '  assistant_accent_ = ui::BlueliumDarkOutline()\n'
        '                          ? ui::BlueliumDarkOutlineAccent()\n'
        '                          : seed;\n'
        '  assistant_hover_ =\n'
        '      SkColorSetA(colors->GetColor(kColorToolbarButtonIcon), 0x14);\n'
        '  // Bluelium : logos de 18 dans la barre.\n'
        '  assistant_active_logo_ = gfx::ImageSkiaOperations::CreateResizedImage(\n'
        '      logo, skia::ImageOperations::RESIZE_BEST, gfx::Size(18, 18));\n'
        '  for (int i = 0; i < glyphe::kAssistantCount; ++i) {\n'
        '    assistant_logos_[i] = gfx::ImageSkiaOperations::CreateColorMask(\n'
        '        gfx::ImageSkiaOperations::CreateResizedImage(\n'
        '            glyphe::AssistantIcon(i).Rasterize(colors),\n'
        '            skia::ImageOperations::RESIZE_BEST, gfx::Size(18, 18)),\n'
        '        colors->GetColor(\n'
        '            i == glyphe::CurrentAssistant(browser_->GetProfile())\n'
        '                ? kColorToolbarButtonIcon\n'
        '                : kColorTabForegroundInactiveFrameActive));\n'
        '  }\n'
        '  const int current = glyphe::CurrentAssistant(browser_->GetProfile());\n'
        '  if (current != assistant_current_) {\n'
        '    const float from = AssistantPosition();\n'
        '    const bool animate = assistant_current_ >= 0 && glyphe_active &&\n'
        '                         gfx::BlueliumMotionEnabled();\n'
        '    assistant_current_ = current;\n'
        '    assistant_pick_.Reset(animate ? 0.0 : 1.0);\n'
        '    if (animate) {\n'
        '      assistant_from_ = from;\n'
        '      assistant_pick_.SetTweenType(gfx::Tween::LINEAR);\n'
        '      assistant_pick_.SetSlideDuration(base::Milliseconds(320));\n'
        '      assistant_pick_.Show();\n'
        '    }\n'
        '  }\n'
        '  SchedulePaint();\n'
        '}\n'
        '\n'
        'float PinnedActionToolbarButton::AssistantOpenFraction() const {\n'
        '  return std::clamp((width() - kAssistantCell) / (3.0f * kAssistantCell), 0.0f,\n'
        '                    1.0f);\n'
        '}\n'
        '\n'
        'float PinnedActionToolbarButton::AssistantPosition() const {\n'
        '  if (!assistant_pick_.is_animating()) {\n'
        '    return std::max(assistant_current_, 0);\n'
        '  }\n'
        '  const float progress = static_cast<float>(\n'
        '      gfx::BlueliumMotionEase(assistant_pick_.GetCurrentValue()));\n'
        '  return assistant_from_ +\n'
        '         (assistant_current_ - assistant_from_) * progress;\n'
        '}\n'
        '\n'
        'int PinnedActionToolbarButton::AssistantAt(int x) const {\n'
        '  if (action_id_ != kActionSidePanelShowGlypheAssistant || !IsActive() ||\n'
        '      AssistantOpenFraction() < 1.0f || x < 0 || x >= width()) {\n'
        '    return -1;\n'
        '  }\n'
        '  return std::min(x / kAssistantCell, glyphe::kAssistantCount - 1);\n'
        '}\n'
        '\n'
        'void PinnedActionToolbarButton::AnimationProgressed(\n'
        '    const gfx::Animation* animation) {\n'
        '  if (animation == &assistant_pick_) {\n'
        '    SchedulePaint();\n'
        '    return;\n'
        '  }\n'
        '  ToolbarButton::AnimationProgressed(animation);\n'
        '}\n'
        '\n'
        'void PinnedActionToolbarButton::PaintAssistantBar(gfx::Canvas* canvas) {\n'
        '  if (assistant_current_ < 0) {\n'
        '    return;\n'
        '  }\n'
        '  const float open = AssistantOpenFraction();\n'
        '  const float cell = kAssistantCell * open;\n'
        '  const float half = kAssistantCell / 2.0f;\n'
        '  const float center_y = height() / 2.0f;\n'
        '  const float radius = std::min(half, center_y);\n'
        '  // Fenêtre inactive : tout s’atténue ensemble.\n'
        '  const float dim = GetVisualState() == STATE_DISABLED ? 0.45f : 1.0f;\n'
        '  gfx::ScopedCanvas scoped_canvas(canvas);\n'
        '  canvas->ClipRect(GetLocalBounds());\n'
        '\n'
        '  cc::PaintFlags flags;\n'
        '  flags.setAntiAlias(true);\n'
        '  if (assistant_hovered_ >= 0 && assistant_hovered_ != assistant_current_) {\n'
        '    flags.setColor(assistant_hover_);\n'
        '    canvas->DrawCircle(\n'
        '        gfx::PointF(assistant_hovered_ * cell + half, center_y), radius, flags);\n'
        '  }\n'
        '  // Pastille d’accent, ou anneau en OLED et Nuit.\n'
        '  const float accent_alpha = IsActive() ? 1.0f : open;\n'
        '  flags.setColor(assistant_accent_);\n'
        '  flags.setAlphaf(accent_alpha * dim);\n'
        '  const bool outline = ui::BlueliumDarkOutline();\n'
        '  if (outline) {\n'
        '    flags.setStyle(cc::PaintFlags::kStroke_Style);\n'
        '    flags.setStrokeWidth(1.0f);\n'
        '  }\n'
        '  canvas->DrawCircle(gfx::PointF(AssistantPosition() * cell + half, center_y),\n'
        '                     outline ? radius - 0.5f : radius, flags);\n'
        '\n'
        '  for (int i = 0; i < glyphe::kAssistantCount; ++i) {\n'
        '    const bool current = i == assistant_current_;\n'
        '    if (!current && open == 0.0f) {\n'
        '      continue;\n'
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
        '  }\n'
        '}\n',
    ),
    (
        BTN + '.cc',
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant && IsActive() &&\n'
        '      ui::BlueliumDarkOutline()) {\n'
        '    cc::PaintFlags flags;\n'
        '    flags.setAntiAlias(true);\n'
        '    flags.setStyle(cc::PaintFlags::kStroke_Style);\n'
        '    flags.setStrokeWidth(1.f);\n'
        '    flags.setColor(ui::BlueliumDarkOutlineAccent());\n'
        '    canvas->DrawCircle(gfx::PointF(width() / 2.f, height() / 2.f),\n'
        '                       (std::min(width(), height()) - 1) / 2.f, flags);\n'
        '  }\n',
        '  if (action_id_ == kActionSidePanelShowGlypheAssistant) {\n'
        '    PaintAssistantBar(canvas);  // Bluelium\n'
        '  }\n',
    ),
]
