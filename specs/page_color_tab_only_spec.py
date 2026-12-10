"""Bluelium : « Couleur de la page » sur l'onglet actif seulement.

Choisi par Matthieu le 9 déc. (variante « onglet rempli ») : un second mode de
« Couleur de la page dans la barre ». La barre garde les couleurs du thème ;
seul l'onglet actif (et la pastille qui glisse d'un onglet à l'autre) prend la
couleur de la page, avec un titre contrasté. Au changement d'onglet, le nouvel
onglet passe en fondu (200 ms) de la couleur du thème à celle de sa page ; une
nouvelle couleur sur le même onglet se fond depuis la précédente.

Réglage : panneau Personnaliser, interrupteur « Seulement sur l'onglet actif »
sous « Couleur de la page dans la barre » (préférence
bluelium.page_color_tab_only). Après les specs page_color_* et
glass_frame_toggle_spec.py.
"""

NEW_FILES = {}

PREFS_H = 'chrome/common/pref_names.h'
PREFS_REG = 'chrome/browser/ui/prefs/prefs_tab_helper.cc'
CWV = 'chrome/browser/ui/views/frame/contents_web_view.cc'
BWH = 'chrome/browser/ui/views/frame/browser_widget.h'
BWC = 'chrome/browser/ui/views/frame/browser_widget.cc'
TAB = 'chrome/browser/ui/views/tabs/common/horizontal_tab_style_views.cc'
MOJOM = 'ui/webui/resources/cr_components/customize_color_scheme_mode/customize_color_scheme_mode.mojom'
HANDLER = 'chrome/browser/ui/webui/cr_components/customize_color_scheme_mode/customize_color_scheme_mode_handler'
WEB = 'ui/webui/resources/cr_components/customize_color_scheme_mode/customize_color_scheme_mode'

