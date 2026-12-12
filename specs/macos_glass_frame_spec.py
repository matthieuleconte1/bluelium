"""Bluelium : cadre en verre Liquid Glass sur macOS 26+ (NSGlassEffectView).

Helium macOS remplace GlassFrameService par son propre système de matériaux de
cadre natifs (`native_frame_materials_mac.mm`, qui utilise `NSVisualEffectView`).
Cette spec utilise `NSGlassEffectView` (Liquid Glass) dès macOS 26, avec repli
sur `NSVisualEffectView` pour macOS < 26, et supprime la dépendance `//ui/color`
devenue en double dans `BUILD.gn` après `glass_frame_toggle_spec.py`.
La teinte et l'opacité viennent des réglages du verre (`ui/color/glyphe_prism`).

Optimisations WindowServer (sans changer le rendu) :
- `contentView` natif sur `NSGlassEffectView` (au lieu d'un `addSubview:` direct
  et `wantsLayer = YES`), `tintColor = nil` ;
- cache complet (mode, couleur du thème, teinte et transparence du verre) dans
  `BrowserNativeWidgetMac::UpdateBackgroundColor()` et sur la vue verre :
  `appearance` et `backgroundColor` ne sont plus réaffectés à chaque changement
  de focus ou notification redondante ;
Pas de vue d'occlusion opaque sous la page : sur macOS, une sous-vue de
`contentView` est dessinée au-dessus du rendu Chromium et masquait la page.
"""

BUILD_GN = 'chrome/browser/ui/views/helium/BUILD.gn'
FRAME_BUILD_GN = 'chrome/browser/ui/views/frame/BUILD.gn'
MAC_H = 'chrome/browser/ui/views/helium/native_frame_materials_mac.h'
MAC_MM = 'chrome/browser/ui/views/helium/native_frame_materials_mac.mm'
NFM_CC = 'chrome/browser/ui/views/helium/native_frame_materials.cc'
WIDGET_H = 'chrome/browser/ui/views/frame/browser_native_widget_mac.h'
WIDGET_MM = 'chrome/browser/ui/views/frame/browser_native_widget_mac.mm'
MCV_CC = 'chrome/browser/ui/views/frame/multi_contents_view.cc'
BV_CC = 'chrome/browser/ui/views/frame/browser_view.cc'

NEW_FILES = {}

