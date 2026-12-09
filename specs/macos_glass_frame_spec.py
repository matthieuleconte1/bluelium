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
- couche d'occlusion opaque (`layer.opaque = YES`) placée entre le verre et le
  contenu web (retrait de 12 DIP pour préserver les coins arrondis), afin que
  WindowServer n'évalue pas le flou/réfraction Liquid Glass derrière les pages
  web opaques à chaque frame.
"""

BUILD_GN = 'chrome/browser/ui/views/helium/BUILD.gn'
FRAME_BUILD_GN = 'chrome/browser/ui/views/frame/BUILD.gn'
MAC_H = 'chrome/browser/ui/views/helium/native_frame_materials_mac.h'
MAC_MM = 'chrome/browser/ui/views/helium/native_frame_materials_mac.mm'
WIDGET_H = 'chrome/browser/ui/views/frame/browser_native_widget_mac.h'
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
        MAC_H,
        'void UpdateNativeFrameMaterialBackgroundView(\n'
        '    NSView* background_view,\n'
        '    ui::ColorProviderKey::ColorMode color_mode,\n'
        '    SkColor theme_color);\n',
        'void UpdateNativeFrameMaterialBackgroundView(\n'
        '    NSView* background_view,\n'
        '    ui::ColorProviderKey::ColorMode color_mode,\n'
        '    SkColor theme_color);\n\n'
        '// Bluelium : vue opaque sous le contenu web pour que WindowServer\n'
        '// occulte Liquid Glass derrière la page.\n'
        'NSView* CreateNativeFrameMaterialOcclusionView(NSRect frame);\n'
        'void UpdateNativeFrameMaterialOcclusionView(NSView* occlusion_view,\n'
        '                                            NSRect frame,\n'
        '                                            bool visible,\n'
        '                                            SkColor opaque_color);\n',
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
        '// Bluelium : vue opaque sous le contenu web (laisse passer les clics).\n'
        '@interface BlueliumGlassOcclusionView : NSView\n'
        '@end\n\n'
        '@implementation BlueliumGlassOcclusionView\n'
        '- (NSView*)hitTest:(NSPoint)point {\n'
        '  return nil;\n'
        '}\n'
        '@end\n\n'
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
        MAC_MM,
        '  material_view.themeTintOverlay.layer.backgroundColor =\n'
        '      GetFrameMaterialThemeTintOverlayColor(theme_color, is_dark).CGColor;\n'
        '}\n\n'
        '}  // namespace helium\n',
        '  material_view.themeTintOverlay.layer.backgroundColor =\n'
        '      GetFrameMaterialThemeTintOverlayColor(theme_color, is_dark).CGColor;\n'
        '}\n\n'
        'NSView* CreateNativeFrameMaterialOcclusionView(NSRect frame) {\n'
        '  BlueliumGlassOcclusionView* view =\n'
        '      [[BlueliumGlassOcclusionView alloc] initWithFrame:frame];\n'
        '  view.wantsLayer = YES;\n'
        '  view.layer.opaque = YES;\n'
        '  view.hidden = YES;\n'
        '  return view;\n'
        '}\n\n'
        'void UpdateNativeFrameMaterialOcclusionView(NSView* occlusion_view,\n'
        '                                            NSRect frame,\n'
        '                                            bool visible,\n'
        '                                            SkColor opaque_color) {\n'
        '  if (!occlusion_view) {\n'
        '    return;\n'
        '  }\n'
        '  [CATransaction begin];\n'
        '  [CATransaction setDisableActions:YES];\n'
        '  if (occlusion_view.hidden != !visible) {\n'
        '    occlusion_view.hidden = !visible;\n'
        '  }\n'
        '  if (visible) {\n'
        '    if (!NSEqualRects(occlusion_view.frame, frame)) {\n'
        '      occlusion_view.frame = frame;\n'
        '    }\n'
        '    const CGFloat red = SkColorGetR(opaque_color) / 255.0;\n'
        '    const CGFloat green = SkColorGetG(opaque_color) / 255.0;\n'
        '    const CGFloat blue = SkColorGetB(opaque_color) / 255.0;\n'
        '    CGColorRef new_color =\n'
        '        [NSColor colorWithSRGBRed:red green:green blue:blue alpha:1.0]\n'
        '            .CGColor;\n'
        '    CALayer* layer = occlusion_view.layer;\n'
        '    if (layer &&\n'
        '        (!layer.backgroundColor ||\n'
        '         !CGColorEqualToColor(layer.backgroundColor, new_color))) {\n'
        '      layer.opaque = YES;\n'
        '      layer.backgroundColor = new_color;\n'
        '    }\n'
        '  }\n'
        '  [CATransaction commit];\n'
        '}\n\n'
        '}  // namespace helium\n',
    ),
    # --- BrowserNativeWidgetMac : cache complet + occlusion opaque -----------
    (
        WIDGET_H,
        '#include "base/memory/raw_ptr.h"\n',
        '#include "base/memory/raw_ptr.h"\n'
        '#include "base/scoped_observation.h"\n'
        '#include "ui/views/view_observer.h"\n',
    ),
    (
        WIDGET_H,
        'class BrowserNativeWidgetMac : public views::NativeWidgetMac,\n'
        '                               public BrowserNativeWidget,\n'
        '                               public CommandObserver {\n',
        'class BrowserNativeWidgetMac : public views::NativeWidgetMac,\n'
        '                               public BrowserNativeWidget,\n'
        '                               public CommandObserver,\n'
        '                               public views::ViewObserver {\n',
    ),
    (
        WIDGET_H,
        '  void OnWidgetActivationChanged(views::Widget* widget, bool active) override;\n',
        '  void OnWidgetActivationChanged(views::Widget* widget, bool active) override;\n'
        '  void OnWidgetBoundsChanged(views::Widget* widget,\n'
        '                             const gfx::Rect& new_bounds) override;\n\n'
        '  // Overridden from views::ViewObserver:\n'
        '  void OnViewBoundsChanged(views::View* observed_view) override;\n'
        '  void OnViewIsDeleting(views::View* observed_view) override;\n',
    ),
    (
        WIDGET_H,
        '  void UpdateBackgroundColor();\n',
        '  void UpdateBackgroundColor();\n'
        '  void UpdateGlassOcclusion();\n',
    ),
    (
        WIDGET_H,
        '  NSView* __strong background_view_;\n',
        '  NSView* __strong background_view_;\n'
        '  NSView* __strong glass_occlusion_view_;\n',
    ),
    (
        WIDGET_H,
        '  std::optional<SkColor> last_theme_color_;\n',
        '  std::optional<SkColor> last_theme_color_;\n'
        '  std::optional<bool> last_glass_tint_custom_;\n'
        '  std::optional<SkColor> last_glass_tint_;\n'
        '  std::optional<int> last_glass_transparency_;\n'
        '  base::ScopedObservation<views::View, views::ViewObserver>\n'
        '      contents_observation_{this};\n',
    ),
    (
        WIDGET_MM,
        '#include "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n',
        '#include "chrome/browser/ui/views/helium/native_frame_materials_mac.h"\n'
        '#include "ui/color/color_id.h"\n'
        '#include "ui/color/glyphe_prism.h"\n'
        '#include "ui/gfx/geometry/rect_f.h"\n',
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
        '  contents_observation_.Reset();\n'
        '  [glass_occlusion_view_ removeFromSuperview];\n'
        '  glass_occlusion_view_ = nil;\n'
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
        '  paint_as_active_subscription_ =\n'
        '      GetWidget()->RegisterPaintAsActiveChangedCallback(\n'
        '          base::BindRepeating(&BrowserNativeWidgetMac::UpdateBackgroundColor,\n'
        '                              base::Unretained(this)));\n'
        '  UpdateBackground();\n',
        '  if (browser_view_) {\n'
        '    if (views::View* contents = browser_view_->contents_container()) {\n'
        '      contents_observation_.Observe(contents);\n'
        '    }\n'
        '  }\n'
        '  paint_as_active_subscription_ =\n'
        '      GetWidget()->RegisterPaintAsActiveChangedCallback(\n'
        '          base::BindRepeating(&BrowserNativeWidgetMac::UpdateBackgroundColor,\n'
        '                              base::Unretained(this)));\n'
        '  UpdateBackground();\n',
    ),
    (
        WIDGET_MM,
        'void BrowserNativeWidgetMac::OnWidgetActivationChanged(views::Widget* widget,\n'
        '                                                       bool active) {\n'
        '  UpdateBackground();\n'
        '}\n',
        'void BrowserNativeWidgetMac::OnWidgetActivationChanged(views::Widget* widget,\n'
        '                                                       bool active) {\n'
        '  UpdateBackground();\n'
        '}\n\n'
        'void BrowserNativeWidgetMac::OnWidgetBoundsChanged(\n'
        '    views::Widget* widget,\n'
        '    const gfx::Rect& new_bounds) {\n'
        '  UpdateGlassOcclusion();\n'
        '}\n\n'
        'void BrowserNativeWidgetMac::OnViewBoundsChanged(views::View* observed_view) {\n'
        '  UpdateGlassOcclusion();\n'
        '}\n\n'
        'void BrowserNativeWidgetMac::OnViewIsDeleting(views::View* observed_view) {\n'
        '  contents_observation_.Reset();\n'
        '}\n',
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
        '    if (glass_occlusion_view_) {\n'
        '      [glass_occlusion_view_ removeFromSuperview];\n'
        '      glass_occlusion_view_ = nil;\n'
        '    }\n'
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
        '  }\n'
        '  if (!glass_occlusion_view_) {\n'
        '    glass_occlusion_view_ =\n'
        '        helium::CreateNativeFrameMaterialOcclusionView(NSZeroRect);\n'
        '    [content_view addSubview:glass_occlusion_view_\n'
        '                  positioned:NSWindowAbove\n'
        '                  relativeTo:background_view_];\n'
        '  }\n'
        '  UpdateGlassOcclusion();\n',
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
        '  UpdateGlassOcclusion();\n'
        '}\n\n'
        'void BrowserNativeWidgetMac::UpdateGlassOcclusion() {\n'
        '  if (!glass_occlusion_view_ || !browser_view_ || !GetNSWindowHost()) {\n'
        '    return;\n'
        '  }\n'
        '  NSWindow* const ns_window = GetNSWindowHost()->GetInProcessNSWindow();\n'
        '  NSView* const content_view = ns_window ? [ns_window contentView] : nil;\n'
        '  views::Widget* const widget = GetWidget();\n'
        '  views::View* const contents = browser_view_->contents_container();\n'
        '  views::View* const root_view = widget ? widget->GetRootView() : nullptr;\n'
        '  if (!content_view || !widget || !contents || !root_view ||\n'
        '      !contents->GetVisible() ||\n'
        '      browser_view_->GetAllVisibleContentsWebViews().size() != 1) {\n'
        '    helium::UpdateNativeFrameMaterialOcclusionView(\n'
        '        glass_occlusion_view_, NSZeroRect, false, SK_ColorBLACK);\n'
        '    return;\n'
        '  }\n'
        '  gfx::RectF rect(contents->GetLocalBounds());\n'
        '  views::View::ConvertRectToTarget(contents, root_view, &rect);\n'
        '  // Retrait de 12 DIP : préserve intégralement les coins arrondis en verre.\n'
        '  rect.Inset(12.f);\n'
        '  if (rect.IsEmpty()) {\n'
        '    helium::UpdateNativeFrameMaterialOcclusionView(\n'
        '        glass_occlusion_view_, NSZeroRect, false, SK_ColorBLACK);\n'
        '    return;\n'
        '  }\n'
        '  const CGFloat content_height = NSHeight(content_view.bounds);\n'
        '  const CGFloat y = [content_view isFlipped]\n'
        '                        ? rect.y()\n'
        '                        : content_height - rect.bottom();\n'
        '  const NSRect ns_rect = NSMakeRect(rect.x(), y, rect.width(), rect.height());\n'
        '  const auto* colors = widget->GetColorProvider();\n'
        '  const SkColor bg =\n'
        '      colors ? SkColorSetA(colors->GetColor(ui::kColorSysBase), SK_AlphaOPAQUE)\n'
        '             : SK_ColorBLACK;\n'
        '  helium::UpdateNativeFrameMaterialOcclusionView(\n'
        '      glass_occlusion_view_, ns_rect, true, bg);\n'
        '}\n',
    ),
]
