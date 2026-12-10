"""Bluelium : les sites de streaming protégés s'ouvrent dans Bluelium Lecteur (macOS).

Netflix, Disney+, Prime Video, HBO Max, Apple TV, Canal+ et Paramount+
exigent, sous macOS, un Widevine signé VMP : la signature n'est accordée
qu'aux éditeurs sous licence (Google ou castLabs). Bluelium les confie donc
à Bluelium Lecteur (macos/lecteur, compilé par scripts/build-lecteur.sh dans
Bluelium.app/Contents/Helpers), une fenêtre WebKit qui lit avec FairPlay,
le DRM de macOS.

Une navigation de premier plan vers l'un de ces sites (lien, adresse tapée,
redirection) est annulée et l'adresse part au lecteur. Un onglet ouvert pour
ce seul lien est refermé. Restent dans Bluelium : la navigation privée, les
rechargements et la restauration de session (pas de fenêtres surprises au
démarrage), et le cas où le lecteur manque (build de développement).
Désactivable : --disable-features=BlueliumLecteur.
Plateforme : mac seulement (voir specs/SERIES).
"""

H = 'chrome/browser/mac/bluelium_lecteur.h'
MM = 'chrome/browser/mac/bluelium_lecteur.mm'

NEW_FILES = {
  H: '''// Copyright 2026 Bluelium
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef CHROME_BROWSER_MAC_BLUELIUM_LECTEUR_H_
#define CHROME_BROWSER_MAC_BLUELIUM_LECTEUR_H_

class GURL;

namespace content {
class NavigationThrottleRegistry;
}  // namespace content

// Bluelium : sites de streaming dont le DRM exige une signature VMP, lus
// dans Bluelium Lecteur (WebKit, FairPlay) plutôt que dans un onglet.
bool IsBlueliumLecteurURL(const GURL& url);

// Ajoute le throttle qui envoie ces sites au lecteur.
void MaybeCreateAndAddBlueliumLecteurThrottle(
    content::NavigationThrottleRegistry& registry);

#endif  // CHROME_BROWSER_MAC_BLUELIUM_LECTEUR_H_
''',
  MM: '''// Copyright 2026 Bluelium
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "chrome/browser/mac/bluelium_lecteur.h"

#import <AppKit/AppKit.h>

#include <memory>
#include <string_view>

#include "base/apple/bundle_locations.h"
#include "base/apple/foundation_util.h"
#include "base/feature_list.h"
#include "base/files/file_path.h"
#include "base/functional/bind.h"
#include "base/location.h"
#include "base/memory/weak_ptr.h"
#include "base/strings/string_util.h"
#include "base/task/sequenced_task_runner.h"
#include "content/public/browser/browser_context.h"
#include "content/public/browser/navigation_controller.h"
#include "content/public/browser/navigation_entry.h"
#include "content/public/browser/navigation_handle.h"
#include "content/public/browser/navigation_throttle.h"
#include "content/public/browser/navigation_throttle_registry.h"
#include "content/public/browser/reload_type.h"
#include "content/public/browser/restore_type.h"
#include "content/public/browser/web_contents.h"
#include "content/public/browser/web_contents_delegate.h"
#include "net/base/apple/url_conversions.h"
#include "url/gurl.h"

namespace {

BASE_FEATURE(kBlueliumLecteur, base::FEATURE_ENABLED_BY_DEFAULT);

// Domaines servis par le lecteur, sous-domaines compris.
constexpr std::string_view kDomains[] = {
    "netflix.com",     "disneyplus.com", "primevideo.com",
    "hbomax.com",      "max.com",        "canalplus.com",
    "paramountplus.com",
};

// Prime Video sur les sites Amazon : amazon.<pays>/gp/video.
bool IsAmazonVideo(const GURL& url) {
  std::string_view host = url.host();
  if (host.starts_with("www.")) {
    host.remove_prefix(4);
  }
  return host.starts_with("amazon.") &&
         base::StartsWith(url.path(), "/gp/video");
}

base::FilePath LecteurPath() {
  return base::apple::OuterBundlePath()
      .Append("Contents")
      .Append("Helpers")
      .Append("Bluelium Lecteur.app");
}

bool OpenInLecteur(const GURL& url) {
  NSURL* app = base::apple::FilePathToNSURL(LecteurPath());
  NSURL* page = net::NSURLWithGURL(url);
  if (!app || !page ||
      ![NSFileManager.defaultManager fileExistsAtPath:app.path]) {
    return false;
  }
  [NSWorkspace.sharedWorkspace openURLs:@[ page ]
                   withApplicationAtURL:app
                          configuration:[NSWorkspaceOpenConfiguration
                                            configuration]
                      completionHandler:nil];
  return true;
}

void CloseIfStillEmpty(base::WeakPtr<content::WebContents> contents) {
  if (!contents || !contents->GetDelegate()) {
    return;
  }
  content::NavigationEntry* entry =
      contents->GetController().GetLastCommittedEntry();
  if (!entry || entry->IsInitialEntry()) {
    contents->GetDelegate()->CloseContents(contents.get());
  }
}

class BlueliumLecteurThrottle : public content::NavigationThrottle {
 public:
  explicit BlueliumLecteurThrottle(
      content::NavigationThrottleRegistry& registry)
      : content::NavigationThrottle(registry) {}

  ThrottleCheckResult WillStartRequest() override { return Check(); }
  ThrottleCheckResult WillRedirectRequest() override { return Check(); }
  const char* GetNameForLogging() override {
    return "BlueliumLecteurThrottle";
  }

 private:
  ThrottleCheckResult Check() {
    const GURL& url = navigation_handle()->GetURL();
    if (!IsBlueliumLecteurURL(url) || !OpenInLecteur(url)) {
      return PROCEED;
    }
    // Onglet ouvert pour ce seul lien (target=_blank, ⌘-clic) : rien à y
    // garder, on le referme une fois la navigation annulée.
    content::WebContents* contents = navigation_handle()->GetWebContents();
    content::NavigationEntry* entry =
        contents->GetController().GetLastCommittedEntry();
    if (!entry || entry->IsInitialEntry()) {
      base::SequencedTaskRunner::GetCurrentDefault()->PostTask(
          FROM_HERE, base::BindOnce(&CloseIfStillEmpty, contents->GetWeakPtr()));
    }
    return CANCEL_AND_IGNORE;
  }
};

}  // namespace

bool IsBlueliumLecteurURL(const GURL& url) {
  if (!url.is_valid() || !url.SchemeIsHTTPOrHTTPS()) {
    return false;
  }
  if (url.DomainIs("tv.apple.com") || IsAmazonVideo(url)) {
    return true;
  }
  for (std::string_view domain : kDomains) {
    if (url.DomainIs(domain)) {
      return true;
    }
  }
  return false;
}

void MaybeCreateAndAddBlueliumLecteurThrottle(
    content::NavigationThrottleRegistry& registry) {
  if (!base::FeatureList::IsEnabled(kBlueliumLecteur)) {
    return;
  }
  content::NavigationHandle& handle = registry.GetNavigationHandle();
  if (!handle.IsInPrimaryMainFrame() ||
      handle.GetReloadType() != content::ReloadType::NONE ||
      handle.GetRestoreType() == content::RestoreType::kRestored) {
    return;
  }
  content::WebContents* contents = handle.GetWebContents();
  if (!contents || contents->GetBrowserContext()->IsOffTheRecord()) {
    return;
  }
  registry.AddThrottle(std::make_unique<BlueliumLecteurThrottle>(registry));
}
''',
}

