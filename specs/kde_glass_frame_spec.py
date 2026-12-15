"""Bluelium : cadre en verre flouté Wayland sous KDE Plasma (Linux).

- Protocole Wayland standard `ext_background_effect_manager_v1` (KDE Plasma
  6.6+ / 6.8+) avec repli sur `org_kde_kwin_blur_manager` (Plasma < 6.6).
- Région de flou découpée sur la géométrie visible de la fenêtre (sans les
  marges d'ombre CSD) avec coins arrondis de 10 DIP en mode fenêtré.
- Active `PlatformSupportsNativeFrameMaterials` sous Linux (déjà gardé par
  `HeliumNativeFrameAvailable()` = KDE Wayland, l'interrupteur « Cadre en
  verre » et `!IsGlypheRedNight()`) pour que les sous-vues (`ThemedBackground`,
  `MultiContentsBackgroundView`, `CustomCornersBackground`, `BrowserView`,
  `CaptionButtonPlaceholderContainer`) ne repeignent pas de fond par-dessus.
- `BrowserFrameViewLinux` (et `OpaqueBrowserFrameView` en maximisé) peint un
  unique fond translucide uniforme (`kColorToolbar`, `SkBlendMode::kSrc`) sur
  toute la fenêtre : plus de double-alpha, plus de rectangle clair derrière
  les boutons de fenêtre, plus de glitch au changement de focus.
"""

BLUR_H = '''// Copyright 2026 The Chromium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef UI_OZONE_PLATFORM_WAYLAND_HOST_ORG_KDE_KWIN_BLUR_H_
#define UI_OZONE_PLATFORM_WAYLAND_HOST_ORG_KDE_KWIN_BLUR_H_

#include <cstdint>
#include <memory>
#include <string>

#include "base/memory/raw_ptr.h"
#include "ui/ozone/platform/wayland/common/wayland_object.h"

namespace ui {

class ExtBackgroundEffectSurfaceV1 {
 public:
  explicit ExtBackgroundEffectSurfaceV1(
      ext_background_effect_surface_v1* surface);
  ExtBackgroundEffectSurfaceV1(const ExtBackgroundEffectSurfaceV1&) = delete;
  ExtBackgroundEffectSurfaceV1& operator=(const ExtBackgroundEffectSurfaceV1&) =
      delete;
  ~ExtBackgroundEffectSurfaceV1();

  void SetBlurRegion(wl_region* region);

 private:
  wl::Object<ext_background_effect_surface_v1> surface_;
};

// Wraps the standard ext_background_effect_manager_v1 Wayland global
// (supported by KWin 6.6+ / 6.8+ and modern Wayland compositors).
class ExtBackgroundEffectManagerV1
    : public wl::GlobalObjectRegistrar<ExtBackgroundEffectManagerV1> {
 public:
  static constexpr const char kInterfaceName[] =
      "ext_background_effect_manager_v1";

  static void Instantiate(WaylandConnection* connection,
                          wl_registry* registry,
                          uint32_t name,
                          const std::string& interface,
                          uint32_t version);

  ExtBackgroundEffectManagerV1(ext_background_effect_manager_v1* manager,
                               WaylandConnection* connection);
  ExtBackgroundEffectManagerV1(const ExtBackgroundEffectManagerV1&) = delete;
  ExtBackgroundEffectManagerV1& operator=(const ExtBackgroundEffectManagerV1&) =
      delete;
  ~ExtBackgroundEffectManagerV1();

  bool supports_blur() const { return supports_blur_; }
  std::unique_ptr<ExtBackgroundEffectSurfaceV1> Create(wl_surface* surface);

 private:
  static void OnCapabilities(void* data,
                             ext_background_effect_manager_v1* manager,
                             uint32_t capabilities);

  wl::Object<ext_background_effect_manager_v1> manager_;
  const raw_ptr<WaylandConnection> connection_;
  bool supports_blur_ = true;
};

class OrgKdeKwinBlur {
 public:
  explicit OrgKdeKwinBlur(org_kde_kwin_blur* blur);
  OrgKdeKwinBlur(const OrgKdeKwinBlur&) = delete;
  OrgKdeKwinBlur& operator=(const OrgKdeKwinBlur&) = delete;
  ~OrgKdeKwinBlur();

  void SetRegion(wl_region* region);
  void Commit();

 private:
  wl::Object<org_kde_kwin_blur> blur_;
};

// Wraps the legacy KDE Wayland blur manager, which is provided via
// org_kde_kwin_blur_manager interface (Plasma < 6.6).
class OrgKdeKwinBlurManager
    : public wl::GlobalObjectRegistrar<OrgKdeKwinBlurManager> {
 public:
  static constexpr const char kInterfaceName[] = "org_kde_kwin_blur_manager";

  static void Instantiate(WaylandConnection* connection,
                          wl_registry* registry,
                          uint32_t name,
                          const std::string& interface,
                          uint32_t version);

  OrgKdeKwinBlurManager(org_kde_kwin_blur_manager* manager,
                        WaylandConnection* connection);
  OrgKdeKwinBlurManager(const OrgKdeKwinBlurManager&) = delete;
  OrgKdeKwinBlurManager& operator=(const OrgKdeKwinBlurManager&) = delete;
  ~OrgKdeKwinBlurManager();

  std::unique_ptr<OrgKdeKwinBlur> Create(wl_surface* surface);
  void Unset(wl_surface* surface);

 private:
  wl::Object<org_kde_kwin_blur_manager> manager_;

  const raw_ptr<WaylandConnection> connection_;
};

}  // namespace ui

#endif  // UI_OZONE_PLATFORM_WAYLAND_HOST_ORG_KDE_KWIN_BLUR_H_
'''

