// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef CHROME_BROWSER_TRANSLATE_BERGAMOT_BLUELIUM_BERGAMOT_H_
#define CHROME_BROWSER_TRANSLATE_BERGAMOT_BLUELIUM_BERGAMOT_H_

#include <cstdint>
#include <memory>

#include "base/functional/callback.h"
#include "content/public/browser/web_ui_controller.h"
#include "content/public/browser/webui_config.h"
#include "content/public/common/url_constants.h"

namespace translate {
class TranslationSession;

// Traduction hors ligne : le moteur Bergamot de Firefox (WebAssembly) tourne
// dans une page cachée, avec les modèles de Mozilla téléchargés à la demande
// et vérifiés. Le texte des pages ne quitte pas la machine.
std::unique_ptr<TranslationSession> CreateBlueliumBergamotSession();

// État du cache local (<DIR_USER_DATA>/Bluelium Traduction/).
struct BlueliumBergamotCacheStatus {
  int language_pairs = 0;
  int64_t total_bytes = 0;
};

// Compte les paires téléchargées et la taille sur disque (tâche de fond).
void GetBlueliumBergamotCacheStatus(
    base::OnceCallback<void(BlueliumBergamotCacheStatus)> callback);

// Ferme le moteur, supprime les modèles en cache et renvoie l'état mis à jour.
void ClearBlueliumBergamotCache(
    base::OnceCallback<void(BlueliumBergamotCacheStatus)> callback);
}  // namespace translate

inline constexpr char kBlueliumTraductionHost[] = "bluelium-traduction";

class BlueliumTraductionUI;

class BlueliumTraductionUIConfig
    : public content::DefaultWebUIConfig<BlueliumTraductionUI> {
 public:
  BlueliumTraductionUIConfig()
      : DefaultWebUIConfig(content::kChromeUIScheme, kBlueliumTraductionHost) {}
};

// chrome://bluelium-traduction/ : page du moteur, ouverte seulement dans la
// WebContents cachée du moteur.
class BlueliumTraductionUI : public content::WebUIController {
 public:
  explicit BlueliumTraductionUI(content::WebUI* web_ui);
  BlueliumTraductionUI(const BlueliumTraductionUI&) = delete;
  BlueliumTraductionUI& operator=(const BlueliumTraductionUI&) = delete;
  ~BlueliumTraductionUI() override;

 private:
  WEB_UI_CONTROLLER_TYPE_DECL();
};

#endif  // CHROME_BROWSER_TRANSLATE_BERGAMOT_BLUELIUM_BERGAMOT_H_