THROTTLES = 'chrome/browser/chrome_content_browser_client_navigation_throttles.cc'

EDITS = [
  ('chrome/browser/mac/BUILD.gn',
   '    "auth_session_request.h",\n',
   '    "auth_session_request.h",\n'
   '    "bluelium_lecteur.h",  # Bluelium\n'),
  ('chrome/browser/mac/BUILD.gn',
   '    "auth_session_request.mm",\n',
   '    "auth_session_request.mm",\n'
   '    "bluelium_lecteur.mm",  # Bluelium\n'),
  ('chrome/browser/mac/BUILD.gn',
   '    "//components/version_info",\n  ]\n}\n\nsource_set("unit_tests") {',
   '    "//components/version_info",\n'
   '    "//net",  # Bluelium : bluelium_lecteur.mm\n'
   '  ]\n}\n\nsource_set("unit_tests") {'),
  (THROTTLES,
   '#include "chrome/browser/mac/auth_session_request.h"\n',
   '#include "chrome/browser/mac/auth_session_request.h"\n'
   '#include "chrome/browser/mac/bluelium_lecteur.h"\n'),
  (THROTTLES,
   '  MaybeCreateAndAddAuthSessionNavigationThrottle(registry);\n',
   '  MaybeCreateAndAddAuthSessionNavigationThrottle(registry);\n'
   '  // Bluelium : streaming protégé dans Bluelium Lecteur.\n'
   '  MaybeCreateAndAddBlueliumLecteurThrottle(registry);\n'),
]