BLUR_CC = '''// Copyright 2026 The Chromium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "ui/ozone/platform/wayland/host/org_kde_kwin_blur.h"

#include <blur-client-protocol.h>
#include <ext-background-effect-v1-client-protocol.h>

#include "base/logging.h"
#include "ui/ozone/platform/wayland/host/wayland_connection.h"

namespace ui {

namespace {
constexpr uint32_t kVersion = 1;
}  // namespace

// static
constexpr char ExtBackgroundEffectManagerV1::kInterfaceName[];

// static
void ExtBackgroundEffectManagerV1::Instantiate(WaylandConnection* connection,
                                               wl_registry* registry,
                                               uint32_t name,
                                               const std::string& interface,
                                               uint32_t version) {
  CHECK_EQ(interface, kInterfaceName) << "Expected \\"" << kInterfaceName
                                      << "\\" but got \\"" << interface << "\\"";

  if (connection->ext_background_effect_manager_v1_ ||
      !wl::CanBind(interface, version, kVersion, kVersion)) {
    return;
  }

  auto manager =
      wl::Bind<ext_background_effect_manager_v1>(registry, name, kVersion);
  if (!manager) {
    LOG(ERROR) << "Failed to bind to ext_background_effect_manager_v1 global";
    return;
  }
  connection->ext_background_effect_manager_v1_ =
      std::make_unique<ExtBackgroundEffectManagerV1>(manager.release(),
                                                     connection);
}

ExtBackgroundEffectManagerV1::ExtBackgroundEffectManagerV1(
    ext_background_effect_manager_v1* manager,
    WaylandConnection* connection)
    : manager_(manager), connection_(connection) {
  static constexpr ext_background_effect_manager_v1_listener kListener = {
      .capabilities = &OnCapabilities,
  };
  ext_background_effect_manager_v1_add_listener(manager_.get(), &kListener,
                                                this);
}

ExtBackgroundEffectManagerV1::~ExtBackgroundEffectManagerV1() = default;

// static
void ExtBackgroundEffectManagerV1::OnCapabilities(
    void* data,
    ext_background_effect_manager_v1* manager,
    uint32_t capabilities) {
  auto* self = static_cast<ExtBackgroundEffectManagerV1*>(data);
  self->supports_blur_ =
      (capabilities & EXT_BACKGROUND_EFFECT_MANAGER_V1_CAPABILITY_BLUR) != 0;
}

std::unique_ptr<ExtBackgroundEffectSurfaceV1>
ExtBackgroundEffectManagerV1::Create(wl_surface* surface) {
  if (!supports_blur_) {
    return nullptr;
  }
  return std::make_unique<ExtBackgroundEffectSurfaceV1>(
      ext_background_effect_manager_v1_get_background_effect(manager_.get(),
                                                             surface));
}

ExtBackgroundEffectSurfaceV1::ExtBackgroundEffectSurfaceV1(
    ext_background_effect_surface_v1* surface)
    : surface_(surface) {}

ExtBackgroundEffectSurfaceV1::~ExtBackgroundEffectSurfaceV1() = default;

void ExtBackgroundEffectSurfaceV1::SetBlurRegion(wl_region* region) {
  ext_background_effect_surface_v1_set_blur_region(surface_.get(), region);
}

// static
constexpr char OrgKdeKwinBlurManager::kInterfaceName[];

// static
void OrgKdeKwinBlurManager::Instantiate(WaylandConnection* connection,
                                        wl_registry* registry,
                                        uint32_t name,
                                        const std::string& interface,
                                        uint32_t version) {
  CHECK_EQ(interface, kInterfaceName) << "Expected \\"" << kInterfaceName
                                      << "\\" but got \\"" << interface << "\\"";

  if (connection->org_kde_kwin_blur_manager_ ||
      !wl::CanBind(interface, version, kVersion, kVersion)) {
    return;
  }

  auto manager = wl::Bind<org_kde_kwin_blur_manager>(registry, name, kVersion);
  if (!manager) {
    LOG(ERROR) << "Failed to bind to org_kde_kwin_blur_manager global";
    return;
  }
  connection->org_kde_kwin_blur_manager_ =
      std::make_unique<OrgKdeKwinBlurManager>(manager.release(), connection);
}

OrgKdeKwinBlurManager::OrgKdeKwinBlurManager(org_kde_kwin_blur_manager* manager,
                                             WaylandConnection* connection)
    : manager_(manager), connection_(connection) {}

OrgKdeKwinBlurManager::~OrgKdeKwinBlurManager() = default;

std::unique_ptr<OrgKdeKwinBlur> OrgKdeKwinBlurManager::Create(
    wl_surface* surface) {
  return std::make_unique<OrgKdeKwinBlur>(
      org_kde_kwin_blur_manager_create(manager_.get(), surface));
}

void OrgKdeKwinBlurManager::Unset(wl_surface* surface) {
  org_kde_kwin_blur_manager_unset(manager_.get(), surface);
}

OrgKdeKwinBlur::OrgKdeKwinBlur(org_kde_kwin_blur* blur) : blur_(blur) {}

OrgKdeKwinBlur::~OrgKdeKwinBlur() = default;

void OrgKdeKwinBlur::SetRegion(wl_region* region) {
  org_kde_kwin_blur_set_region(blur_.get(), region);
}

void OrgKdeKwinBlur::Commit() {
  org_kde_kwin_blur_commit(blur_.get());
}

}  // namespace ui
'''

