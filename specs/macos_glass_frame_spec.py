"""Bluelium : cadre en verre natif sur macOS 26+ (Liquid Glass).

Active la fonctionnalité Chromium `kGlassFrame` par défaut (NSGlassEffectView
géré par GlassFrameService et BrowserNativeWidgetMac sur macOS 26+), tout en
désactivant le cadre en verre lorsque le mode Nuit (palette noir et rouge
opaque) est actif.
"""

NEW_FILES = {}

EDITS = [
    (
        'ui/base/ui_base_features.cc',
        'BASE_FEATURE(kGlassFrame, base::FEATURE_DISABLED_BY_DEFAULT);\n',
        'BASE_FEATURE(kGlassFrame, base::FEATURE_ENABLED_BY_DEFAULT);\n',
    ),
    (
        'chrome/browser/ui/views/frame/glass_frame_service.cc',
        '#include "ui/base/ui_base_features.h"\n',
        '#include "ui/base/ui_base_features.h"\n'
        '#include "ui/color/glyphe_red_night.h"\n',
    ),
    (
        'chrome/browser/ui/views/frame/glass_frame_service.cc',
        'bool GlassFrameService::IsBrowserEligibleForGlass(\n'
        '    BrowserWindowInterface* browser) {\n'
        '  // Skip untracked windows (e.g. non-normal windows or background windows\n',
        'bool GlassFrameService::IsBrowserEligibleForGlass(\n'
        '    BrowserWindowInterface* browser) {\n'
        '  // Bluelium : le mode Nuit garde son cadre noir et rouge opaque.\n'
        '  if (ui::IsGlypheRedNight()) {\n'
        '    return false;\n'
        '  }\n'
        '  // Skip untracked windows (e.g. non-normal windows or background windows\n',
    ),
]
