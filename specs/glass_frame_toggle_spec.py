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
        'COMPONENT_EXPORT(COLOR) bool IsGlypheGlassFrame();\n\n'
        '// Bluelium : teinte et transparence du verre (panneau Personnaliser).\n'
        '// Sans teinte choisie, le verre suit la couleur du thème.\n'
        'COMPONENT_EXPORT(COLOR) void SetGlypheGlassTint(bool custom, SkColor tint);\n'
        'COMPONENT_EXPORT(COLOR) bool HasGlypheGlassTint();\n'
        '// Teinte à appliquer : la teinte choisie, sinon `theme_color`.\n'
        'COMPONENT_EXPORT(COLOR) SkColor GlypheGlassTint(SkColor theme_color);\n'
        '// Transparence de 0 (presque opaque) à 100 (le plus transparent lisible).\n'
        'COMPONENT_EXPORT(COLOR) void SetGlypheGlassTransparency(int percent);\n'
        'COMPONENT_EXPORT(COLOR) int GetGlypheGlassTransparency();\n'
        '// Opacité de la teinte. À 100 % de transparence, la plus faible qui garde\n'
        '// le texte lisible (4,5:1) même sur un fond tout blanc ou tout noir\n'
        '// derrière la fenêtre, plafonnée à 0,8 ; à 0 %, 0,95.\n'
        'COMPONENT_EXPORT(COLOR) float GlypheGlassTintAlpha(SkColor tint);\n'
        '// Texte et icônes posés sur le verre de cette teinte.\n'
        'COMPONENT_EXPORT(COLOR) SkColor GlypheGlassForeground(SkColor tint);\n',
    ),
    (
        'ui/color/glyphe_prism.cc',
        'std::atomic<bool> g_oled{false};\n',
        'std::atomic<bool> g_oled{false};\n'
        'std::atomic<bool> g_glass_frame{false};\n'
        'std::atomic<bool> g_glass_tint_custom{false};\n'
        'std::atomic<SkColor> g_glass_tint{SK_ColorWHITE};\n'
        'std::atomic<int> g_glass_transparency{100};\n\n'
        '// Bluelium : texte clair sur une teinte foncée, foncé sur une teinte claire.\n'
        'bool GlassWantsLightText(SkColor tint) {\n'
        '#if BUILDFLAG(IS_LINUX)\n'
        '  // Sous Linux (flou KWin), les teintes saturées translucides (rouge, bleu,\n'
        '  // vert, rose…) sont plus lisibles en texte clair jusqu\'à 0,30.\n'
        '  return color_utils::GetRelativeLuminance(tint) < 0.30f;\n'
        '#else\n'
        '  return color_utils::GetRelativeLuminance(tint) < 0.18f;\n'
        '#endif\n'
        '}\n',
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
        '}\n\n'
        'void SetGlypheGlassTint(bool custom, SkColor tint) {\n'
        '  g_glass_tint.store(SkColorSetA(tint, SK_AlphaOPAQUE));\n'
        '  g_glass_tint_custom.store(custom);\n'
        '}\n\n'
        'bool HasGlypheGlassTint() {\n'
        '  return g_glass_tint_custom.load();\n'
        '}\n\n'
        'SkColor GlypheGlassTint(SkColor theme_color) {\n'
        '  if (g_glass_tint_custom.load()) {\n'
        '    return g_glass_tint.load();\n'
        '  }\n'
        '  const SkColor base = SkColorSetA(theme_color, SK_AlphaOPAQUE);\n'
        '  // Thème clair : le cadre opaque est un peu gris pour se détacher des\n'
        '  // onglets ; sur le verre il paraissait terne. On tire vers le blanc\n'
        '  // en gardant une trace de la couleur du thème.\n'
        '  return GlassWantsLightText(base)\n'
        '             ? base\n'
        '             : color_utils::AlphaBlend(SK_ColorWHITE, base, SkAlpha{0xd0});\n'
        '}\n\n'
        'void SetGlypheGlassTransparency(int percent) {\n'
        '  g_glass_transparency.store(std::clamp(percent, 0, 100));\n'
        '}\n\n'
        'int GetGlypheGlassTransparency() {\n'
        '  return g_glass_transparency.load();\n'
        '}\n\n'
        'float GlypheGlassTintAlpha(SkColor tint) {\n'
        '  tint = SkColorSetA(tint, SK_AlphaOPAQUE);\n'
        '#if BUILDFLAG(IS_LINUX)\n'
        '  // Bluelium (Linux KDE) : laisser passer le flou KWin derrière les\n'
        '  // couleurs (0,32 pour les teintes vives, 0,42 clair / 0,48 sombre pour\n'
        '  // les neutres à 100 % de transparence ; jusqu\'à 0,95 à 0 %).\n'
        '  const int r = SkColorGetR(tint);\n'
        '  const int g = SkColorGetG(tint);\n'
        '  const int b = SkColorGetB(tint);\n'
        '  const float chroma = (std::max({r, g, b}) - std::min({r, g, b})) / 255.f;\n'
        '  const float neutral_lightest = GlassWantsLightText(tint) ? 0.48f : 0.42f;\n'
        '  const float lightest =\n'
        '      neutral_lightest - (neutral_lightest - 0.32f) * chroma;\n'
        '#else\n'
        '  const bool light_text = GlassWantsLightText(tint);\n'
        '  // Pire cas : un fond de la clarté du texte passe derrière la fenêtre.\n'
        '  const SkColor behind = light_text ? SK_ColorWHITE : SK_ColorBLACK;\n'
        '  // Luminance prudente du texte (pas tout à fait blanc ou noir).\n'
        '  const float text = light_text ? 0.8f : 0.025f;\n'
        '  // Plafond 0,8 (valeur de Helium) : les teintes saturées n’atteignent\n'
        '  // jamais 4,5:1, le verre doit rester visible.\n'
        '  float lightest = 0.8f;\n'
        '  // Teinte claire : plancher plus haut, sinon le verre de macOS\n'
        '  // grise le blanc.\n'
        '  for (float alpha = light_text ? 0.52f : 0.66f; alpha < 0.8f;\n'
        '       alpha += 0.02f) {\n'
        '    const float mix = color_utils::GetRelativeLuminance(\n'
        '        color_utils::AlphaBlend(tint, behind, alpha));\n'
        '    if (color_utils::GetContrastRatio(mix, text) >= 4.5f) {\n'
        '      lightest = alpha;\n'
        '      break;\n'
        '    }\n'
        '  }\n'
        '#endif\n'
        '  constexpr float kMostOpaque = 0.95f;\n'
        '  const float opacity = 1.f - g_glass_transparency.load() / 100.f;\n'
        '  return lightest + (kMostOpaque - lightest) * opacity;\n'
        '}\n\n'
        'SkColor GlypheGlassForeground(SkColor tint) {\n'
        '  return GlassWantsLightText(SkColorSetA(tint, SK_AlphaOPAQUE))\n'
        '             ? SkColorSetRGB(0xf1, 0xf3, 0xf4)\n'
        '             : SkColorSetRGB(0x1f, 0x1f, 0x1f);\n'
        '}\n',
    ),
    (
        'ui/color/glyphe_prism.cc',
        '#include <atomic>\n',
        '#include <algorithm>\n'
        '#include <atomic>\n'
        '#include "build/build_config.h"\n',
    ),
    # --- Préférences de teinte et de transparence du verre -------------------
    (
        'chrome/common/pref_names.h',
        'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n',
        'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n'
        '// Bluelium : teinte choisie pour le cadre en verre (sinon celle du thème).\n'
        'inline constexpr char kBlueliumGlassTintCustom[] = "bluelium.glass.tint_custom";\n'
        'inline constexpr char kBlueliumGlassTint[] = "bluelium.glass.tint";\n'
        '// Bluelium : transparence du verre, de 0 (opaque) à 100 (le plus transparent).\n'
        'inline constexpr char kBlueliumGlassTransparency[] =\n'
        '    "bluelium.glass.transparency";\n',
    ),
    (
        'chrome/browser/ui/prefs/prefs_tab_helper.cc',
        '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n',
        '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n'
        '  registry->RegisterBooleanPref(prefs::kBlueliumGlassTintCustom, false);\n'
        '  registry->RegisterIntegerPref(prefs::kBlueliumGlassTint,\n'
        '                                static_cast<int>(0xff9aa0a6));\n'
        '  registry->RegisterIntegerPref(prefs::kBlueliumGlassTransparency, 100);\n',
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
        '    for (const char* glass_pref :\n'
        '         {prefs::kHeliumNativeFrameMaterials, prefs::kBlueliumGlassTintCustom,\n'
        '          prefs::kBlueliumGlassTint, prefs::kBlueliumGlassTransparency}) {\n'
        '      glyphe_pref_registrar_.Add(\n'
        '          glass_pref,\n'
        '          base::BindRepeating(&ContentsWebView::UpdateGlypheRedNight,\n'
        '                              base::Unretained(this)));\n'
        '    }\n',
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
        '    const bool glass_tint_custom = glyphe_pref_registrar_.prefs()->GetBoolean(\n'
        '        prefs::kBlueliumGlassTintCustom);\n'
        '    const SkColor glass_tint = static_cast<SkColor>(\n'
        '        glyphe_pref_registrar_.prefs()->GetInteger(prefs::kBlueliumGlassTint));\n'
        '    const int glass_transparency = glyphe_pref_registrar_.prefs()->GetInteger(\n'
        '        prefs::kBlueliumGlassTransparency);\n'
        '    // Teinte et transparence changent le fond du verre (repeint au\n'
        '    // changement de thème) et, pour la teinte, la couleur du texte.\n'
        '    bool glass_colors_changed = false;\n'
        '    if (ui::IsGlypheGlassFrame() != glyphe_glass) {\n'
        '      ui::SetGlypheGlassFrame(glyphe_glass);\n'
        '      glass_colors_changed = true;\n'
        '    }\n'
        '    if (ui::HasGlypheGlassTint() != glass_tint_custom ||\n'
        '        (glass_tint_custom &&\n'
        '         ui::GlypheGlassTint(SK_ColorBLACK) !=\n'
        '             SkColorSetA(glass_tint, SK_AlphaOPAQUE))) {\n'
        '      ui::SetGlypheGlassTint(glass_tint_custom, glass_tint);\n'
        '      glass_colors_changed = true;\n'
        '    }\n'
        '    const bool glass_transparency_changed =\n'
        '        ui::GetGlypheGlassTransparency() != glass_transparency;\n'
        '    ui::SetGlypheGlassTransparency(glass_transparency);\n'
        '    if (glass_colors_changed || glass_transparency_changed) {\n'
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
        '  // Bluelium : teinte du verre (`custom` faux : suit le thème) et\n'
        '  // transparence de 0 à 100.\n'
        '  SetGlassTint(bool custom, uint32 color);\n'
        '  SetGlassTransparency(int32 percent);\n'
        '};\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.mojom',
        '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '};\n',
        '  // Bluelium : envoyé à l’ouverture et à chaque changement de pref.\n'
        '  SetRedNightSchedule(bool enabled, int32 start_minutes, int32 end_minutes);\n'
        '  // Bluelium : état, disponibilité et réglages de « Cadre en verre ».\n'
        '  SetGlassFrame(bool enabled, bool available, bool tint_custom,\n'
        '                uint32 tint, int32 transparency);\n'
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
        '  void SetGlassFrame(bool enabled) override;\n'
        '  void SetGlassTint(bool custom, uint32_t color) override;\n'
        '  void SetGlassTransparency(int32_t percent) override;\n',
    ),
    (
        HANDLER + 'customize_color_scheme_mode_handler.cc',
        '#include "chrome/common/pref_names.h"\n',
        '#include <algorithm>\n\n'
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
        '        prefs::kHeliumNativeFrameMaterials, prefs::kBlueliumGlassTintCustom,\n'
        '        prefs::kBlueliumGlassTint, prefs::kBlueliumGlassTransparency}) {\n',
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
        '}\n\n'
        'void CustomizeColorSchemeModeHandler::SetGlassTint(bool custom,\n'
        '                                                   uint32_t color) {\n'
        '  glyphe_prefs_.prefs()->SetInteger(prefs::kBlueliumGlassTint,\n'
        '                                    static_cast<int>(color | 0xff000000u));\n'
        '  glyphe_prefs_.prefs()->SetBoolean(prefs::kBlueliumGlassTintCustom, custom);\n'
        '}\n\n'
        'void CustomizeColorSchemeModeHandler::SetGlassTransparency(int32_t percent) {\n'
        '  glyphe_prefs_.prefs()->SetInteger(prefs::kBlueliumGlassTransparency,\n'
        '                                    std::clamp(percent, 0, 100));\n'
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
        '      features::HeliumNativeFrameAvailable(),\n'
        '      glyphe_prefs_.prefs()->GetBoolean(prefs::kBlueliumGlassTintCustom),\n'
        '      static_cast<uint32_t>(\n'
        '          glyphe_prefs_.prefs()->GetInteger(prefs::kBlueliumGlassTint)),\n'
        '      glyphe_prefs_.prefs()->GetInteger(prefs::kBlueliumGlassTransparency));\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '      followPageColor_: {type: Boolean, state: true},\n',
        '      followPageColor_: {type: Boolean, state: true},\n'
        '      glassFrame_: {type: Boolean, state: true},\n'
        '      glassFrameAvailable_: {type: Boolean, state: true},\n'
        '      glassTintCustom_: {type: Boolean, state: true},\n'
        '      glassTint_: {type: Number, state: true},\n'
        '      glassTransparency_: {type: Number, state: true},\n',
    ),
    (
        CSM + 'customize_color_scheme_mode.ts',
        '  protected accessor followPageColor_: boolean = false;\n',
        '  protected accessor followPageColor_: boolean = false;\n'
        '  protected accessor glassFrame_: boolean = false;\n'
        '  protected accessor glassFrameAvailable_: boolean = false;\n'
        '  protected accessor glassTintCustom_: boolean = false;\n'
        '  protected accessor glassTint_: number = 0xff9aa0a6;\n'
        '  protected accessor glassTransparency_: number = 100;\n'
        '  // Bluelium : envois groupés pendant qu’on fait glisser couleur ou curseur.\n'
        '  private glassTimer_: number|null = null;\n'
        '  private glassSend_: (() => void)|null = null;\n',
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
        '          (enabled: boolean, available: boolean, tintCustom: boolean,\n'
        '           tint: number, transparency: number) => {\n'
        '            this.glassFrame_ = enabled;\n'
        '            this.glassFrameAvailable_ = available;\n'
        '            this.glassTintCustom_ = tintCustom;\n'
        '            this.glassTint_ = tint;\n'
        '            this.glassTransparency_ = transparency;\n'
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
        '  }\n\n'
        '  protected glassTintHex_(): string {\n'
        '    return \'#\' + (this.glassTint_ & 0xffffff).toString(16).padStart(6, \'0\');\n'
        '  }\n\n'
        '  private sendGlass_(send: () => void) {\n'
        '    this.glassSend_ = send;\n'
        '    if (this.glassTimer_ !== null) {\n'
        '      return;\n'
        '    }\n'
        '    this.glassTimer_ = setTimeout(() => {\n'
        '      this.glassTimer_ = null;\n'
        '      const pending = this.glassSend_;\n'
        '      this.glassSend_ = null;\n'
        '      pending?.();\n'
        '    }, 80);\n'
        '  }\n\n'
        '  protected onGlassTintThemeClick_() {\n'
        '    this.glassTintCustom_ = false;\n'
        '    this.browserProxy_.handler.setGlassTint(false, this.glassTint_);\n'
        '  }\n\n'
        '  protected onGlassTintInput_(e: Event) {\n'
        '    const hex = (e.target as HTMLInputElement).value;\n'
        '    const color = 0xff000000 + parseInt(hex.slice(1), 16);\n'
        '    this.glassTintCustom_ = true;\n'
        '    this.glassTint_ = color;\n'
        '    this.sendGlass_(() => this.browserProxy_.handler.setGlassTint(true, color));\n'
        '  }\n\n'
        '  protected onGlassTransparencyInput_(e: Event) {\n'
        '    const value = Number((e.target as HTMLInputElement).value);\n'
        '    this.glassTransparency_ = value;\n'
        '    this.sendGlass_(\n'
        '        () => this.browserProxy_.handler.setGlassTransparency(value));\n'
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
        '  </div>\n'
        '  <div id="glypheGlassOptions"\n'
        '      ?hidden="${!this.glassFrameAvailable_ || !this.glassFrame_}"\n'
        '      ?locked="${this.isNight_()}" ?inert="${this.isNight_()}">\n'
        '    <div class="glyphe-glass-row">\n'
        '      <span id="glypheGlassTintLabel">Teinte</span>\n'
        '      <div class="glyphe-glass-tint" role="group"\n'
        '          aria-labelledby="glypheGlassTintLabel">\n'
        '        <button type="button" class="glyphe-glass-chip"\n'
        '            aria-pressed="${!this.glassTintCustom_}"\n'
        '            ?selected="${!this.glassTintCustom_}"\n'
        '            @click="${this.onGlassTintThemeClick_}">Thème</button>\n'
        '        <label class="glyphe-glass-chip glyphe-glass-swatch"\n'
        '            ?selected="${this.glassTintCustom_}">\n'
        '          <input type="color" aria-label="Couleur du verre"\n'
        '              .value="${this.glassTintHex_()}"\n'
        '              @input="${this.onGlassTintInput_}">\n'
        '        </label>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="glyphe-glass-row">\n'
        '      <span id="glypheGlassTransparencyLabel">Transparence</span>\n'
        '      <input type="range" min="0" max="100" step="5"\n'
        '          aria-labelledby="glypheGlassTransparencyLabel"\n'
        '          aria-valuetext="${this.glassTransparency_}\u00a0%"\n'
        '          .value="${String(this.glassTransparency_)}"\n'
        '          @input="${this.onGlassTransparencyInput_}">\n'
        '    </div>\n'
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
        '}\n\n'
        '#glypheGlassOptions {\n'
        '  display: flex;\n'
        '  flex-direction: column;\n'
        '  gap: 8px;\n'
        '  margin-top: 8px;\n'
        '}\n\n'
        '#glypheGlassOptions[hidden] {\n'
        '  display: none;\n'
        '}\n\n'
        '#glypheGlassOptions[locked] {\n'
        '  opacity: 0.38;\n'
        '}\n\n'
        '.glyphe-glass-row {\n'
        '  align-items: center;\n'
        '  color: var(--cr-primary-text-color);\n'
        '  display: flex;\n'
        '  font-size: 13px;\n'
        '  gap: 12px;\n'
        '  justify-content: space-between;\n'
        '  min-height: 32px;\n'
        '}\n\n'
        '.glyphe-glass-tint {\n'
        '  align-items: center;\n'
        '  display: flex;\n'
        '  gap: 8px;\n'
        '}\n\n'
        '.glyphe-glass-chip {\n'
        '  align-items: center;\n'
        '  background: transparent;\n'
        '  border: 1px solid var(--cr-separator-color);\n'
        '  border-radius: 8px;\n'
        '  box-sizing: border-box;\n'
        '  color: var(--cr-primary-text-color);\n'
        '  cursor: pointer;\n'
        '  display: inline-flex;\n'
        '  font: inherit;\n'
        '  font-size: 12px;\n'
        '  justify-content: center;\n'
        '  min-height: 28px;\n'
        '  padding: 4px 12px;\n'
        '}\n\n'
        '@media (prefers-reduced-motion: no-preference) {\n'
        '  .glyphe-glass-chip {\n'
        '    transition: background-color 150ms cubic-bezier(0.2, 0.8, 0.2, 1),\n'
        '        border-color 150ms cubic-bezier(0.2, 0.8, 0.2, 1);\n'
        '  }\n'
        '}\n\n'
        '.glyphe-glass-chip:hover {\n'
        '  background: color-mix(in srgb, var(--cr-primary-text-color) 8%, transparent);\n'
        '}\n\n'
        '.glyphe-glass-chip[selected] {\n'
        '  background: color-mix(in srgb, var(--color-sys-primary, var(--cr-primary-text-color)) 12%, transparent);\n'
        '  border-color: var(--color-sys-primary, var(--cr-primary-text-color));\n'
        '}\n\n'
        '.glyphe-glass-chip:focus-visible,\n'
        '.glyphe-glass-swatch:focus-within {\n'
        '  outline: 2px solid var(--cr-focus-outline-color);\n'
        '  outline-offset: 2px;\n'
        '}\n\n'
        '.glyphe-glass-swatch {\n'
        '  padding: 3px;\n'
        '}\n\n'
        '.glyphe-glass-swatch input {\n'
        '  appearance: none;\n'
        '  background: none;\n'
        '  border: none;\n'
        '  cursor: pointer;\n'
        '  height: 20px;\n'
        '  padding: 0;\n'
        '  width: 32px;\n'
        '}\n\n'
        '.glyphe-glass-swatch input:focus {\n'
        '  outline: none;\n'
        '}\n\n'
        '.glyphe-glass-swatch input::-webkit-color-swatch-wrapper {\n'
        '  padding: 0;\n'
        '}\n\n'
        '.glyphe-glass-swatch input::-webkit-color-swatch {\n'
        '  border: none;\n'
        '  border-radius: 5px;\n'
        '}\n\n'
        '#glypheGlassOptions input[type=range] {\n'
        '  accent-color: var(--color-sys-primary, var(--cr-primary-text-color));\n'
        '  flex: 1;\n'
        '  max-width: 160px;\n'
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
    # --- Pastille des extensions translucide sur le verre --------------------
    (
        'chrome/browser/ui/views/extensions/extensions_toolbar_desktop.cc',
        '#include "ui/color/bluelium_dark_outline.h"\n',
        '#include "ui/color/bluelium_dark_outline.h"\n'
        '#include "ui/color/glyphe_prism.h"\n',
    ),
    (
        'chrome/browser/ui/views/extensions/extensions_toolbar_desktop.cc',
        '  if (ui::BlueliumDarkOutline() && !has_page_box) {\n',
        '  if (ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight() &&\n'
        '      !has_page_box) {\n'
        '    flags.setColor(SkColorSetA(colors->GetColor(kColorToolbarButtonIcon),\n'
        '                               SkAlpha{0x1c}));\n'
        '    canvas->DrawRoundRect(gfx::RectF(bounds), kBlueliumGroupCornerRadius,\n'
        '                          flags);\n'
        '    return;\n'
        '  }\n'
        '  if (ui::BlueliumDarkOutline() && !has_page_box) {\n',
    ),
    # --- Favicons thématisés des onglets : actif sur son fond, inactif sur verre
    (
        'chrome/browser/ui/views/tabs/tab/BUILD.gn',
        '    "//content/public/browser",\n'
        '    "//ui/base",\n'
        '    "//ui/views",\n',
        '    "//content/public/browser",\n'
        '    "//ui/base",\n'
        '    "//ui/color",\n'
        '    "//ui/views",\n',
    ),
    (
        'chrome/browser/ui/views/tabs/tab/tab_icon.cc',
        '#include "ui/color/color_provider.h"\n',
        '#include "ui/color/color_provider.h"\n'
        '#include "ui/color/glyphe_prism.h"\n'
        '#include "ui/color/glyphe_red_night.h"\n',
    ),
    (
        'chrome/browser/ui/views/tabs/tab/tab_icon.cc',
        '  if (!GetNonDefaultFavicon() || should_themify_favicon_) {\n'
        '    themed_favicon_ = tabs::ThemeFaviconForTab(\n'
        '        favicon_.Rasterize(GetColorProvider()), *GetColorProvider());\n'
        '  } else if (is_monochrome_favicon_) {\n'
        '    themed_favicon_ = tabs::ThemeMonochromeFaviconForTab(\n'
        '        favicon_.Rasterize(GetColorProvider()), *GetColorProvider(),\n'
        '        is_active_tab_);\n'
        '  } else {\n'
        '    themed_favicon_ = gfx::ImageSkia();\n'
        '  }\n',
        '  const ui::ColorProvider* cp = GetColorProvider();\n'
        '  const bool custom_glass =\n'
        '      ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight() &&\n'
        '      ui::HasGlypheGlassTint();\n'
        '  if (!GetNonDefaultFavicon() || should_themify_favicon_) {\n'
        '    if (custom_glass) {\n'
        '      const SkColor fg = cp->GetColor(\n'
        '          is_active_tab_ ? kColorTabForegroundActiveFrameActive\n'
        '                         : kColorTabForegroundInactiveFrameActive);\n'
        '      if (is_active_tab_) {\n'
        '        const SkColor bg =\n'
        '            cp->GetColor(kColorTabBackgroundActiveFrameActive);\n'
        '        themed_favicon_ =\n'
        '            favicon::ThemeFavicon(favicon_.Rasterize(cp), fg, bg, bg);\n'
        '      } else {\n'
        '        themed_favicon_ = gfx::ImageSkiaOperations::CreateColorMask(\n'
        '            favicon_.Rasterize(cp), fg);\n'
        '      }\n'
        '    } else {\n'
        '      themed_favicon_ =\n'
        '          tabs::ThemeFaviconForTab(favicon_.Rasterize(cp), *cp);\n'
        '    }\n'
        '  } else if (is_monochrome_favicon_) {\n'
        '    if (custom_glass && !is_active_tab_) {\n'
        '      themed_favicon_ = gfx::ImageSkiaOperations::CreateColorMask(\n'
        '          favicon_.Rasterize(cp),\n'
        '          cp->GetColor(kColorTabForegroundInactiveFrameActive));\n'
        '    } else {\n'
        '      themed_favicon_ = tabs::ThemeMonochromeFaviconForTab(\n'
        '          favicon_.Rasterize(cp), *cp, is_active_tab_);\n'
        '    }\n'
        '  } else {\n'
        '    themed_favicon_ = gfx::ImageSkia();\n'
        '  }\n',
    ),
    # --- Lisibilité sur le verre : texte des onglets inactifs plein ----------
    # Les onglets inactifs n'ont pas de fond : leur texte se pose sur le verre,
    # dont la clarté dépend de ce qui passe derrière la fenêtre. La couleur
    # atténuée (prism->muted) y devenait illisible.
    (
        'chrome/browser/ui/color/chrome_color_mixers.cc',
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
        '  // Bluelium : sur le cadre en verre, onglets inactifs, bouton « + » et\n'
        '  // bouton fermer du panneau reprennent la couleur pleine de l’onglet actif.\n'
        '  if (ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight()) {\n'
        '    ui::ColorMixer& glass = provider->AddMixer();\n'
        '    for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '             kColorTabForegroundInactiveFrameActive,\n'
        '             kColorNewTabButtonForegroundFrameActive,\n'
        '             kColorNewTabButtonCRForegroundFrameActive,\n'
        '             kColorSidePanelHeaderButtonIcon}) {\n'
        '      glass[id] = {kColorTabForegroundActiveFrameActive};\n'
        '    }\n'
        '    for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '             kColorTabForegroundInactiveFrameInactive,\n'
        '             kColorNewTabButtonForegroundFrameInactive,\n'
        '             kColorNewTabButtonCRForegroundFrameInactive}) {\n'
        '      glass[id] = {kColorTabForegroundActiveFrameInactive};\n'
        '    }\n'
        '    // Teinte choisie : tout ce qui se pose directement sur le verre\n'
        '    // (onglets inactifs, « + », barre d’outils, en-tête du panneau latéral)\n'
        '    // suit sa clarté ; l’onglet actif et le champ d’adresse gardent leur fond.\n'
        '    if (ui::HasGlypheGlassTint()) {\n'
        '      const SkColor on_glass =\n'
        '          ui::GlypheGlassForeground(ui::GlypheGlassTint(SK_ColorBLACK));\n'
        '      for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '               kColorTabForegroundInactiveFrameActive,\n'
        '               kColorTabForegroundInactiveFrameInactive,\n'
        '               kColorNewTabButtonForegroundFrameActive,\n'
        '               kColorNewTabButtonForegroundFrameInactive,\n'
        '               kColorNewTabButtonCRForegroundFrameActive,\n'
        '               kColorNewTabButtonCRForegroundFrameInactive,\n'
        '               kColorToolbarButtonIcon,\n'
        '               kColorToolbarButtonIconDefault,\n'
        '               kColorToolbarButtonIconHovered,\n'
        '               kColorToolbarButtonIconPressed,\n'
        '               kColorToolbarText,\n'
        '               kColorSidePanelEntryTitle,\n'
        '               kColorSidePanelEntryIcon,\n'
        '               kColorSidePanelHeaderButtonIcon}) {\n'
        '        glass[id] = {on_glass};\n'
        '      }\n'
        '      glass[kColorToolbarButtonIconInactive] = {SkColorSetA(on_glass, 0x66)};\n'
        '      glass[kColorToolbarButtonIconDisabled] = {SkColorSetA(on_glass, 0x66)};\n'
        '      glass[kColorSidePanelHeaderButtonIconDisabled] =\n'
        '          {SkColorSetA(on_glass, 0x66)};\n'
        '      glass[kColorToolbarInkDropHover] = {SkColorSetA(on_glass, 0x1a)};\n'
        '      glass[kColorToolbarInkDropRipple] = {SkColorSetA(on_glass, 0x28)};\n'
        '      glass[kColorGlyphePageColorButtonBackground] = {SK_ColorTRANSPARENT};\n'
        '    }\n'
        '  }\n\n'
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
    ),
]