NEW_FILES = {
    'ui/ozone/platform/wayland/host/org_kde_kwin_blur.h': BLUR_H,
    'ui/ozone/platform/wayland/host/org_kde_kwin_blur.cc': BLUR_CC,
}

WAYLAND_OBJECT_H = 'ui/ozone/platform/wayland/common/wayland_object.h'
WAYLAND_OBJECT_CC = 'ui/ozone/platform/wayland/common/wayland_object.cc'
WAYLAND_CONN_H = 'ui/ozone/platform/wayland/host/wayland_connection.h'
WAYLAND_CONN_CC = 'ui/ozone/platform/wayland/host/wayland_connection.cc'
WAYLAND_TOP_H = 'ui/ozone/platform/wayland/host/wayland_toplevel_window.h'
WAYLAND_TOP_CC = 'ui/ozone/platform/wayland/host/wayland_toplevel_window.cc'
FRAME_BUILD_GN = 'chrome/browser/ui/views/frame/BUILD.gn'
FRAME_LINUX_CC = 'chrome/browser/ui/views/frame/browser_frame_view_linux.cc'
OPAQUE_FRAME_CC = 'chrome/browser/ui/views/frame/opaque_browser_frame_view.cc'
DESKTOP_HOST_CC = (
    'chrome/browser/ui/views/frame/browser_desktop_window_tree_host_linux.cc'
)
BROWSER_WIDGET_CC = 'chrome/browser/ui/views/frame/browser_widget.cc'
NFM_CC = 'chrome/browser/ui/views/helium/native_frame_materials.cc'

