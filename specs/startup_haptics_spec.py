"""Bluelium : animation d'ouverture et retours haptiques (macOS).

Animation d'ouverture (planche « Animations et vibrations ») : à la première
fenêtre de la session seulement, la barre d'onglets et la barre d'outils
arrivent en cascade (fondu + léger glissement), puis la page monte en fondu.
≈ 1 s en tout, clavier et clics actifs tout de suite. Rien si les animations
riches sont coupées (« Réduire les animations »).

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
    'chrome/browser/ui/views/frame/bluelium_startup_animation.h': '''// Bluelium : animation d'ouverture de la première fenêtre.
#ifndef CHROME_BROWSER_UI_VIEWS_FRAME_BLUELIUM_STARTUP_ANIMATION_H_
#define CHROME_BROWSER_UI_VIEWS_FRAME_BLUELIUM_STARTUP_ANIMATION_H_

class BrowserView;

namespace bluelium {

// Joue l'entrée en cascade (onglets, outils, page) pour la première fenêtre
// normale de la session. Ne fait rien ensuite.
void MaybePlayStartupAnimation(BrowserView* browser_view);

}  // namespace bluelium

#endif  // CHROME_BROWSER_UI_VIEWS_FRAME_BLUELIUM_STARTUP_ANIMATION_H_
''',
    'chrome/browser/ui/views/frame/bluelium_startup_animation.cc': '''// Bluelium : animation d'ouverture de la première fenêtre.
#include "chrome/browser/ui/views/frame/bluelium_startup_animation.h"

#include <memory>
#include <utility>
#include <vector>

#include "base/functional/bind.h"
#include "base/functional/callback_helpers.h"
#include "base/memory/raw_ptr.h"
#include "base/time/time.h"
#include "chrome/browser/ui/browser_window/public/browser_window_interface.h"
#include "chrome/browser/ui/views/frame/browser_view.h"
#include "chrome/browser/ui/views/frame/multi_contents_view.h"
#include "chrome/browser/ui/views/frame/tab_strip_region_view.h"
#include "chrome/browser/ui/views/toolbar/toolbar_view.h"
#include "ui/compositor/layer.h"
#include "ui/gfx/animation/animation.h"
#include "ui/gfx/animation/tween.h"
#include "ui/gfx/geometry/transform.h"
#include "ui/views/animation/animation_builder.h"
#include "ui/views/animation/animation_sequence_block.h"
#include "ui/views/view.h"
#include "ui/views/view_tracker.h"

namespace bluelium {

namespace {

bool g_played = false;

struct Entry {
  std::unique_ptr<views::ViewTracker> tracker;
  bool created_layer = false;
};

// Remet chaque vue dans son état normal et retire les calques ajoutés.
void Restore(std::vector<Entry>* entries) {
  for (Entry& entry : *entries) {
    views::View* view = entry.tracker->view();
    if (!view || !view->layer()) {
      continue;
    }
    view->layer()->SetOpacity(1.0f);
    view->layer()->SetTransform(gfx::Transform());
    if (entry.created_layer) {
      view->DestroyLayer();
    }
  }
}

gfx::Transform StartTransform(const views::View* view, float dy, float scale) {
  const float cx = view->width() / 2.0f;
  const float cy = view->height() / 2.0f;
  gfx::Transform transform;
  transform.Translate(0, dy);
  transform.Translate(cx, cy);
  transform.Scale(scale, scale);
  transform.Translate(-cx, -cy);
  return transform;
}

}  // namespace

void MaybePlayStartupAnimation(BrowserView* browser_view) {
  if (g_played || !browser_view || !browser_view->browser() ||
      browser_view->browser()->GetType() !=
          BrowserWindowInterface::TYPE_NORMAL) {
    return;
  }
  g_played = true;
  if (!gfx::Animation::ShouldRenderRichAnimation()) {
    return;
  }

  struct Step {
    raw_ptr<views::View> view;
    base::TimeDelta delay;
    base::TimeDelta duration;
    float dy;
    float scale;
  };
  std::vector<Step> steps;

  // Barre d'onglets.
  if (views::View* tabs = browser_view->tab_strip_view();
      tabs && tabs->GetVisible()) {
    steps.push_back({tabs, base::Milliseconds(120), base::Milliseconds(420),
                     -6.0f, 1.0f});
  }

  // Outils : chaque élément visible, de gauche à droite, 45 ms d'écart.
  if (ToolbarView* toolbar = browser_view->toolbar();
      toolbar && toolbar->GetVisible()) {
    int index = 0;
    for (views::View* child : toolbar->children()) {
      if (!child->GetVisible() || child->bounds().IsEmpty()) {
        continue;
      }
      const bool wide = child->width() > 120;  // champ d'adresse
      steps.push_back({child, base::Milliseconds(180 + 45 * index),
                       base::Milliseconds(wide ? 520 : 420),
                       wide ? 0.0f : -6.0f, wide ? 0.97f : 0.85f});
      ++index;
    }
  }

  // Page, en dernier.
  if (views::View* contents = browser_view->multi_contents_view();
      contents && contents->GetVisible()) {
    steps.push_back({contents, base::Milliseconds(480),
                     base::Milliseconds(620), 12.0f, 0.985f});
  }

  if (steps.empty()) {
    return;
  }

  auto entries = std::make_unique<std::vector<Entry>>();
  for (const Step& step : steps) {
    Entry entry;
    entry.tracker = std::make_unique<views::ViewTracker>(step.view);
    entry.created_layer = !step.view->layer();
    if (entry.created_layer) {
      step.view->SetPaintToLayer();
      step.view->layer()->SetFillsBoundsOpaquely(false);
    }
    step.view->layer()->SetOpacity(0.0f);
    step.view->layer()->SetTransform(
        StartTransform(step.view, step.dy, step.scale));
    entries->push_back(std::move(entry));
  }

  std::vector<Entry>* raw_entries = entries.get();
  auto restore = base::BindOnce(
      [](std::unique_ptr<std::vector<Entry>> owned) { Restore(owned.get()); },
      std::move(entries));
  auto [on_ended, on_aborted] = base::SplitOnceCallback(std::move(restore));

  views::AnimationBuilder builder;
  builder.OnEnded(std::move(on_ended)).OnAborted(std::move(on_aborted));
  // Premier bloc : tout reste masqué jusqu'au départ de la cascade.
  views::AnimationSequenceBlock* block = &builder.Once()
                                              .SetDuration(steps[0].delay)
                                              .SetOpacity(steps[0].view, 0.0f);
  for (size_t i = 0; i < steps.size(); ++i) {
    views::View* view = (*raw_entries)[i].tracker->view();
    if (!view || !view->layer()) {
      continue;
    }
    block = &block->At(steps[i].delay);
    block->SetDuration(steps[i].duration)
        .SetOpacity(view, 1.0f, gfx::Tween::EASE_OUT)
        .SetTransform(view, gfx::Transform(), gfx::Tween::FAST_OUT_SLOW_IN);
  }
}

}  // namespace bluelium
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
    # --- Animation d'ouverture ----------------------------------------------
    (
        'chrome/browser/ui/views/frame/BUILD.gn',
        '    "../helium/zen_mode_controller.cc",\n'
        '    "browser_view.cc",\n',
        '    "../helium/zen_mode_controller.cc",\n'
        '    "bluelium_startup_animation.cc",\n'
        '    "bluelium_startup_animation.h",\n'
        '    "browser_view.cc",\n',
    ),
    (
        'chrome/browser/ui/views/frame/browser_view.cc',
        '  OnWindowDidShow();\n',
        '  OnWindowDidShow();\n'
        '  // Bluelium : entrée en cascade de la première fenêtre.\n'
        '  bluelium::MaybePlayStartupAnimation(this);\n',
    ),
    (
        'chrome/browser/ui/views/frame/browser_view.cc',
        '#include "chrome/browser/ui/views/frame/contents_container_view.h"\n',
        '#include "chrome/browser/ui/views/frame/bluelium_startup_animation.h"\n'
        '#include "chrome/browser/ui/views/frame/contents_container_view.h"\n',
    ),
]
