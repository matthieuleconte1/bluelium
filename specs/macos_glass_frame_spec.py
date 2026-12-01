"""Bluelium : cadre en verre Liquid Glass sur macOS 26+ (NSGlassEffectView).

Helium macOS remplace GlassFrameService par son propre système de matériaux de
cadre natifs (`native_frame_materials_mac.mm`, qui utilise `NSVisualEffectView`).
Cette spec utilise `NSGlassEffectView` (Liquid Glass) dès macOS 26, avec repli
sur `NSVisualEffectView` pour macOS < 26, et supprime la dépendance `//ui/color`
devenue en double dans `BUILD.gn` après `glass_frame_toggle_spec.py`.
"""

BUILD_GN = 'chrome/browser/ui/views/helium/BUILD.gn'
MAC_MM = 'chrome/browser/ui/views/helium/native_frame_materials_mac.mm'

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
        '#import <QuartzCore/QuartzCore.h>\n',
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
        '      const bool is_dark = color_mode == ui::ColorProviderKey::ColorMode::kDark;\n'
        '      const CGFloat red = SkColorGetR(theme_color) / 255.0;\n'
        '      const CGFloat green = SkColorGetG(theme_color) / 255.0;\n'
        '      const CGFloat blue = SkColorGetB(theme_color) / 255.0;\n'
        '      const bool is_dark_tint =\n'
        '          (0.299 * red + 0.587 * green + 0.114 * blue) < 0.5;\n'
        '      const CGFloat alpha = is_dark_tint ? 0.52 : 0.42;\n'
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
]
