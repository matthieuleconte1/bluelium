// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef CHROME_BROWSER_TRANSLATE_BERGAMOT_BLUELIUM_BERGAMOT_H_
#define CHROME_BROWSER_TRANSLATE_BERGAMOT_BLUELIUM_BERGAMOT_H_

#include <memory>

#include "content/public/browser/web_ui_controller.h"
#include "content/public/browser/webui_config.h"
#include "content/public/common/url_constants.h"

namespace translate {
class TranslationSession;

// Traduction hors ligne : le moteur Bergamot de Firefox (WebAssembly) tourne
// dans une page cachée, avec les modèles de Mozilla téléchargés à la demande
// et vérifiés. Le texte des pages ne quitte pas la machine.
std::unique_ptr<TranslationSession> CreateBlueliumBergamotSession();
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
