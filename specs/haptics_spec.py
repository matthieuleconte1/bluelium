"""Bluelium : retours haptiques (macOS).

Retours haptiques : un léger « tic » du trackpad Force Touch (macOS, doigt
posé) quand on bascule un interrupteur, quand ⌘Q confirme la fermeture
(maintenu ou double appui) et quand on choisit une IA dans le sous-menu. Ne fait
rien sur les autres systèmes ni avec une souris.
"""

NEW_FILES = {
    'ui/views/bluelium_haptics.h': '''// Bluelium : retours haptiques du trackpad Force Touch (macOS).
#ifndef UI_VIEWS_BLUELIUM_HAPTICS_H_
#define UI_VIEWS_BLUELIUM_HAPTICS_H_

#include "ui/views/views_export.h"

namespace views {

enum class BlueliumHapticKind {
  kGeneric,      // Une action est validée (interrupteur, choix).
  kAlignment,    // Quelque chose se cale (seuil, aimantation).
  kLevelChange,  // Un seuil important est franchi (⌘Q confirmé).
};

// Joue un retour haptique bref. Sans effet hors macOS, sans trackpad Force
// Touch ou quand le doigt n'est pas posé.
VIEWS_EXPORT void BlueliumHaptic(BlueliumHapticKind kind);

}  // namespace views

#endif  // UI_VIEWS_BLUELIUM_HAPTICS_H_
''',
    'ui/views/bluelium_haptics.cc': '''// Bluelium : retours haptiques, version sans effet hors macOS.
#include "ui/views/bluelium_haptics.h"

#include "build/build_config.h"

namespace views {

#if !BUILDFLAG(IS_MAC)
void BlueliumHaptic(BlueliumHapticKind kind) {}
#endif

}  // namespace views
''',
    'ui/views/bluelium_haptics_mac.mm': '''// Bluelium : retours haptiques du trackpad Force Touch.
#include "ui/views/bluelium_haptics.h"

#import <AppKit/AppKit.h>

namespace views {

void BlueliumHaptic(BlueliumHapticKind kind) {
  NSHapticFeedbackPattern pattern = NSHapticFeedbackPatternGeneric;
  switch (kind) {
    case BlueliumHapticKind::kGeneric:
      break;
    case BlueliumHapticKind::kAlignment:
      pattern = NSHapticFeedbackPatternAlignment;
      break;
    case BlueliumHapticKind::kLevelChange:
      pattern = NSHapticFeedbackPatternLevelChange;
      break;
  }
  [NSHapticFeedbackManager.defaultPerformer
      performFeedbackPattern:pattern
             performanceTime:NSHapticFeedbackPerformanceTimeNow];
}

}  // namespace views
''',
}

EDITS = [
    # --- Utilitaire haptique (ui/views) -------------------------------------
    (
        'ui/views/BUILD.gn',
        '    "layout/helium_metrics.h",\n',
        '    "layout/helium_metrics.h",\n'
        '    "bluelium_haptics.h",\n',
    ),
    (
        'ui/views/BUILD.gn',
        '    "layout/helium_metrics.cc",\n',
        '    "layout/helium_metrics.cc",\n'
        '    "bluelium_haptics.cc",\n',
    ),
    (
        'ui/views/BUILD.gn',
        '      "cocoa/drag_drop_client_mac.mm",\n',
        '      "cocoa/drag_drop_client_mac.mm",\n'
        '      "bluelium_haptics_mac.mm",\n',
    ),
    # Interrupteurs : tic à la bascule.
    (
        'ui/views/controls/button/toggle_button.cc',
        '  Button::NotifyClick(event);\n',
        '  Button::NotifyClick(event);\n'
        '  BlueliumHaptic(BlueliumHapticKind::kGeneric);  // Bluelium\n',
    ),
    (
        'ui/views/controls/button/toggle_button.cc',
        '#include "ui/views/animation/ink_drop.h"\n',
        '#include "ui/views/animation/ink_drop.h"\n'
        '#include "ui/views/bluelium_haptics.h"\n',
    ),
    # ⌘Q confirmé : maintenu jusqu'au bout ou double appui.
    (
        'chrome/browser/ui/cocoa/confirm_quit_panel_controller.mm',
        '    [self hideAllWindowsWithDuration:0];\n',
        '    views::BlueliumHaptic(views::BlueliumHapticKind::kLevelChange);\n'
        '    [self hideAllWindowsWithDuration:0];\n',
    ),
    (
        'chrome/browser/ui/cocoa/confirm_quit_panel_controller.mm',
        '        willQuit = YES;\n',
        '        willQuit = YES;\n'
        '        views::BlueliumHaptic(  // Bluelium\n'
        '            views::BlueliumHapticKind::kLevelChange);\n',
    ),
    (
        'chrome/browser/ui/cocoa/confirm_quit_panel_controller.mm',
        '#include "ui/gfx/native_ui_types.h"\n',
        '#include "ui/gfx/native_ui_types.h"\n'
        '#include "ui/views/bluelium_haptics.h"\n',
    ),
]
