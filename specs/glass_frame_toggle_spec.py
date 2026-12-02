"""Bluelium : interrupteur « Cadre en verre » (macOS et KDE Wayland).

Active le drapeau Helium `kHeliumNativeFrameMaterials` (qui expose l'option
sans l'activer : la préférence `helium.browser.native_frame_materials` reste à
`false` par défaut) sur macOS et sous Linux KDE Wayland, synchronise l'état
avec le panneau Personnaliser et les Paramètres → Apparence, garde le mode Nuit
opaque et laisse le verre se teinter avec « Couleur de la page ».
"""

CSM = 'ui/webui/resources/cr_components/customize_color_scheme_mode/'
HANDLER = (
    'chrome/browser/ui/webui/cr_components/customize_color_scheme_mode/'
)

NEW_FILES = {}

EDITS = [
    # --- État partagé dans ui/color (pour les mixeurs et le cadre Linux) -----
    (
        'ui/color/glyphe_prism.h',
        'COMPONENT_EXPORT(COLOR) bool IsGlypheOled();\n',
        'COMPONENT_EXPORT(COLOR) bool IsGlypheOled();\n\n'
        '// Bluelium : cadre en verre (préférence helium.browser.native_frame_materials).\n'
        'COMPONENT_EXPORT(COLOR) void SetGlypheGlassFrame(bool enabled);\n'
        'COMPONENT_EXPORT(COLOR) bool IsGlypheGlassFrame();\n',
    ),
    (
        'ui/color/glyphe_prism.cc',
        'std::atomic<bool> g_oled{false};\n',
        'std::atomic<bool> g_oled{false};\n'
        'std::atomic<bool> g_glass_frame{false};\n',
    ),
    (
        'ui/color/glyphe_prism.cc',
        'bool IsGlypheOled() {\n  return g_oled.load();\n}\n',
        'bool IsGlypheOled() {\n  return g_oled.load();\n}\n\n'
        'void SetGlypheGlassFrame(bool enabled) {\n'
        '  g_glass_frame.store(enabled);\n'
        '}\n\n'
        'bool IsGlypheGlassFrame() {\n'
        '  return g_glass_frame.load();\n'
        '}\n',
    ),
    # --- Disponibilité du réglage (macOS + Linux KDE Wayland) ----------------
    (
        'chrome/browser/ui/ui_features.cc',
        '#include "chrome/browser/ui/ui_features.h"\n',
        '#include "chrome/browser/ui/ui_features.h"\n\n'
        '#include <cstdlib>\n'
        '#include <string_view>\n',
    ),
    (
        'chrome/browser/ui/ui_features.cc',
        'BASE_FEATURE(kHeliumNativeFrameMaterials, base::FEATURE_DISABLED_BY_DEFAULT);\n',
        'BASE_FEATURE(kHeliumNativeFrameMaterials, base::FEATURE_ENABLED_BY_DEFAULT);\n',
    ),
    (
        'chrome/browser/ui/ui_features.cc',
        'bool HeliumNativeFrameAvailable() {\n'
        '#if BUILDFLAG(IS_MAC)\n'
        '  return base::FeatureList::IsEnabled(kHeliumNativeFrameMaterials);\n'
        '#else\n'
        '  return false;\n'
        '#endif\n'
        '}\n',
        'bool HeliumNativeFrameAvailable() {\n'
        '#if BUILDFLAG(IS_MAC)\n'
        '  return base::FeatureList::IsEnabled(kHeliumNativeFrameMaterials);\n'
        '#elif BUILDFLAG(IS_LINUX)\n'
        '  if (!base::FeatureList::IsEnabled(kHeliumNativeFrameMaterials)) {\n'
        '    return false;\n'
        '  }\n'
        '  const char* wayland_display = std::getenv("WAYLAND_DISPLAY");\n'
        '  if (!wayland_display || !wayland_display[0]) {\n'
        '    return false;\n'
        '  }\n'
        '  const char* desktop = std::getenv("XDG_CURRENT_DESKTOP");\n'
        '  return desktop &&\n'
        '         std::string_view(desktop).find("KDE") != std::string_view::npos;\n'
        '#else\n'
        '  return false;\n'
        '#endif\n'
        '}\n',
    ),
    # --- Matériaux de cadre : Nuit opaque, verre teinté avec Couleur de page -
    (
        'chrome/browser/ui/views/helium/BUILD.gn',
        '    "//ui/views",\n  ]\n',
        '    "//ui/color",\n    "//ui/views",\n  ]\n',
    ),
    (
        'chrome/browser/ui/views/helium/native_frame_materials.cc',
        '#include "components/prefs/pref_service.h"\n',
        '#include "components/prefs/pref_service.h"\n'
        '#include "ui/color/glyphe_red_night.h"\n',
    ),
    (
        'chrome/browser/ui/views/helium/native_frame_materials.cc',
        '  // Bluelium : une barre qui suit la page doit rester opaque, y compris\n'
        '  // Bluelium : ses onglets inactifs et le bouton nouvel onglet sur macOS.\n'
        '  return profile &&\n'
        '         !profile->GetPrefs()->GetBoolean(prefs::kGlypheFollowPageColor) &&\n'
        '         profile->GetPrefs()->GetBoolean(prefs::kHeliumNativeFrameMaterials);\n',
        '  // Bluelium : le mode Nuit garde son cadre noir et rouge opaque ;\n'
        '  // avec « Couleur de la page », le verre prend la teinte de la page.\n'
        '  return !ui::IsGlypheRedNight() && profile &&\n'
        '         profile->GetPrefs()->GetBoolean(prefs::kHeliumNativeFrameMaterials);\n',
    ),
    # --- Synchronisation de la préférence dans ContentsWebView ---------------
    (
        'chrome/browser/ui/views/frame/contents_web_view.cc',
        '    glyphe_pref_registrar_.Add(\n'
        '        prefs::kGlypheOledEnabled,\n'
        '        base::BindRepeating(&ContentsWebView::UpdateGlypheRedNight,\n'
        '                            base::Unretained(this)));\n',
        '    glyphe_pref_registrar_.Add(\n'
        '        prefs::kGlypheOledEnabled,\n'
        '        base::BindRepeating(&ContentsWebView::UpdateGlypheRedNight,\n'
        '                            base::Unretained(this)));\n'
        '    glyphe_pref_registrar_.Add(\n'
        '        prefs::kHeliumNativeFrameMaterials,\n'
        '        base::BindRepeating(&ContentsWebView::UpdateGlypheRedNight,\n'
        '                            base::Unretained(this)));\n',
    ),
    (
        'chrome/browser/ui/views/frame/contents_web_view.cc',
        '    if (ui::IsGlypheOled() != glyphe_oled) {\n'
        '      ui::SetGlypheOled(glyphe_oled);\n'
        '      ui::ColorProviderManager::Get().ResetColorProviderCache();\n'
        '      ui::NativeTheme::GetInstanceForNativeUi()->NotifyOnNativeThemeUpdated();\n'
        '    }\n'
        '  }\n',
        '    if (ui::IsGlypheOled() != glyphe_oled) {\n'
        '      ui::SetGlypheOled(glyphe_oled);\n'
        '      ui::ColorProviderManager::Get().ResetColorProviderCache();\n'
        '      ui::NativeTheme::GetInstanceForNativeUi()->NotifyOnNativeThemeUpdated();\n'
        '    }\n'
        '    const bool glyphe_glass = glyphe_pref_registrar_.prefs()->GetBoolean(\n'
        '        prefs::kHeliumNativeFrameMaterials);\n'
        '    if (ui::IsGlypheGlassFrame() != glyphe_glass) {\n'
        '      ui::SetGlypheGlassFrame(glyphe_glass);\n'
        '      ui::ColorProviderManager::Get().ResetColorProviderCache();\n'
        '      ui::NativeTheme::GetInstanceForNativeUi()->NotifyOnNativeThemeUpdated();\n'
        '    }\n'
        '  }\n',
    ),
    # --- Libellé Paramètres → Apparence --------------------------------------
    (
        'chrome/app/settings_strings.grdp',
        '    <message name="IDS_SETTINGS_NATIVE_FRAME_MATERIALS" desc="Label for the toggle which enables or disables native system materials on the browser frame.">\n'
        '      Use native frame materials (experimental)\n'
        '    </message>\n'
        '    <message name="IDS_SETTINGS_NATIVE_FRAME_MATERIALS_DESCRIPTION" desc="Description for the toggle which enables native system materials on the browser frame.">\n'
        '      Applies native materials to the browser frame surfaces. May cause UI clarity issues.\n'
        '    </message>\n',
        '    <message name="IDS_SETTINGS_NATIVE_FRAME_MATERIALS" desc="Label for the toggle which enables or disables native system materials on the browser frame.">\n'
        '      Cadre en verre\n'
        '    </message>\n'
        '    <message name="IDS_SETTINGS_NATIVE_FRAME_MATERIALS_DESCRIPTION" desc="Description for the toggle which enables native system materials on the browser frame.">\n'
        '      Applique l’effet de verre du système au cadre (Liquid Glass sur macOS 26+, flou KWin sous KDE).\n'
        '    </message>\n',
    ),
    # --- Panneau Personnaliser : interrupteur « Cadre en verre » -------------
    (
        CSM + 'customize_color_scheme_mode.mojom',
        '  // Bluelium : commande atomique des horaires Nuit (minutes locales).\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '};\n',
        '  // Bluelium : commande atomique des horaires Nuit (minutes locales).\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '  // Bluelium : cadre en verre (Liquid Glass macOS / flou KDE).\n'
        '  SetGlassFrame(bool enabled);\n'
        '};\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.mojom',
        '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '};\n',
        '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '  // Bluelium : état et disponibilité de « Cadre en verre ».\n'
        '  SetGlassFrame(bool enabled, bool available);\n'
        '};\n',
    ),
    (
        HANDLER + 'BUILD.gn',
        '    "//chrome/browser/themes",\n'
        '    "//chrome/common:constants",\n',
        '    "//chrome/browser/themes",\n'
        '    "//chrome/browser/ui:ui_features",\n'
        '    "//chrome/common:constants",\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.h',
        '  void SetFollowPageColor(bool enabled) override;\n',
        '  void SetFollowPageColor(bool enabled) override;\n'
        '  void SetGlassFrame(bool enabled) override;\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.cc',
        '#include "chrome/common/pref_names.h"\n',
        '#include "chrome/browser/ui/ui_features.h"\n'
        '#include "chrome/common/pref_names.h"\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.cc',
        '  for (const char* pref :\n'
        '       {prefs::kGlypheOledEnabled, prefs::kGlypheRedNightEnabled,\n'
        '        prefs::kGlypheFollowPageColor}) {\n',
        '  for (const char* pref :\n'
        '       {prefs::kGlypheOledEnabled, prefs::kGlypheRedNightEnabled,\n'
        '        prefs::kGlypheFollowPageColor,\n'
        '        prefs::kHeliumNativeFrameMaterials}) {\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.cc',
        'void CustomizeColorSchemeModeHandler::SetFollowPageColor(bool enabled) {\n'
        '  glyphe_prefs_.prefs()->SetBoolean(prefs::kGlypheFollowPageColor, enabled);\n'
        '}\n',
        'void CustomizeColorSchemeModeHandler::SetFollowPageColor(bool enabled) {\n'
        '  glyphe_prefs_.prefs()->SetBoolean(prefs::kGlypheFollowPageColor, enabled);\n'
        '}\n\n'
        'void CustomizeColorSchemeModeHandler::SetGlassFrame(bool enabled) {\n'
        '  glyphe_prefs_.prefs()->SetBoolean(prefs::kHeliumNativeFrameMaterials,\n'
        '                                    enabled);\n'
        '}\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.cc',
        '  remote_client_->SetFollowPageColor(\n'
        '      glyphe_prefs_.prefs()->GetBoolean(prefs::kGlypheFollowPageColor));\n',
        '  remote_client_->SetFollowPageColor(\n'
        '      glyphe_prefs_.prefs()->GetBoolean(prefs::kGlypheFollowPageColor));\n'
        '  remote_client_->SetGlassFrame(\n'
        '      glyphe_prefs_.prefs()->GetBoolean(prefs::kHeliumNativeFrameMaterials),\n'
        '      features::HeliumNativeFrameAvailable());\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '      followPageColor_: {type: Boolean, state: true},\n',
        '      followPageColor_: {type: Boolean, state: true},\n'
        '      glassFrame_: {type: Boolean, state: true},\n'
        '      glassFrameAvailable_: {type: Boolean, state: true},\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '  protected accessor followPageColor_: boolean = false;\n',
        '  protected accessor followPageColor_: boolean = false;\n'
        '  protected accessor glassFrame_: boolean = false;\n'
        '  protected accessor glassFrameAvailable_: boolean = false;\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '      this.browserProxy_.callbackRouter.setRedNightSchedule.addListener(\n'
        '          (enabled: boolean, start: number, end: number) => {\n'
        '            this.autoNight_ = enabled;\n'
        '            this.autoStart_ = start;\n'
        '            this.autoEnd_ = end;\n'
        '          }),\n'
        '    ];\n',
        '      this.browserProxy_.callbackRouter.setRedNightSchedule.addListener(\n'
        '          (enabled: boolean, start: number, end: number) => {\n'
        '            this.autoNight_ = enabled;\n'
        '            this.autoStart_ = start;\n'
        '            this.autoEnd_ = end;\n'
        '          }),\n'
        '      this.browserProxy_.callbackRouter.setGlassFrame.addListener(\n'
        '          (enabled: boolean, available: boolean) => {\n'
        '            this.glassFrame_ = enabled;\n'
        '            this.glassFrameAvailable_ = available;\n'
        '          }),\n'
        '    ];\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '  protected onFollowPageColorChange_(e: CustomEvent<boolean>) {\n'
        '    this.browserProxy_.handler.setFollowPageColor(e.detail);\n'
        '  }\n',
        '  protected onFollowPageColorChange_(e: CustomEvent<boolean>) {\n'
        '    this.browserProxy_.handler.setFollowPageColor(e.detail);\n'
        '  }\n\n'
        '  protected onGlassFrameChange_(e: CustomEvent<boolean>) {\n'
        '    this.browserProxy_.handler.setGlassFrame(e.detail);\n'
        '  }\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.html.ts',
        '    <cr-toggle ?checked="${this.followPageColor_}"\n'
        '        ?disabled="${this.isGlypheLocked_()}"\n'
        '        aria-labelledby="glypheFollowPageLabel"\n'
        '        @change="${this.onFollowPageColorChange_}"></cr-toggle>\n'
        '  </div>\n',
        '    <cr-toggle ?checked="${this.followPageColor_}"\n'
        '        ?disabled="${this.isGlypheLocked_()}"\n'
        '        aria-labelledby="glypheFollowPageLabel"\n'
        '        @change="${this.onFollowPageColorChange_}"></cr-toggle>\n'
        '  </div>\n'
        '  <div id="glypheGlassFrame" ?hidden="${!this.glassFrameAvailable_}"\n'
        '      ?locked="${this.isNight_()}" ?inert="${this.isNight_()}">\n'
        '    <span id="glypheGlassFrameLabel">Cadre en verre</span>\n'
        '    <cr-toggle ?checked="${this.glassFrame_}"\n'
        '        ?disabled="${this.isNight_()}"\n'
        '        aria-labelledby="glypheGlassFrameLabel"\n'
        '        @change="${this.onGlassFrameChange_}"></cr-toggle>\n'
        '  </div>\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.css',
        '#glypheFollowPage[locked] {\n'
        '  opacity: 0.38;\n'
        '}\n',
        '#glypheFollowPage[locked],\n'
        '#glypheGlassFrame[locked] {\n'
        '  opacity: 0.38;\n'
        '}\n\n'
        '#glypheGlassFrame {\n'
        '  align-items: center;\n'
        '  color: var(--cr-primary-text-color);\n'
        '  display: flex;\n'
        '  font-size: 13px;\n'
        '  gap: 12px;\n'
        '  justify-content: space-between;\n'
        '  margin-top: 12px;\n'
        '}\n\n'
        '#glypheGlassFrame[hidden] {\n'
        '  display: none;\n'
        '}\n',
    ),
    # --- Pas de trait pointillé OLED sous les onglets sur le verre -----------
    # Le verre couvre onglets et barre d'outils d'une seule surface : le trait
    # de séparation de dark_outline_spec.py n'y a pas de sens. Le mode Nuit
    # garde un cadre opaque, donc son trait.
    (
        'chrome/browser/ui/views/toolbar/toolbar_view.cc',
        '  if (ui::BlueliumDarkOutline() && browser_view_->ShouldDrawTabStrip()) {\n',
        '  const bool glyphe_glass =\n'
        '      ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight();\n'
        '  if (ui::BlueliumDarkOutline() && !glyphe_glass &&\n'
        '      browser_view_->ShouldDrawTabStrip()) {\n',
    ),
    # --- Lisibilité sur le verre : texte des onglets inactifs plein ----------
    # Les onglets inactifs n'ont pas de fond : leur texte se pose sur le verre,
    # dont la clarté dépend de ce qui passe derrière la fenêtre. La couleur
    # atténuée (prism->muted) y devenait illisible.
    (
        'chrome/browser/ui/color/chrome_color_mixers.cc',
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
        '  // Bluelium : sur le cadre en verre, onglets inactifs et bouton « + »\n'
        '  // reprennent la couleur pleine du texte de l’onglet actif.\n'
        '  if (ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight()) {\n'
        '    ui::ColorMixer& glass = provider->AddMixer();\n'
        '    for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '             kColorTabForegroundInactiveFrameActive,\n'
        '             kColorNewTabButtonForegroundFrameActive,\n'
        '             kColorNewTabButtonCRForegroundFrameActive}) {\n'
        '      glass[id] = {kColorTabForegroundActiveFrameActive};\n'
        '    }\n'
        '    for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '             kColorTabForegroundInactiveFrameInactive,\n'
        '             kColorNewTabButtonForegroundFrameInactive,\n'
        '             kColorNewTabButtonCRForegroundFrameInactive}) {\n'
        '      glass[id] = {kColorTabForegroundActiveFrameInactive};\n'
        '    }\n'
        '  }\n\n'
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
    ),
]