EDITS = [
    (
        BUILD_GN,
        '    deps += [\n'
        '      "//skia",\n'
        '      "//ui/color",\n'
        '    ]\n',
        '    deps += [\n'
        '      "//skia",\n'
        '    ]\n\n'
        '    frameworks = [ "QuartzCore.framework" ]\n',
    ),
    (
        FRAME_BUILD_GN,
        '      "//components/web_modal",\n'
        '      "//skia",\n'
        '      "//ui/accessibility",\n',
        '      "//components/web_modal",\n'
        '      "//skia",\n'
        '      "//ui/accessibility",\n'
        '      "//ui/color",\n',
    ),
    (
        MAC_MM,
        '#import "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n',
        '#import "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n\n'
        '#import <QuartzCore/QuartzCore.h>\n\n'
        '#include "ui/color/glyphe_prism.h"\n',
    ),
    (
        MAC_MM,
        '// NSVisualEffectView intercepts hit testing even when added below the\n',
        '// Bluelium : Liquid Glass natif sur macOS 26+ (NSGlassEffectView).\n'
        'API_AVAILABLE(macos(26.0))\n'
        '@interface BlueliumLiquidGlassBackgroundView : NSGlassEffectView\n'
        '@property(nonatomic, strong) NSView* themeTintOverlay;\n'
        '@property(nonatomic, assign) BOOL hasCachedStyle;\n'
        '@property(nonatomic, assign) BOOL lastIsDark;\n'
        '@end\n\n'
        '@implementation BlueliumLiquidGlassBackgroundView\n\n'
        '@synthesize themeTintOverlay = _themeTintOverlay;\n'
        '@synthesize hasCachedStyle = _hasCachedStyle;\n'
        '@synthesize lastIsDark = _lastIsDark;\n\n'
        '- (NSView*)hitTest:(NSPoint)point {\n'
        '  return nil;\n'
        '}\n'
        '@end\n\n'
        '// NSVisualEffectView intercepts hit testing even when added below the\n',
    ),
    (
        MAC_MM,
        'NSView* CreateNativeFrameMaterialBackgroundView(NSRect frame) {\n'
        '  HeliumFrameMaterialBackgroundView* material_view =\n',
        'NSView* CreateNativeFrameMaterialBackgroundView(NSRect frame) {\n'
        '  if (@available(macOS 26.0, *)) {\n'
        '    BlueliumLiquidGlassBackgroundView* glass_view =\n'
        '        [[BlueliumLiquidGlassBackgroundView alloc] initWithFrame:frame];\n'
        '    glass_view.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;\n'
        '    glass_view.style = NSGlassEffectViewStyleRegular;\n'
        '    glass_view.tintColor = nil;\n'
        '    glass_view.themeTintOverlay =\n'
        '        CreateFrameMaterialTintView(glass_view.bounds, [NSColor clearColor]);\n'
        '    glass_view.contentView = glass_view.themeTintOverlay;\n'
        '    return glass_view;\n'
        '  }\n\n'
        '  HeliumFrameMaterialBackgroundView* material_view =\n',
    ),
    (
        MAC_MM,
        'void UpdateNativeFrameMaterialBackgroundView(\n'
        '    NSView* background_view,\n'
        '    ui::ColorProviderKey::ColorMode color_mode,\n'
        '    SkColor theme_color) {\n'
        '  auto* material_view =\n',
        'void UpdateNativeFrameMaterialBackgroundView(\n'
        '    NSView* background_view,\n'
        '    ui::ColorProviderKey::ColorMode color_mode,\n'
        '    SkColor theme_color) {\n'
        '  if (@available(macOS 26.0, *)) {\n'
        '    if ([background_view\n'
        '            isKindOfClass:[BlueliumLiquidGlassBackgroundView class]]) {\n'
        '      auto* glass_view =\n'
        '          base::apple::ObjCCastStrict<BlueliumLiquidGlassBackgroundView>(\n'
        '              background_view);\n'
        '      // Teinte du panneau Personnaliser, sinon celle du thème ; opacité\n'
        '      // selon la transparence choisie, jamais sous le seuil de lisibilité.\n'
        '      const SkColor tint = ui::GlypheGlassTint(theme_color);\n'
        '      const bool is_dark =\n'
        '          ui::HasGlypheGlassTint()\n'
        '              ? ui::GlypheGlassForeground(tint) != SkColorSetRGB(0x1f, 0x1f, 0x1f)\n'
        '              : color_mode == ui::ColorProviderKey::ColorMode::kDark;\n'
        '      if (!glass_view.hasCachedStyle || glass_view.lastIsDark != is_dark) {\n'
        '        glass_view.hasCachedStyle = YES;\n'
        '        glass_view.lastIsDark = is_dark;\n'
        '        glass_view.appearance =\n'
        '            [NSAppearance appearanceNamed:is_dark ? NSAppearanceNameVibrantDark\n'
        '                                                  : NSAppearanceNameVibrantLight];\n'
        '      }\n'
        '      const CGFloat red = SkColorGetR(tint) / 255.0;\n'
        '      const CGFloat green = SkColorGetG(tint) / 255.0;\n'
        '      const CGFloat blue = SkColorGetB(tint) / 255.0;\n'
        '      const CGFloat alpha = ui::GlypheGlassTintAlpha(tint);\n'
        '      CGColorRef new_color =\n'
        '          [NSColor colorWithSRGBRed:red green:green blue:blue alpha:alpha]\n'
        '              .CGColor;\n'
        '      CALayer* tint_layer = glass_view.themeTintOverlay.layer;\n'
        '      CGColorRef old_color = tint_layer.backgroundColor;\n'
        '      if (!old_color || !CGColorEqualToColor(old_color, new_color)) {\n'
        '        if (old_color && CGColorGetAlpha(old_color) > 0.0) {\n'
        '          CABasicAnimation* anim =\n'
        '              [CABasicAnimation animationWithKeyPath:@"backgroundColor"];\n'
        '          anim.fromValue = (__bridge id)old_color;\n'
        '          anim.toValue = (__bridge id)new_color;\n'
        '          anim.duration = 0.20;\n'
        '          anim.timingFunction = [CAMediaTimingFunction\n'
        '              functionWithName:kCAMediaTimingFunctionEaseInEaseOut];\n'
        '          [tint_layer addAnimation:anim forKey:@"blueliumTintFade"];\n'
        '        }\n'
        '        [CATransaction begin];\n'
        '        [CATransaction setDisableActions:YES];\n'
        '        tint_layer.backgroundColor = new_color;\n'
        '        [CATransaction commit];\n'
        '      }\n'
        '      return;\n'
        '    }\n'
        '  }\n\n'
        '  auto* material_view =\n',
    ),
    (
        WIDGET_H,
        '  std::optional<SkColor> last_theme_color_;\n',
        '  std::optional<SkColor> last_theme_color_;\n'
        '  std::optional<bool> last_glass_tint_custom_;\n'
        '  std::optional<SkColor> last_glass_tint_;\n'
        '  std::optional<int> last_glass_transparency_;\n',
    ),
    (
        WIDGET_MM,
        '#include "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n',
        '#include "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n'
        '#include "ui/color/glyphe_prism.h"\n',
    ),
    (
        WIDGET_MM,
        '  [background_view_ removeFromSuperview];\n'
        '  background_view_ = nil;\n'
        '  pref_change_registrar_.Reset();\n'
        '  paint_as_active_subscription_ = {};\n'
        '  browser_view_ = nullptr;\n'
        '  last_color_mode_.reset();\n'
        '  last_theme_color_.reset();\n',
        '  [background_view_ removeFromSuperview];\n'
        '  background_view_ = nil;\n'
        '  pref_change_registrar_.Reset();\n'
        '  paint_as_active_subscription_ = {};\n'
        '  browser_view_ = nullptr;\n'
        '  last_color_mode_.reset();\n'
        '  last_theme_color_.reset();\n'
        '  last_glass_tint_custom_.reset();\n'
        '  last_glass_tint_.reset();\n'
        '  last_glass_transparency_.reset();\n',
    ),
    (
        WIDGET_MM,
        '  if (!is_glass_eligible) {\n'
        '    if (background_view_) {\n'
        '      [background_view_ removeFromSuperview];\n'
        '      background_view_ = nil;\n'
        '    }\n'
        '    last_color_mode_.reset();\n'
        '    last_theme_color_.reset();\n'
        '    return;\n'
        '  }\n\n'
        '  if (!background_view_) {\n'
        '    background_view_ =\n'
        '        helium::CreateNativeFrameMaterialBackgroundView(content_view.bounds);\n'
        '    [content_view addSubview:background_view_\n'
        '                  positioned:NSWindowBelow\n'
        '                  relativeTo:nil];\n'
        '  }\n',
        '  if (!is_glass_eligible) {\n'
        '    if (background_view_) {\n'
        '      [background_view_ removeFromSuperview];\n'
        '      background_view_ = nil;\n'
        '    }\n'
        '    last_color_mode_.reset();\n'
        '    last_theme_color_.reset();\n'
        '    last_glass_tint_custom_.reset();\n'
        '    last_glass_tint_.reset();\n'
        '    last_glass_transparency_.reset();\n'
        '    return;\n'
        '  }\n\n'
        '  if (!background_view_) {\n'
        '    background_view_ =\n'
        '        helium::CreateNativeFrameMaterialBackgroundView(content_view.bounds);\n'
        '    [content_view addSubview:background_view_\n'
        '                  positioned:NSWindowBelow\n'
        '                  relativeTo:nil];\n'
        '  }\n',
    ),
    # Cache complet incluant la teinte et la transparence du verre.
    (
        WIDGET_MM,
        '  if (last_color_mode_ == color_mode && last_theme_color_ == theme_color) {\n'
        '    return;\n'
        '  }\n\n'
        '  last_color_mode_ = color_mode;\n'
        '  last_theme_color_ = theme_color;\n'
        '  helium::UpdateNativeFrameMaterialBackgroundView(background_view_, color_mode,\n'
        '                                                  theme_color);\n'
        '}\n',
        '  // Bluelium : cache complet (thème + réglages du verre) pour éviter de\n'
        '  // réinvalider NSGlassEffectView au focus/défocus ou sans changement.\n'
        '  const bool glass_tint_custom = ui::HasGlypheGlassTint();\n'
        '  const SkColor glass_tint = ui::GlypheGlassTint(theme_color);\n'
        '  const int glass_transparency = ui::GetGlypheGlassTransparency();\n'
        '  if (last_color_mode_ == color_mode && last_theme_color_ == theme_color &&\n'
        '      last_glass_tint_custom_ == glass_tint_custom &&\n'
        '      last_glass_tint_ == glass_tint &&\n'
        '      last_glass_transparency_ == glass_transparency) {\n'
        '    return;\n'
        '  }\n\n'
        '  last_color_mode_ = color_mode;\n'
        '  last_theme_color_ = theme_color;\n'
        '  last_glass_tint_custom_ = glass_tint_custom;\n'
        '  last_glass_tint_ = glass_tint;\n'
        '  last_glass_transparency_ = glass_transparency;\n'
        '  helium::UpdateNativeFrameMaterialBackgroundView(background_view_, color_mode,\n'
        '                                                  theme_color);\n'
        '}\n',
    ),
    # --- Plein écran macOS : désactiver Liquid Glass et la bordure de fenêtre --
    (
        NFM_CC,
        '  // Bluelium : le mode Nuit garde son cadre noir et rouge opaque ;\n'
        '  // avec « Couleur de la page », le verre prend la teinte de la page.\n'
        '  return !ui::IsGlypheRedNight() && profile &&\n'
        '         profile->GetPrefs()->GetBoolean(prefs::kHeliumNativeFrameMaterials);\n',
        '  // Bluelium : pas de verre en plein écran sur macOS ; le mode Nuit garde\n'
        '  // son cadre noir et rouge opaque ; avec « Couleur de la page », le verre\n'
        '  // prend la teinte de la page.\n'
        '  if (browser_view->IsFullscreen()) {\n'
        '    return false;\n'
        '  }\n'
        '  return !ui::IsGlypheRedNight() && profile &&\n'
        '         profile->GetPrefs()->GetBoolean(prefs::kHeliumNativeFrameMaterials);\n',
    ),
    (
        WIDGET_MM,
        'void BrowserNativeWidgetMac::OnWindowFullscreenTransitionStart() {\n'
        '  if (browser_view_) {\n'
        '    browser_view_->FullscreenStateChanging();\n'
        '  }\n'
        '}\n'
        '\n'
        'void BrowserNativeWidgetMac::OnWindowFullscreenTransitionComplete() {\n'
        '  if (browser_view_) {\n'
        '    browser_view_->FullscreenStateChanged();\n'
        '  }\n'
        '}\n',
        'void BrowserNativeWidgetMac::OnWindowFullscreenTransitionStart() {\n'
        '  if (browser_view_) {\n'
        '    browser_view_->FullscreenStateChanging();\n'
        '    // Bluelium : coupe le Liquid Glass dès l’entrée en plein écran.\n'
        '    const std::optional<bool> was_glass = last_is_glass_eligible_;\n'
        '    UpdateBackground();\n'
        '    if (was_glass != last_is_glass_eligible_ && browser_view_->GetWidget()) {\n'
        '      browser_view_->GetWidget()->ThemeChanged();\n'
        '    }\n'
        '  }\n'
        '}\n'
        '\n'
        'void BrowserNativeWidgetMac::OnWindowFullscreenTransitionComplete() {\n'
        '  if (browser_view_) {\n'
        '    browser_view_->FullscreenStateChanged();\n'
        '    // Bluelium : restaure le Liquid Glass à la sortie du plein écran.\n'
        '    const std::optional<bool> was_glass = last_is_glass_eligible_;\n'
        '    UpdateBackground();\n'
        '    if (was_glass != last_is_glass_eligible_ && browser_view_->GetWidget()) {\n'
        '      browser_view_->GetWidget()->ThemeChanged();\n'
        '    }\n'
        '  }\n'
        '}\n',
    ),
    (
        MCV_CC,
        'bool MultiContentsView::ShouldUseRoundedFrame() const {\n'
        '#if BUILDFLAG(IS_MAC)\n'
        '  const bool is_fullscreen =\n'
        '      fullscreen_utils::IsInContentFullscreen(browser_view_->browser());\n'
        '#else\n'
        '  const views::Widget* widget = browser_view_->GetWidget();\n'
        '  const bool is_fullscreen = widget && widget->IsFullscreen();\n'
        '#endif\n'
        '  return browser_view_->GetIsNormalType() && is_rounded_frame_pref_enabled_ &&\n'
        '         !is_fullscreen;\n'
        '}\n',
        'bool MultiContentsView::ShouldUseRoundedFrame() const {\n'
        '  // Bluelium : pas de cadre arrondi ni de bordure de fenêtre en plein\n'
        '  // écran sur macOS (plein écran fenêtre comme plein écran contenu).\n'
        '  const views::Widget* widget = browser_view_->GetWidget();\n'
        '  const bool is_fullscreen =\n'
        '      (widget && widget->IsFullscreen()) ||\n'
        '      fullscreen_utils::IsInContentFullscreen(browser_view_->browser());\n'
        '  return browser_view_->GetIsNormalType() && is_rounded_frame_pref_enabled_ &&\n'
        '         !is_fullscreen;\n'
        '}\n',
    ),
    (
        BV_CC,
        '  if (base::FeatureList::IsEnabled(features::kAsyncFullscreenWindowState)) {\n'
        '    PrepareFullscreen(IsFullscreen());\n'
        '  } else {\n'
        '    ProcessFullscreen(IsFullscreen(), display::kInvalidDisplayId);\n'
        '  }\n'
        '}\n',
        '  if (base::FeatureList::IsEnabled(features::kAsyncFullscreenWindowState)) {\n'
        '    PrepareFullscreen(IsFullscreen());\n'
        '  } else {\n'
        '    ProcessFullscreen(IsFullscreen(), display::kInvalidDisplayId);\n'
        '  }\n'
        '  if (multi_contents_view_) {\n'
        '    multi_contents_view_->OnFullscreenStateChanged();\n'
        '  }\n'
        '}\n',
    ),
    (
        BV_CC,
        '  multi_contents_view_->SetProperty(views::kWidgetForAnchoringKey,\n'
        '                                    widget_for_anchoring);\n'
        '  GetFrameView()->OnFullscreenStateChanged();\n',
        '  multi_contents_view_->SetProperty(views::kWidgetForAnchoringKey,\n'
        '                                    widget_for_anchoring);\n'
        '  multi_contents_view_->OnFullscreenStateChanged();\n'
        '  GetFrameView()->OnFullscreenStateChanged();\n',
    ),
]