EDITS = [
    # --- Protocoles Wayland : ext_background_effect_v1 (déjà dans BUILD.gn)
    #     + org_kde_kwin_blur (repli Plasma < 6.6) ----------------------------
    (
        'third_party/wayland-protocols/BUILD.gn',
        'wayland_protocol("org_kde_kwin_appmenu") {\n',
        'wayland_protocol("org_kde_kwin_blur") {\n'
        '  sources = [ "kde/src/src/protocols/blur.xml" ]\n'
        '}\n\n'
        'wayland_protocol("org_kde_kwin_appmenu") {\n',
    ),
    (
        'ui/ozone/platform/wayland/BUILD.gn',
        '    "host/org_kde_kwin_appmenu.cc",\n'
        '    "host/org_kde_kwin_appmenu.h",\n',
        '    "host/org_kde_kwin_appmenu.cc",\n'
        '    "host/org_kde_kwin_appmenu.h",\n'
        '    "host/org_kde_kwin_blur.cc",\n'
        '    "host/org_kde_kwin_blur.h",\n',
    ),
    (
        'ui/ozone/platform/wayland/BUILD.gn',
        # Chromium 159 : la cible de test liste aussi appmenu ; on ancre sur
        # la ligne suivante de la cible principale.
        '    "//third_party/wayland-protocols:org_kde_kwin_appmenu",\n'
        '    "//third_party/wayland-protocols:org_kde_kwin_idle",\n',
        '    "//third_party/wayland-protocols:ext_background_effect_protocol",\n'
        '    "//third_party/wayland-protocols:org_kde_kwin_appmenu",\n'
        '    "//third_party/wayland-protocols:org_kde_kwin_blur",\n'
        '    "//third_party/wayland-protocols:org_kde_kwin_idle",\n',
    ),
    (
        WAYLAND_OBJECT_H,
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n',
        'DECLARE_WAYLAND_OBJECT_TRAITS(ext_background_effect_manager_v1)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(ext_background_effect_surface_v1)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_blur)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_blur_manager)\n',
    ),
    (
        WAYLAND_OBJECT_CC,
        '#include <appmenu-client-protocol.h>\n',
        '#include <appmenu-client-protocol.h>\n'
        '#include <blur-client-protocol.h>\n'
        '#include <ext-background-effect-v1-client-protocol.h>\n',
    ),
    (
        WAYLAND_OBJECT_CC,
        'void delete_appmenu(org_kde_kwin_appmenu* appmenu) {\n'
        '  org_kde_kwin_appmenu_release(appmenu);\n'
        '}\n',
        'void delete_appmenu(org_kde_kwin_appmenu* appmenu) {\n'
        '  org_kde_kwin_appmenu_release(appmenu);\n'
        '}\n\n'
        'void delete_blur(org_kde_kwin_blur* blur) {\n'
        '  org_kde_kwin_blur_release(blur);\n'
        '}\n',
    ),
    (
        WAYLAND_OBJECT_CC,
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS_WITH_DELETER(org_kde_kwin_appmenu,\n'
        '                                             delete_appmenu)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n',
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS(ext_background_effect_manager_v1)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS(ext_background_effect_surface_v1)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS_WITH_DELETER(org_kde_kwin_appmenu,\n'
        '                                             delete_appmenu)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS_WITH_DELETER(org_kde_kwin_blur,\n'
        '                                             delete_blur)\n'
        'IMPLEMENT_WAYLAND_OBJECT_TRAITS(org_kde_kwin_blur_manager)\n',
    ),
    # --- WaylandConnection ---------------------------------------------------
    (
        WAYLAND_CONN_H,
        '  OrgKdeKwinAppmenuManager* org_kde_kwin_appmenu_manager() const {\n'
        '    return org_kde_kwin_appmenu_manager_.get();\n'
        '  }\n',
        '  OrgKdeKwinAppmenuManager* org_kde_kwin_appmenu_manager() const {\n'
        '    return org_kde_kwin_appmenu_manager_.get();\n'
        '  }\n\n'
        '  class ExtBackgroundEffectManagerV1* ext_background_effect_manager_v1()\n'
        '      const {\n'
        '    return ext_background_effect_manager_v1_.get();\n'
        '  }\n\n'
        '  class OrgKdeKwinBlurManager* org_kde_kwin_blur_manager() const {\n'
        '    return org_kde_kwin_blur_manager_.get();\n'
        '  }\n',
    ),
    (
        WAYLAND_CONN_H,
        '  std::unique_ptr<OrgKdeKwinAppmenuManager> org_kde_kwin_appmenu_manager_;\n',
        '  std::unique_ptr<OrgKdeKwinAppmenuManager> org_kde_kwin_appmenu_manager_;\n'
        '  friend class ExtBackgroundEffectManagerV1;\n'
        '  std::unique_ptr<ExtBackgroundEffectManagerV1>\n'
        '      ext_background_effect_manager_v1_;\n'
        '  friend class OrgKdeKwinBlurManager;\n'
        '  std::unique_ptr<OrgKdeKwinBlurManager> org_kde_kwin_blur_manager_;\n',
    ),
    (
        WAYLAND_CONN_CC,
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n',
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n'
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_blur.h"\n',
    ),
    (
        WAYLAND_CONN_CC,
        '  RegisterGlobalObjectFactory(OrgKdeKwinAppmenuManager::kInterfaceName,\n'
        '                              &OrgKdeKwinAppmenuManager::Instantiate);\n',
        '  RegisterGlobalObjectFactory(OrgKdeKwinAppmenuManager::kInterfaceName,\n'
        '                              &OrgKdeKwinAppmenuManager::Instantiate);\n'
        '  RegisterGlobalObjectFactory(\n'
        '      ExtBackgroundEffectManagerV1::kInterfaceName,\n'
        '      &ExtBackgroundEffectManagerV1::Instantiate);\n'
        '  RegisterGlobalObjectFactory(OrgKdeKwinBlurManager::kInterfaceName,\n'
        '                              &OrgKdeKwinBlurManager::Instantiate);\n',
    ),
    # --- WaylandToplevelWindow -----------------------------------------------
    (
        WAYLAND_TOP_H,
        '  std::unique_ptr<OrgKdeKwinAppmenu> appmenu_;\n',
        '  void UpdateBackgroundBlur();\n\n'
        '  std::unique_ptr<OrgKdeKwinAppmenu> appmenu_;\n'
        '  std::unique_ptr<class ExtBackgroundEffectSurfaceV1>\n'
        '      background_effect_;\n'
        '  std::unique_ptr<class OrgKdeKwinBlur> blur_;\n'
        '  gfx::Rect last_window_geometry_dip_;\n',
    ),
    (
        WAYLAND_TOP_CC,
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n',
        '#include <algorithm>\n'
        '#include <cmath>\n\n'
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n'
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_blur.h"\n',
    ),
    (
        WAYLAND_TOP_CC,
        '  toplevel_session_.reset();\n'
        '  appmenu_.reset();\n',
        '  toplevel_session_.reset();\n'
        '  appmenu_.reset();\n'
        '  background_effect_.reset();\n'
        '  blur_.reset();\n',
    ),
    (
        WAYLAND_TOP_CC,
        'void WaylandToplevelWindow::SetOpaqueRegion(\n'
        '    std::optional<std::vector<gfx::Rect>> region_px) {\n'
        '  opaque_region_px_ = region_px;\n'
        '  root_surface()->set_opaque_region(region_px);\n'
        '}\n',
        'namespace {\n'
        '// Bluelium : construit une wl_region arrondie en coordonnées surface\n'
        '// (DIP) pour que le flou KWin épouse les coins sans baver dans l\'ombre.\n'
        'wl_region* CreateRoundedBlurRegion(wl_compositor* compositor,\n'
        '                                   const gfx::Rect& rect,\n'
        '                                   int radius) {\n'
        '  wl_region* region = wl_compositor_create_region(compositor);\n'
        '  if (!region || rect.IsEmpty()) {\n'
        '    return region;\n'
        '  }\n'
        '  if (radius <= 0 || rect.width() <= 2 * radius ||\n'
        '      rect.height() <= 2 * radius) {\n'
        '    wl_region_add(region, rect.x(), rect.y(), rect.width(), rect.height());\n'
        '    return region;\n'
        '  }\n'
        '  wl_region_add(region, rect.x(), rect.y() + radius, rect.width(),\n'
        '                rect.height() - 2 * radius);\n'
        '  for (int i = 0; i < radius; ++i) {\n'
        '    const double dy = radius - (i + 0.5);\n'
        '    const int dx = static_cast<int>(std::ceil(\n'
        '        radius - std::sqrt(std::max(0.0, radius * radius - dy * dy))));\n'
        '    const int w = rect.width() - 2 * dx;\n'
        '    if (w > 0) {\n'
        '      wl_region_add(region, rect.x() + dx, rect.y() + i, w, 1);\n'
        '      wl_region_add(region, rect.x() + dx, rect.bottom() - 1 - i, w, 1);\n'
        '    }\n'
        '  }\n'
        '  return region;\n'
        '}\n'
        '}  // namespace\n\n'
        'void WaylandToplevelWindow::UpdateBackgroundBlur() {\n'
        '  if (!root_surface() || !connection()->compositor()) {\n'
        '    return;\n'
        '  }\n'
        '  const bool wants_blur =\n'
        '      opaque_region_px_.has_value() && opaque_region_px_->empty() &&\n'
        '      GetPlatformWindowState() != PlatformWindowState::kFullScreen &&\n'
        '      !last_window_geometry_dip_.IsEmpty();\n'
        '  const auto& tiled = applied_state().tiled_edges;\n'
        '  const bool is_tiled =\n'
        '      tiled.left || tiled.right || tiled.top || tiled.bottom;\n'
        '  const int radius =\n'
        '      (GetPlatformWindowState() == PlatformWindowState::kNormal && !is_tiled)\n'
        '          ? 10\n'
        '          : 0;\n'
        '  // Bluelium : KWin place la région de flou dans le repère de la géométrie\n'
        '  // de fenêtre (déjà décalée des marges d\'ombre CSD de xdg_surface).\n'
        '  // Passer l\'origine (16, 10) de last_window_geometry_dip_ doublait le\n'
        '  // décalage et laissait une bande non floutée en haut et à gauche.\n'
        '  const gfx::Rect blur_rect(last_window_geometry_dip_.size());\n'
        '  if (auto* effect_manager =\n'
        '          connection()->ext_background_effect_manager_v1()) {\n'
        '    if (wants_blur && effect_manager->supports_blur()) {\n'
        '      if (!background_effect_) {\n'
        '        background_effect_ =\n'
        '            effect_manager->Create(root_surface()->surface());\n'
        '      }\n'
        '      if (background_effect_) {\n'
        '        wl_region* region = CreateRoundedBlurRegion(\n'
        '            connection()->compositor(), blur_rect, radius);\n'
        '        background_effect_->SetBlurRegion(region);\n'
        '        if (region) {\n'
        '          wl_region_destroy(region);\n'
        '        }\n'
        '      }\n'
        '    } else if (background_effect_) {\n'
        '      background_effect_->SetBlurRegion(nullptr);\n'
        '      background_effect_.reset();\n'
        '    }\n'
        '    return;\n'
        '  }\n'
        '  if (auto* blur_manager = connection()->org_kde_kwin_blur_manager()) {\n'
        '    if (wants_blur) {\n'
        '      if (!blur_) {\n'
        '        blur_ = blur_manager->Create(root_surface()->surface());\n'
        '      }\n'
        '      if (blur_) {\n'
        '        wl_region* region = CreateRoundedBlurRegion(\n'
        '            connection()->compositor(), blur_rect, radius);\n'
        '        blur_->SetRegion(region);\n'
        '        blur_->Commit();\n'
        '        if (region) {\n'
        '          wl_region_destroy(region);\n'
        '        }\n'
        '      }\n'
        '    } else if (blur_) {\n'
        '      blur_.reset();\n'
        '      blur_manager->Unset(root_surface()->surface());\n'
        '    }\n'
        '  }\n'
        '}\n\n'
        'void WaylandToplevelWindow::SetOpaqueRegion(\n'
        '    std::optional<std::vector<gfx::Rect>> region_px) {\n'
        '  opaque_region_px_ = region_px;\n'
        '  root_surface()->set_opaque_region(region_px);\n'
        '  UpdateBackgroundBlur();\n'
        '}\n',
    ),
    (
        WAYLAND_TOP_CC,
        # Chromium 159 : la géométrie est calculée dans l'appel.
        '  xdg_toplevel_->SetWindowGeometry(gfx::Rect(\n'
        '      GetWindowGeometryOriginInWaylandDIP(state), state.geometry_size_dip));\n'
        '}\n',
        '  const gfx::Rect geometry_dip(GetWindowGeometryOriginInWaylandDIP(state),\n'
        '                               state.geometry_size_dip);\n'
        '  xdg_toplevel_->SetWindowGeometry(geometry_dip);\n'
        '  last_window_geometry_dip_ = geometry_dip;  // Bluelium\n'
        '  UpdateBackgroundBlur();\n'
        '}\n',
    ),
    # --- Native frame materials actifs sous Linux (KDE Wayland) --------------
    (
        NFM_CC,
        '#else\n'
        '  // Enabled by the platform that implements the material.\n'
        '  return false;\n'
        '#endif\n'
        '}\n',
        '#else\n'
        '  // Bluelium : le fond translucide unique est peint par BrowserFrameViewLinux.\n'
        '  return true;\n'
        '#endif\n'
        '}\n',
    ),
    # --- Dépendances GN frame Linux ------------------------------------------
    (
        FRAME_BUILD_GN,
        '  source_set("browser_desktop_window_tree_host_linux_impl") {\n'
        '    sources = [ "browser_desktop_window_tree_host_linux.cc" ]\n'
        '    public_deps = [ ":browser_desktop_window_tree_host_linux" ]\n'
        '    deps = [\n',
        '  source_set("browser_desktop_window_tree_host_linux_impl") {\n'
        '    sources = [ "browser_desktop_window_tree_host_linux.cc" ]\n'
        '    public_deps = [ ":browser_desktop_window_tree_host_linux" ]\n'
        '    deps = [\n'
        '      "//chrome/browser/ui/views/helium:native_frame_materials",\n',
    ),
    (
        FRAME_BUILD_GN,
        '    deps = [\n'
        '      ":browser_native_widget_aura_linux",\n'
        '      "//base:i18n",\n'
        '      "//build:buildflag_header_h",\n'
        '      "//chrome/browser/ui/views:layout_provider",\n',
        '    deps = [\n'
        '      ":browser_native_widget_aura_linux",\n'
        '      "//base:i18n",\n'
        '      "//build:buildflag_header_h",\n'
        '      "//chrome/browser/ui/color:color_headers",\n'
        '      "//chrome/browser/ui/views:layout_provider",\n'
        '      "//chrome/browser/ui/views/helium:native_frame_materials",\n',
    ),
    (
        FRAME_BUILD_GN,
        '  source_set("opaque_browser_frame_view_impl") {\n'
        '    sources = [ "opaque_browser_frame_view.cc" ]\n'
        '    public_deps = [ ":opaque_browser_frame_view" ]\n'
        '    deps = [\n',
        '  source_set("opaque_browser_frame_view_impl") {\n'
        '    sources = [ "opaque_browser_frame_view.cc" ]\n'
        '    public_deps = [ ":opaque_browser_frame_view" ]\n'
        '    deps = [\n'
        '      "//chrome/browser/ui/views/helium:native_frame_materials",\n',
    ),
    (
        FRAME_BUILD_GN,
        'source_set("browser_widget_impl") {\n'
        '  sources = [ "browser_widget.cc" ]\n'
        '  public_deps = [ ":browser_widget" ]\n'
        '  deps = [\n',
        'source_set("browser_widget_impl") {\n'
        '  sources = [ "browser_widget.cc" ]\n'
        '  public_deps = [ ":browser_widget" ]\n'
        '  deps = [\n'
        '    "//chrome/browser/ui:ui_features",\n',
    ),
    # --- BrowserWidget : surface translucide prête pour bascule à chaud ------
    (
        BROWSER_WIDGET_CC,
        '#include "chrome/browser/ui/browser_window_state.h"\n',
        '#include "chrome/browser/ui/browser_window_state.h"\n'
        '#include "chrome/browser/ui/ui_features.h"\n',
    ),
    (
        BROWSER_WIDGET_CC,
        '  if (auto* const glass_frame_service = GlassFrameService::GetInstance()) {\n'
        '    if (glass_frame_service->IsBrowserWindowEligible(\n'
        '            browser_view_->browser())) {\n'
        '      params.opacity = views::Widget::InitParams::WindowOpacity::kTranslucent;\n'
        '    }\n'
        '  }\n',
        '  if (features::HeliumNativeFrameAvailable()) {\n'
        '    params.opacity = views::Widget::InitParams::WindowOpacity::kTranslucent;\n'
        '  }\n',
    ),
    # --- BrowserDesktopWindowTreeHostLinux : région opaque vide en verre -----
    (
        DESKTOP_HOST_CC,
        '#include "chrome/browser/ui/views/frame/browser_view.h"\n',
        '#include "chrome/browser/ui/views/frame/browser_view.h"\n'
        '#include "chrome/browser/ui/views/helium/native_frame_materials.h"\n',
    ),
    (
        DESKTOP_HOST_CC,
        '  if (ui::OzonePlatform::GetInstance()->IsWindowCompositingSupported()) {\n'
        '    // Set the opaque region.\n'
        '    std::vector<gfx::Rect> opaque_region;\n'
        '    if (IsShowingFrame(native_widget_->UseCustomFrame(), window_state)) {\n'
        '      opaque_region =\n'
        '          views::GetRestoredOpaqueRegion(view->GetRestoredClipRegion(), scale,\n'
        '                                         view->GetTranslucentTopAreaHeight());\n'
        '    } else {\n'
        '      // The entire window except for the translucent top is opaque.\n'
        '      gfx::Rect opaque_region_dip(widget_size);\n'
        '      gfx::Insets insets;\n'
        '      insets.set_top(view->GetTranslucentTopAreaHeight());\n'
        '      opaque_region_dip.Inset(insets);\n'
        '      opaque_region.push_back(\n'
        '          gfx::ScaleToEnclosingRect(opaque_region_dip, scale));\n'
        '    }\n'
        '    window->SetOpaqueRegion(opaque_region);\n'
        '  }\n',
        '  if (ui::OzonePlatform::GetInstance()->IsWindowCompositingSupported()) {\n'
        '    // Set the opaque region.\n'
        '    std::vector<gfx::Rect> opaque_region;\n'
        '    if (helium::ShouldUseNativeFrameMaterials(browser_view_) &&\n'
        '        window_state != ui::PlatformWindowState::kFullScreen) {\n'
        '      // Bluelium : région opaque vide pour activer le flou Wayland.\n'
        '      window->SetOpaqueRegion(opaque_region);\n'
        '    } else {\n'
        '      if (IsShowingFrame(native_widget_->UseCustomFrame(), window_state)) {\n'
        '        opaque_region =\n'
        '            views::GetRestoredOpaqueRegion(view->GetRestoredClipRegion(), scale,\n'
        '                                           view->GetTranslucentTopAreaHeight());\n'
        '      } else {\n'
        '        // The entire window except for the translucent top is opaque.\n'
        '        gfx::Rect opaque_region_dip(widget_size);\n'
        '        gfx::Insets insets;\n'
        '        insets.set_top(view->GetTranslucentTopAreaHeight());\n'
        '        opaque_region_dip.Inset(insets);\n'
        '        opaque_region.push_back(\n'
        '            gfx::ScaleToEnclosingRect(opaque_region_dip, scale));\n'
        '      }\n'
        '      window->SetOpaqueRegion(opaque_region);\n'
        '    }\n'
        '  }\n',
    ),
    # --- OpaqueBrowserFrameView : boutons de fenêtre transparents + maximisé -
    (
        OPAQUE_FRAME_CC,
        '#include "chrome/browser/ui/views/frame/top_container_view.h"\n',
        '#include "chrome/browser/ui/views/frame/top_container_view.h"\n'
        '#include "chrome/browser/ui/views/helium/native_frame_materials.h"\n'
        '#include "ui/color/glyphe_prism.h"\n'
        '#include "ui/gfx/color_utils.h"\n\n'
        '#include <algorithm>\n'
        '#include <cmath>\n',
    ),
    (
        OPAQUE_FRAME_CC,
        '      SkColor background_color =\n'
        '          button_in_top_container ? GetColorProvider()->GetColor(kColorToolbar)\n'
        '                                  : frame_color;\n'
        '      frame_caption_button->SetBackgroundColor(background_color);\n',
        '      if (helium::ShouldUseNativeFrameMaterials(GetBrowserView()) &&\n'
        '          ui::HasGlypheGlassTint()) {\n'
        '        frame_caption_button->SetIconColor(ui::GlypheGlassForeground(\n'
        '            ui::GlypheGlassTint(GetColorProvider()->GetColor(kColorToolbar))));\n'
        '      } else {\n'
        '        SkColor background_color =\n'
        '            (button_in_top_container ||\n'
        '             helium::ShouldUseNativeFrameMaterials(GetBrowserView()))\n'
        '                ? GetColorProvider()->GetColor(kColorToolbar)\n'
        '                : frame_color;\n'
        '        frame_caption_button->SetBackgroundColor(background_color);\n'
        '      }\n',
    ),
    (
        OPAQUE_FRAME_CC,
        'void OpaqueBrowserFrameView::PaintMaximizedFrameBorder(\n'
        '    gfx::Canvas* canvas) const {\n'
        '  frame_background_->set_maximized_top_inset(GetTopInset(true) -\n'
        '                                             GetTopInset(false));\n'
        '  frame_background_->PaintMaximized(canvas, this);\n'
        '}\n',
        'void OpaqueBrowserFrameView::PaintMaximizedFrameBorder(\n'
        '    gfx::Canvas* canvas) const {\n'
        '  if (helium::ShouldUseNativeFrameMaterials(GetBrowserView())) {\n'
        '    // Bluelium : teinte et transparence du panneau Personnaliser (sinon\n'
        '    // le thème), un peu plus couvrant quand la fenêtre est inactive.\n'
        '    const SkColor base =\n'
        '        ui::GlypheGlassTint(GetColorProvider()->GetColor(kColorToolbar));\n'
        '    const SkAlpha alpha = static_cast<SkAlpha>(std::lround(\n'
        '        255.f * std::min(1.f, ui::GlypheGlassTintAlpha(base) +\n'
        '                                  (ShouldPaintAsActive() ? 0.f : 0.06f))));\n'
        '    canvas->FillRect(GetLocalBounds(), SkColorSetA(base, alpha),\n'
        '                     SkBlendMode::kSrc);\n'
        '    return;\n'
        '  }\n'
        '  frame_background_->set_maximized_top_inset(GetTopInset(true) -\n'
        '                                             GetTopInset(false));\n'
        '  frame_background_->PaintMaximized(canvas, this);\n'
        '}\n',
    ),
    (
        OPAQUE_FRAME_CC,
        'void OpaqueBrowserFrameView::\n'
        '    UpdateCaptionButtonPlaceholderContainerBackground() {\n'
        '  if (caption_button_placeholder_container_) {\n'
        '    caption_button_placeholder_container_->SetBackground(\n'
        '        views::CreateSolidBackground(\n'
        '            GetFrameColor(BrowserFrameActiveState::kUseCurrent)));\n'
        '  }\n'
        '}\n',
        'void OpaqueBrowserFrameView::\n'
        '    UpdateCaptionButtonPlaceholderContainerBackground() {\n'
        '  if (caption_button_placeholder_container_) {\n'
        '    caption_button_placeholder_container_->SetBackground(\n'
        '        views::CreateSolidBackground(\n'
        '            helium::ShouldUseNativeFrameMaterials(GetBrowserView())\n'
        '                ? SK_ColorTRANSPARENT\n'
        '                : GetFrameColor(BrowserFrameActiveState::kUseCurrent)));\n'
        '  }\n'
        '}\n',
    ),
    # --- BrowserFrameViewLinux : fond translucide unique sans couture --------
    (
        FRAME_LINUX_CC,
        '#include "chrome/browser/ui/views/frame/browser_frame_view_linux.h"\n',
        '#include "chrome/browser/ui/views/frame/browser_frame_view_linux.h"\n\n'
        '#include <algorithm>\n'
        '#include <cmath>\n\n'
        '#include "cc/paint/paint_flags.h"\n'
        '#include "chrome/browser/ui/color/chrome_color_id.h"\n'
        '#include "chrome/browser/ui/views/helium/native_frame_materials.h"\n'
        '#include "ui/color/color_provider.h"\n'
        '#include "ui/color/glyphe_prism.h"\n'
        '#include "ui/gfx/canvas.h"\n'
        '#include "ui/gfx/color_utils.h"\n',
    ),
    (
        FRAME_LINUX_CC,
        '  views::PaintRestoredFrameBorderLinux(\n'
        '      *canvas, *this, frame_background(), GetRestoredClipRegion(),\n'
        '      ShouldDrawRestoredFrameShadow(), ShouldPaintAsActive(),\n'
        '      layout_->RestoredMirroredFrameBorderInsets(), shadow_values, tiled);\n'
        '}\n',
        '  const SkRRect clip_region = GetRestoredClipRegion();\n'
        '  if (helium::ShouldUseNativeFrameMaterials(GetBrowserView())) {\n'
        '    // Bluelium : fond translucide unique sur tout le cadre (boutons,\n'
        '    // onglets, barre d\'outils et bordures), en kSrc pour éviter tout\n'
        '    // empilement d\'alpha ou glitch au changement de focus.\n'
        '    // Bluelium : teinte et transparence du panneau Personnaliser (sinon\n'
        '    // le thème), un peu plus couvrant quand la fenêtre est inactive.\n'
        '    const SkColor base =\n'
        '        ui::GlypheGlassTint(GetColorProvider()->GetColor(kColorToolbar));\n'
        '    const bool dark = color_utils::IsDark(base);\n'
        '    const SkAlpha alpha = static_cast<SkAlpha>(std::lround(\n'
        '        255.f * std::min(1.f, ui::GlypheGlassTintAlpha(base) +\n'
        '                                  (ShouldPaintAsActive() ? 0.f : 0.06f))));\n'
        '    canvas->Save();\n'
        '    canvas->sk_canvas()->clipRRect(clip_region, /*do_anti_alias=*/true);\n'
        '    cc::PaintFlags fill;\n'
        '    fill.setAntiAlias(true);\n'
        '    fill.setBlendMode(SkBlendMode::kSrc);\n'
        '    fill.setColor(SkColorSetA(base, alpha));\n'
        '    canvas->sk_canvas()->drawRRect(clip_region, fill);\n'
        '    if (!tiled) {\n'
        '      const SkRect& rect = clip_region.rect();\n'
        '      cc::PaintFlags line;\n'
        '      line.setAntiAlias(true);\n'
        '      line.setColor(SkColorSetARGB(dark ? 34 : 58, 255, 255, 255));\n'
        '      line.setStyle(cc::PaintFlags::kFill_Style);\n'
        '      canvas->sk_canvas()->drawRect(\n'
        '          SkRect::MakeXYWH(rect.left(), rect.top(), rect.width(), 1.0f),\n'
        '          line);\n'
        '    }\n'
        '    canvas->Restore();\n'
        '    views::PaintRestoredFrameBorderLinux(\n'
        '        *canvas, *this, /*frame_background=*/nullptr, clip_region,\n'
        '        ShouldDrawRestoredFrameShadow(), ShouldPaintAsActive(),\n'
        '        layout_->RestoredMirroredFrameBorderInsets(), shadow_values,\n'
        '        tiled);\n'
        '    return;\n'
        '  }\n'
        '  views::PaintRestoredFrameBorderLinux(\n'
        '      *canvas, *this, frame_background(), clip_region,\n'
        '      ShouldDrawRestoredFrameShadow(), ShouldPaintAsActive(),\n'
        '      layout_->RestoredMirroredFrameBorderInsets(), shadow_values, tiled);\n'
        '}\n',
    ),
]
