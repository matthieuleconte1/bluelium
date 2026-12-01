"""Bluelium : cadre en verre flouté KWin Wayland sous KDE Plasma (Linux).

- Bind du protocole Wayland `org_kde_kwin_blur_manager` / `org_kde_kwin_blur`
  dans Ozone/Wayland (miroir de `org_kde_kwin_appmenu`).
- Activation du flou derrière la zone translucide du haut de fenêtre dans
  `WaylandToplevelWindow::SetOpaqueRegion` (hors plein écran).
- Déclaration de la hauteur translucide du bandeau supérieur et discret filet
  spéculaire supérieur dans `BrowserFrameViewLinux` (uniquement sous KDE
  Wayland et hors mode Nuit).
- Translucidité (~78 % d'alpha) du cadre et de la barre d'outils dans
  `chrome_color_mixers.cc` dans ces mêmes conditions pour laisser voir le flou
  KWin tout en gardant la zone web 100 % opaque.
"""

BLUR_H = '''// Copyright 2026 The Chromium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef UI_OZONE_PLATFORM_WAYLAND_HOST_ORG_KDE_KWIN_BLUR_H_
#define UI_OZONE_PLATFORM_WAYLAND_HOST_ORG_KDE_KWIN_BLUR_H_

#include <memory>
#include <string>

#include "base/memory/raw_ptr.h"
#include "ui/ozone/platform/wayland/common/wayland_object.h"

namespace ui {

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

// Wraps the KDE Wayland blur manager, which is provided via
// org_kde_kwin_blur_manager interface.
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

#include "base/logging.h"
#include "ui/ozone/platform/wayland/host/wayland_connection.h"

namespace ui {

namespace {
constexpr uint32_t kVersion = 1;
}  // namespace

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
FRAME_LINUX_CC = 'chrome/browser/ui/views/frame/browser_frame_view_linux.cc'
CHROME_MIXERS_CC = 'chrome/browser/ui/color/chrome_color_mixers.cc'

EDITS = [
    # --- Protocole Wayland org_kde_kwin_blur ---------------------------------
    (
        'third_party/wayland-protocols/BUILD.gn',
        'wayland_protocol("org_kde_kwin_appmenu") {\n',
        'wayland_protocol("org_kde_kwin_blur") {\n'
        '  sources = [ "kde/src/protocols/blur.xml" ]\n'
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
        '    "//third_party/wayland-protocols:org_kde_kwin_appmenu",\n',
        '    "//third_party/wayland-protocols:org_kde_kwin_appmenu",\n'
        '    "//third_party/wayland-protocols:org_kde_kwin_blur",\n',
    ),
    (
        WAYLAND_OBJECT_H,
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n',
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_appmenu_manager)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_blur)\n'
        'DECLARE_WAYLAND_OBJECT_TRAITS(org_kde_kwin_blur_manager)\n',
    ),
    (
        WAYLAND_OBJECT_CC,
        '#include <appmenu-client-protocol.h>\n',
        '#include <appmenu-client-protocol.h>\n'
        '#include <blur-client-protocol.h>\n',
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
        '  class OrgKdeKwinBlurManager* org_kde_kwin_blur_manager() const {\n'
        '    return org_kde_kwin_blur_manager_.get();\n'
        '  }\n',
    ),
    (
        WAYLAND_CONN_H,
        '  std::unique_ptr<OrgKdeKwinAppmenuManager> org_kde_kwin_appmenu_manager_;\n',
        '  std::unique_ptr<OrgKdeKwinAppmenuManager> org_kde_kwin_appmenu_manager_;\n'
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
        '  RegisterGlobalObjectFactory(OrgKdeKwinBlurManager::kInterfaceName,\n'
        '                              &OrgKdeKwinBlurManager::Instantiate);\n',
    ),
    # --- WaylandToplevelWindow -----------------------------------------------
    (
        WAYLAND_TOP_H,
        '  std::unique_ptr<OrgKdeKwinAppmenu> appmenu_;\n',
        '  std::unique_ptr<OrgKdeKwinAppmenu> appmenu_;\n'
        '  std::unique_ptr<class OrgKdeKwinBlur> blur_;\n',
    ),
    (
        WAYLAND_TOP_CC,
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n',
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_appmenu.h"\n'
        '#include "ui/ozone/platform/wayland/host/org_kde_kwin_blur.h"\n',
    ),
    (
        WAYLAND_TOP_CC,
        '  toplevel_session_.reset();\n'
        '  appmenu_.reset();\n',
        '  toplevel_session_.reset();\n'
        '  appmenu_.reset();\n'
        '  blur_.reset();\n',
    ),
    (
        WAYLAND_TOP_CC,
        'void WaylandToplevelWindow::SetOpaqueRegion(\n'
        '    std::optional<std::vector<gfx::Rect>> region_px) {\n'
        '  opaque_region_px_ = region_px;\n'
        '  root_surface()->set_opaque_region(region_px);\n'
        '}\n',
        'void WaylandToplevelWindow::SetOpaqueRegion(\n'
        '    std::optional<std::vector<gfx::Rect>> region_px) {\n'
        '  opaque_region_px_ = region_px;\n'
        '  root_surface()->set_opaque_region(region_px);\n'
        '  // Bluelium : flou KWin Wayland derrière le cadre en verre.\n'
        '  if (auto* blur_manager = connection()->org_kde_kwin_blur_manager();\n'
        '      blur_manager && root_surface()) {\n'
        '    if (GetPlatformWindowState() != PlatformWindowState::kFullScreen) {\n'
        '      if (!blur_) {\n'
        '        blur_ = blur_manager->Create(root_surface()->surface());\n'
        '      }\n'
        '      if (blur_) {\n'
        '        blur_->SetRegion(nullptr);\n'
        '        blur_->Commit();\n'
        '      }\n'
        '    } else if (blur_) {\n'
        '      blur_.reset();\n'
        '      blur_manager->Unset(root_surface()->surface());\n'
        '    }\n'
        '  }\n'
        '}\n',
    ),
    # --- BrowserFrameViewLinux -----------------------------------------------
    (
        FRAME_LINUX_CC,
        '#include "chrome/browser/ui/views/frame/browser_frame_view_linux.h"\n',
        '#include "chrome/browser/ui/views/frame/browser_frame_view_linux.h"\n\n'
        '#include <cstdlib>\n'
        '#include <string_view>\n\n'
        '#include "cc/paint/paint_flags.h"\n'
        '#include "chrome/browser/ui/views/frame/top_container_view.h"\n'
        '#include "ui/color/glyphe_prism.h"\n'
        '#include "ui/color/glyphe_red_night.h"\n'
        '#include "ui/gfx/canvas.h"\n',
    ),
    (
        FRAME_LINUX_CC,
        'constexpr int kResizeTopBorderThickness = 4;\n\n'
        '}  // namespace\n',
        'constexpr int kResizeTopBorderThickness = 4;\n\n'
        '// Bluelium : cadre en verre flouté uniquement sous KDE Wayland,\n'
        '// si l\'interrupteur « Cadre en verre » est actif et hors mode Nuit.\n'
        'bool IsBlueliumKdeWaylandGlassActive() {\n'
        '  if (!ui::IsGlypheGlassFrame() || ui::IsGlypheRedNight()) {\n'
        '    return false;\n'
        '  }\n'
        '  const char* wayland_display = std::getenv("WAYLAND_DISPLAY");\n'
        '  if (!wayland_display || !wayland_display[0]) {\n'
        '    return false;\n'
        '  }\n'
        '  const char* desktop = std::getenv("XDG_CURRENT_DESKTOP");\n'
        '  return desktop &&\n'
        '         std::string_view(desktop).find("KDE") != std::string_view::npos;\n'
        '}\n\n'
        '}  // namespace\n',
    ),
    (
        FRAME_LINUX_CC,
        '  views::PaintRestoredFrameBorderLinux(\n'
        '      *canvas, *this, frame_background(), GetRestoredClipRegion(),\n'
        '      ShouldDrawRestoredFrameShadow(), ShouldPaintAsActive(),\n'
        '      layout_->RestoredMirroredFrameBorderInsets(), shadow_values, tiled);\n'
        '}\n',
        '  const SkRRect clip_region = GetRestoredClipRegion();\n'
        '  views::PaintRestoredFrameBorderLinux(\n'
        '      *canvas, *this, frame_background(), clip_region,\n'
        '      ShouldDrawRestoredFrameShadow(), ShouldPaintAsActive(),\n'
        '      layout_->RestoredMirroredFrameBorderInsets(), shadow_values, tiled);\n'
        '  // Bluelium : discret filet spéculaire en haut du cadre en verre.\n'
        '  if (IsBlueliumKdeWaylandGlassActive() && !tiled) {\n'
        '    canvas->Save();\n'
        '    canvas->sk_canvas()->clipRRect(clip_region, /*do_anti_alias=*/true);\n'
        '    const SkRect& rect = clip_region.rect();\n'
        '    cc::PaintFlags flags;\n'
        '    flags.setAntiAlias(true);\n'
        '    flags.setColor(SkColorSetARGB(38, 255, 255, 255));\n'
        '    flags.setStyle(cc::PaintFlags::kFill_Style);\n'
        '    canvas->sk_canvas()->drawRect(\n'
        '        SkRect::MakeXYWH(rect.left(), rect.top(), rect.width(), 1.0f),\n'
        '        flags);\n'
        '    canvas->Restore();\n'
        '  }\n'
        '}\n',
    ),
    (
        FRAME_LINUX_CC,
        'int BrowserFrameViewLinux::GetTranslucentTopAreaHeight() const {\n'
        '  return 0;\n'
        '}\n',
        'int BrowserFrameViewLinux::GetTranslucentTopAreaHeight() const {\n'
        '  if (IsBlueliumKdeWaylandGlassActive() && GetBrowserView() &&\n'
        '      GetBrowserView()->top_container()) {\n'
        '    return GetBrowserView()->top_container()->height();\n'
        '  }\n'
        '  return 0;\n'
        '}\n',
    ),
    # --- Translucidité du cadre et de la barre d'outils ----------------------
    (
        CHROME_MIXERS_CC,
        '#include "ui/color/bluelium_dark_outline.h"\n',
        '#include <cstdlib>\n'
        '#include <string_view>\n\n'
        '#include "base/functional/bind.h"\n'
        '#include "ui/color/bluelium_dark_outline.h"\n'
        '#include "ui/color/color_transform.h"\n',
    ),
    (
        CHROME_MIXERS_CC,
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
        '  // Bluelium : cadre et barre d\'outils translucides sous KDE Wayland\n'
        '  // pour laisser apparaître le flou KWin (hors mode Nuit).\n'
        '  if (ui::IsGlypheGlassFrame() && !ui::IsGlypheRedNight()) {\n'
        '    const char* wayland_display = std::getenv("WAYLAND_DISPLAY");\n'
        '    const char* desktop = std::getenv("XDG_CURRENT_DESKTOP");\n'
        '    if (wayland_display && wayland_display[0] && desktop &&\n'
        '        std::string_view(desktop).find("KDE") != std::string_view::npos) {\n'
        '      ui::ColorMixer& glass = provider->AddMixer();\n'
        '      const ui::ColorTransform cap_alpha(base::BindRepeating(\n'
        '          [](SkColor input_color, const ui::ColorMixer&) {\n'
        '            return SkColorGetA(input_color) > 198\n'
        '                       ? SkColorSetA(input_color, 198)\n'
        '                       : input_color;\n'
        '          }));\n'
        '      for (ui::ColorId id : std::initializer_list<ui::ColorId>{\n'
        '               ui::kColorFrameActive, ui::kColorFrameInactive,\n'
        '               kColorToolbar, kColorTabBackgroundInactiveFrameActive}) {\n'
        '        // La recette reçoit la couleur des mixeurs précédents ({id} ici\n'
        '        // la redemanderait à ce mixeur : récursion infinie).\n'
        '        glass[id] = cap_alpha;\n'
        '      }\n'
        '    }\n'
        '  }\n\n'
        '  if (key.app_controller) {\n'
        '    key.app_controller->AddColorMixers(provider, key);\n',
    ),
]
