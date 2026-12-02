"""Bluelium : cadre en verre Liquid Glass sur macOS 26+ (NSGlassEffectView).

Helium macOS remplace GlassFrameService par son propre système de matériaux de
cadre natifs (`native_frame_materials_mac.mm`, qui utilise `NSVisualEffectView`).
Cette spec utilise `NSGlassEffectView` (Liquid Glass) dès macOS 26, avec repli
sur `NSVisualEffectView` pour macOS < 26, et supprime la dépendance `//ui/color`
devenue en double dans `BUILD.gn` après `glass_frame_toggle_spec.py`.
La teinte et l'opacité viennent des réglages du verre (`ui/color/glyphe_prism`).
"""

BUILD_GN = 'chrome/browser/ui/views/helium/BUILD.gn'
MAC_MM = 'chrome/browser/ui/views/helium/native_frame_materials_mac.mm'
WIDGET_MM = 'chrome/browser/ui/views/frame/browser_native_widget_mac.mm'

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
        '@end\n\n'
        '@implementation BlueliumLiquidGlassBackgroundView\n\n'
        '@synthesize themeTintOverlay = _themeTintOverlay;\n\n'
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
        '    glass_view.wantsLayer = YES;\n'
        '    glass_view.style = NSGlassEffectViewStyleRegular;\n'
        '    glass_view.tintColor = [NSColor clearColor];\n'
        '    glass_view.themeTintOverlay =\n'
        '        CreateFrameMaterialTintView(glass_view.bounds, [NSColor clearColor]);\n'
        '    [glass_view addSubview:glass_view.themeTintOverlay];\n'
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
        '      const CGFloat red = SkColorGetR(tint) / 255.0;\n'
        '      const CGFloat green = SkColorGetG(tint) / 255.0;\n'
        '      const CGFloat blue = SkColorGetB(tint) / 255.0;\n'
        '      const CGFloat alpha = ui::GlypheGlassTintAlpha(tint);\n'
        '      glass_view.appearance =\n'
        '          [NSAppearance appearanceNamed:is_dark ? NSAppearanceNameVibrantDark\n'
        '                                                : NSAppearanceNameVibrantLight];\n'
        '      CGColorRef new_color =\n'
        '          [NSColor colorWithSRGBRed:red green:green blue:blue alpha:alpha]\n'
        '              .CGColor;\n'
        '      CALayer* tint_layer = glass_view.themeTintOverlay.layer;\n'
        '      CGColorRef old_color = tint_layer.backgroundColor;\n'
        '      if (old_color && CGColorGetAlpha(old_color) > 0.0 &&\n'
        '          !CGColorEqualToColor(old_color, new_color)) {\n'
        '        CABasicAnimation* anim =\n'
        '            [CABasicAnimation animationWithKeyPath:@"backgroundColor"];\n'
        '        anim.fromValue = (__bridge id)old_color;\n'
        '        anim.toValue = (__bridge id)new_color;\n'
        '        anim.duration = 0.20;\n'
        '        anim.timingFunction = [CAMediaTimingFunction\n'
        '            functionWithName:kCAMediaTimingFunctionEaseInEaseOut];\n'
        '        [tint_layer addAnimation:anim forKey:@"blueliumTintFade"];\n'
        '      }\n'
        '      tint_layer.backgroundColor = new_color;\n'
        '      return;\n'
        '    }\n'
        '  }\n\n'
        '  auto* material_view =\n',
    ),
    # Réglages du verre : la fenêtre se repeint même si le thème ne change pas.
    (
        WIDGET_MM,
        '  if (last_color_mode_ == color_mode && last_theme_color_ == theme_color) {\n'
        '    return;\n'
        '  }\n',
        '  // Bluelium : pas de cache ; la teinte et la transparence du verre\n'
        '  // (panneau Personnaliser) changent sans que la couleur du thème change.\n'
        '  // La mise à jour n’anime que si la couleur change vraiment.\n',
    ),
]