EDITS = [
    # --- Préférence ------------------------------------------------------------
    (PREFS_H,
     'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n',
     'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n'
     '// Bluelium : couleur de la page sur l\'onglet actif seulement.\n'
     'inline constexpr char kBlueliumPageColorTabOnly[] =\n'
     '    "bluelium.page_color_tab_only";\n'),
    (PREFS_REG,
     '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n',
     '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n'
     '  registry->RegisterBooleanPref(prefs::kBlueliumPageColorTabOnly, false);\n'),
    (CWV,
     '    glyphe_pref_registrar_.Add(\n'
     '        prefs::kGlypheFollowPageColor,\n'
     '        base::BindRepeating(&ContentsWebView::UpdateGlyphePageColor,\n'
     '                            base::Unretained(this)));\n',
     '    glyphe_pref_registrar_.Add(\n'
     '        prefs::kGlypheFollowPageColor,\n'
     '        base::BindRepeating(&ContentsWebView::UpdateGlyphePageColor,\n'
     '                            base::Unretained(this)));\n'
     '    glyphe_pref_registrar_.Add(\n'
     '        prefs::kBlueliumPageColorTabOnly,\n'
     '        base::BindRepeating(&ContentsWebView::UpdateGlyphePageColor,\n'
     '                            base::Unretained(this)));\n'),

    # --- BrowserWidget : couleur de l'onglet et fondu --------------------------
    (BWH,
     '  void UpdateGlyphePageColor(bool immediate);\n'
     '\n'
     ' protected:\n',
     '  void UpdateGlyphePageColor(bool immediate);\n'
     '\n'
     '  // Bluelium : mode « onglet seulement ». Couleur affichée de l\'onglet\n'
     '  // actif (en cours de fondu), ou nullopt pour celle du thème.\n'
     '  std::optional<SkColor> GlypheTabPageColor(SkColor theme_tab) const;\n'
     '  // Couleur de page visée par l\'onglet actif (titre contrasté).\n'
     '  std::optional<SkColor> GlypheTabPageTargetColor() const;\n'
     '\n'
     ' protected:\n'),
    (BWH,
     '  base::OneShotTimer glyphe_settle_timer_;\n',
     '  base::OneShotTimer glyphe_settle_timer_;\n'
     '  // Bluelium : mode « onglet seulement » et son fondu.\n'
     '  void TickGlypheTabFade();\n'
     '  bool glyphe_tab_only_ = false;\n'
     '  std::optional<SkColor> glyphe_tab_from_;\n'
     '  base::TimeTicks glyphe_tab_fade_start_;\n'
     '  base::RepeatingTimer glyphe_tab_fade_timer_;\n'
     '  uintptr_t glyphe_tab_contents_ = 0;\n'
     '  uintptr_t glyphe_tab_pending_ = 0;\n'),
    (BWC,
     '#include "ui/color/glyphe_prism.h"  // Bluelium : IsGlypheOled\n',
     '#include "ui/color/glyphe_prism.h"  // Bluelium : IsGlypheOled\n'
     '#include "chrome/browser/ui/color/chrome_color_id.h"\n'
     '#include "chrome/browser/ui/views/frame/top_container_view.h"\n'
     '#include "ui/gfx/animation/animation.h"\n'
     '#include "ui/gfx/animation/tween.h"\n'),
    (BWC,
     '  else if (glyphe_shown_page_color_ && !ui::IsGlypheRedNight() &&\n'
     '           !ui::IsGlypheOled()) {\n',
     '  else if (glyphe_shown_page_color_ && !ui::IsGlypheRedNight() &&\n'
     '           !ui::IsGlypheOled() && !glyphe_tab_only_) {\n'),
    (BWC,
     '  std::optional<SkColor> target;\n'
     '  content::WebContents* active = browser_view_->GetActiveWebContents();\n',
     '  std::optional<SkColor> target;\n'
     '  content::WebContents* active = browser_view_->GetActiveWebContents();\n'
     '  // Bluelium : mode « onglet seulement » : la barre repasse au thème.\n'
     '  const bool tab_only =\n'
     '      follow &&\n'
     '      profile->GetPrefs()->GetBoolean(prefs::kBlueliumPageColorTabOnly);\n'
     '  if (tab_only != glyphe_tab_only_) {\n'
     '    glyphe_tab_only_ = tab_only;\n'
     '    glyphe_tab_from_.reset();\n'
     '    glyphe_tab_fade_timer_.Stop();\n'
     '    glyphe_tab_contents_ = reinterpret_cast<uintptr_t>(active);\n'
     '    ThemeChanged();\n'
     '  }\n'
     '  glyphe_tab_pending_ = reinterpret_cast<uintptr_t>(active);\n'),
    (BWC,
     '  glyphe_shown_page_color_ = glyphe_target_page_color_;\n'
     '  ThemeChanged();\n'
     '}\n',
     '  if (glyphe_tab_only_) {\n'
     '    // Bluelium : autre onglet, fondu depuis le thème ; même onglet,\n'
     '    // depuis la couleur affichée.\n'
     '    const SkColor theme_tab =\n'
     '        GetColorProvider()\n'
     '            ? GetColorProvider()->GetColor(\n'
     '                  kColorTabBackgroundActiveFrameActive)\n'
     '            : SK_ColorWHITE;\n'
     '    glyphe_tab_from_ = glyphe_tab_pending_ == glyphe_tab_contents_\n'
     '                           ? GlypheTabPageColor(theme_tab)\n'
     '                           : std::nullopt;\n'
     '    glyphe_tab_contents_ = glyphe_tab_pending_;\n'
     '    glyphe_tab_fade_timer_.Stop();\n'
     '    if (gfx::Animation::ShouldRenderRichAnimation()) {\n'
     '      glyphe_tab_fade_start_ = base::TimeTicks::Now();\n'
     '      glyphe_tab_fade_timer_.Start(FROM_HERE, base::Milliseconds(16),\n'
     '                                   this,\n'
     '                                   &BrowserWidget::TickGlypheTabFade);\n'
     '    }\n'
     '  }\n'
     '  glyphe_shown_page_color_ = glyphe_target_page_color_;\n'
     '  ThemeChanged();\n'
     '}\n'
     '\n'
     'std::optional<SkColor> BrowserWidget::GlypheTabPageColor(\n'
     '    SkColor theme_tab) const {\n'
     '  if (!glyphe_tab_only_) {\n'
     '    return std::nullopt;\n'
     '  }\n'
     '  if (!glyphe_tab_fade_timer_.IsRunning()) {\n'
     '    return glyphe_shown_page_color_;\n'
     '  }\n'
     '  const double linear = std::clamp(\n'
     '      (base::TimeTicks::Now() - glyphe_tab_fade_start_) /\n'
     '          base::Milliseconds(200),\n'
     '      0.0, 1.0);\n'
     '  return gfx::Tween::ColorValueBetween(\n'
     '      gfx::Tween::CalculateValue(gfx::Tween::EASE_IN_OUT, linear),\n'
     '      glyphe_tab_from_.value_or(theme_tab),\n'
     '      glyphe_shown_page_color_.value_or(theme_tab));\n'
     '}\n'
     '\n'
     'std::optional<SkColor> BrowserWidget::GlypheTabPageTargetColor() const {\n'
     '  return glyphe_tab_only_ ? glyphe_shown_page_color_ : std::nullopt;\n'
     '}\n'
     '\n'
     'void BrowserWidget::TickGlypheTabFade() {\n'
     '  if (base::TimeTicks::Now() - glyphe_tab_fade_start_ >=\n'
     '      base::Milliseconds(200)) {\n'
     '    glyphe_tab_fade_timer_.Stop();\n'
     '  }\n'
     '  if (browser_view_ && browser_view_->top_container()) {\n'
     '    browser_view_->top_container()->SchedulePaint();\n'
     '  }\n'
     '}\n'),

    # --- Onglet actif : fond et titre ------------------------------------------
    (TAB,
     '#include "chrome/browser/ui/views/frame/browser_view.h"\n',
     '#include "chrome/browser/ui/views/frame/browser_view.h"\n'
     '#include "chrome/browser/ui/views/frame/browser_widget.h"\n'),
    (TAB,
     'TabStyle::TabColors HorizontalTabStyleViews::CalculateTargetColors() const {\n'
     '  return tab_style()->CalculateTargetColors(\n'
     '      GetSelectionState(), IsApparentlyActive(), IsHovering(),\n'
     '      delegate_->GetView()->GetWidget()\n'
     '          ? delegate_->GetView()->GetWidget()->ShouldPaintAsActive()\n'
     '          : true,\n'
     '      delegate_->GetView()->GetColorProvider());\n'
     '}\n',
     '// Bluelium : fenêtre de l\'onglet, pour le mode « onglet seulement ».\n'
     'static BrowserWidget* BlueliumTabBrowserWidget(const views::View* view) {\n'
     '  const views::Widget* widget = view->GetWidget();\n'
     '  if (!widget) {\n'
     '    return nullptr;\n'
     '  }\n'
     '  BrowserView* browser_view =\n'
     '      BrowserView::GetBrowserViewForNativeWindow(widget->GetNativeWindow());\n'
     '  return browser_view ? browser_view->browser_widget() : nullptr;\n'
     '}\n'
     '\n'
     'TabStyle::TabColors HorizontalTabStyleViews::CalculateTargetColors() const {\n'
     '  TabStyle::TabColors colors = tab_style()->CalculateTargetColors(\n'
     '      GetSelectionState(), IsApparentlyActive(), IsHovering(),\n'
     '      delegate_->GetView()->GetWidget()\n'
     '          ? delegate_->GetView()->GetWidget()->ShouldPaintAsActive()\n'
     '          : true,\n'
     '      delegate_->GetView()->GetColorProvider());\n'
     '  // Bluelium : onglet actif à la couleur de sa page, titre contrasté.\n'
     '  if (GetSelectionState() == TabStyle::TabSelectionState::kActive) {\n'
     '    if (BrowserWidget* browser_widget =\n'
     '            BlueliumTabBrowserWidget(delegate_->GetView())) {\n'
     '      if (auto page = browser_widget->GlypheTabPageColor(\n'
     '              colors.background_color)) {\n'
     '        colors.background_color = *page;\n'
     '      }\n'
     '      if (auto target = browser_widget->GlypheTabPageTargetColor()) {\n'
     '        colors.foreground_color = color_utils::AlphaBlend(\n'
     '            color_utils::GetColorWithMaxContrast(*target), *target,\n'
     '            SkAlpha{0xe6});\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '  return colors;\n'
     '}\n'),
    (TAB,
     '  const bool frame_glass = delegate_->IsGlassFrame();\n'
     '  return tab_style()->GetCurrentTabBackgroundColor(\n'
     '      selection_state, hovered, GetHoverAnimationValue(), frame_active,\n'
     '      frame_glass, delegate_->GetView()->GetColorProvider());\n',
     '  const bool frame_glass = delegate_->IsGlassFrame();\n'
     '  const SkColor themed = tab_style()->GetCurrentTabBackgroundColor(\n'
     '      selection_state, hovered, GetHoverAnimationValue(), frame_active,\n'
     '      frame_glass, delegate_->GetView()->GetColorProvider());\n'
     '  // Bluelium : mode « onglet seulement ».\n'
     '  if (selection_state == TabStyle::TabSelectionState::kActive) {\n'
     '    if (BrowserWidget* browser_widget =\n'
     '            BlueliumTabBrowserWidget(delegate_->GetView())) {\n'
     '      if (auto page = browser_widget->GlypheTabPageColor(themed)) {\n'
     '        return *page;\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '  return themed;\n'),

    # --- Panneau Personnaliser ---------------------------------------------------
    (MOJOM,
     '  SetFollowPageColor(bool enabled);\n'
     '  // Bluelium : commande atomique des horaires Nuit (minutes locales).\n',
     '  SetFollowPageColor(bool enabled);\n'
     '  // Bluelium : couleur de la page sur l\'onglet actif seulement.\n'
     '  SetPageColorTabOnly(bool enabled);\n'
     '  // Bluelium : commande atomique des horaires Nuit (minutes locales).\n'),
    (MOJOM,
     '  SetFollowPageColor(bool enabled);\n'
     '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n',
     '  SetFollowPageColor(bool enabled);\n'
     '  // Bluelium : état de « Seulement sur l\'onglet actif ».\n'
     '  SetPageColorTabOnly(bool enabled);\n'
     '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n'),
    (HANDLER + '.h',
     '  void SetFollowPageColor(bool enabled) override;\n',
     '  void SetFollowPageColor(bool enabled) override;\n'
     '  void SetPageColorTabOnly(bool enabled) override;\n'),
    (HANDLER + '.cc',
     '        prefs::kGlypheFollowPageColor,\n'
     '        prefs::kHeliumNativeFrameMaterials, prefs::kBlueliumGlassTintCustom,\n',
     '        prefs::kGlypheFollowPageColor, prefs::kBlueliumPageColorTabOnly,\n'
     '        prefs::kHeliumNativeFrameMaterials, prefs::kBlueliumGlassTintCustom,\n'),
    (HANDLER + '.cc',
     'void CustomizeColorSchemeModeHandler::SetFollowPageColor(bool enabled) {\n'
     '  glyphe_prefs_.prefs()->SetBoolean(prefs::kGlypheFollowPageColor, enabled);\n'
     '}\n',
     'void CustomizeColorSchemeModeHandler::SetFollowPageColor(bool enabled) {\n'
     '  glyphe_prefs_.prefs()->SetBoolean(prefs::kGlypheFollowPageColor, enabled);\n'
     '}\n'
     '\n'
     'void CustomizeColorSchemeModeHandler::SetPageColorTabOnly(bool enabled) {\n'
     '  glyphe_prefs_.prefs()->SetBoolean(prefs::kBlueliumPageColorTabOnly,\n'
     '                                    enabled);\n'
     '}\n'),
    (HANDLER + '.cc',
     '  remote_client_->SetFollowPageColor(\n'
     '      glyphe_prefs_.prefs()->GetBoolean(prefs::kGlypheFollowPageColor));\n',
     '  remote_client_->SetFollowPageColor(\n'
     '      glyphe_prefs_.prefs()->GetBoolean(prefs::kGlypheFollowPageColor));\n'
     '  remote_client_->SetPageColorTabOnly(\n'
     '      glyphe_prefs_.prefs()->GetBoolean(prefs::kBlueliumPageColorTabOnly));\n'),
    (WEB + '.ts',
     '      followPageColor_: {type: Boolean, state: true},\n',
     '      followPageColor_: {type: Boolean, state: true},\n'
     '      pageColorTabOnly_: {type: Boolean, state: true},\n'),
    (WEB + '.ts',
     '  protected accessor followPageColor_: boolean = false;\n',
     '  protected accessor followPageColor_: boolean = false;\n'
     '  protected accessor pageColorTabOnly_: boolean = false;\n'),
    (WEB + '.ts',
     '    this.glypheListenerIds_ = [\n',
     '    this.glypheListenerIds_ = [\n'
     '      this.browserProxy_.callbackRouter.setPageColorTabOnly.addListener(\n'
     '          (enabled: boolean) => {\n'
     '            this.pageColorTabOnly_ = enabled;\n'
     '          }),\n'),
    (WEB + '.ts',
     '  protected onFollowPageColorChange_(e: CustomEvent<boolean>) {\n'
     '    this.browserProxy_.handler.setFollowPageColor(e.detail);\n'
     '  }\n',
     '  protected onFollowPageColorChange_(e: CustomEvent<boolean>) {\n'
     '    this.browserProxy_.handler.setFollowPageColor(e.detail);\n'
     '  }\n'
     '\n'
     '  protected onPageColorTabOnlyChange_(e: CustomEvent<boolean>) {\n'
     '    this.browserProxy_.handler.setPageColorTabOnly(e.detail);\n'
     '  }\n'),
    (WEB + '.html.ts',
     '        @change="${this.onFollowPageColorChange_}"></cr-toggle>\n'
     '  </div>\n',
     '        @change="${this.onFollowPageColorChange_}"></cr-toggle>\n'
     '  </div>\n'
     '  <div id="glyphePageTabOnly" ?hidden="${!this.followPageColor_}"\n'
     '      ?locked="${this.isGlypheLocked_()}"\n'
     '      ?inert="${this.isGlypheLocked_()}">\n'
     '    <span id="glyphePageTabOnlyLabel">Seulement sur l’onglet actif</span>\n'
     '    <cr-toggle ?checked="${this.pageColorTabOnly_}"\n'
     '        ?disabled="${this.isGlypheLocked_()}"\n'
     '        aria-labelledby="glyphePageTabOnlyLabel"\n'
     '        @change="${this.onPageColorTabOnlyChange_}"></cr-toggle>\n'
     '  </div>\n'),
    (WEB + '.css',
     '#glypheFollowPage[locked],\n',
     '#glypheFollowPage[locked],\n'
     '#glyphePageTabOnly[locked],\n'),
    (WEB + '.css',
     '#glypheFollowPage {\n',
     '#glypheFollowPage,\n'
     '#glyphePageTabOnly {\n'),
    # display: flex l’emporte sur l’attribut hidden : le masquer explicitement
    # quand « Suivre la couleur de la page » est désactivé.
    (WEB + '.css',
     '#glypheFollowPage[locked],\n',
     '#glyphePageTabOnly[hidden] {\n'
     '  display: none;\n'
     '}\n'
     '\n'
     '#glypheFollowPage[locked],\n'),
]
