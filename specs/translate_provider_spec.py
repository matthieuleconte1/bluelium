"""Bluelium : traduction des pages — moteurs en ligne (DeepL, LibreTranslate) et réglages.

Active la fonctionnalité `kHeliumTranslate` de Helium et enregistre un
`TranslationProvider` Bluelium au démarrage (avant la création des profils)
qui lit le moteur choisi dans les préférences globales (`local_state`) :
- `bluelium.translate.provider` : `"none"` (défaut), `"deepl"` ou `"libretranslate"`
- `bluelium.translate.deepl_api_key` : clé d'API DeepL (`:fx` → api-free.deepl.com)
- `bluelium.translate.libretranslate_url` : adresse du serveur LibreTranslate
- `bluelium.translate.libretranslate_api_key` : clé facultative LibreTranslate

Sans moteur configuré, `IsAvailable()` renvoie `false` : aucun texte ne quitte
la machine et les menus/boutons de traduction restent masqués, comme par défaut
dans Helium. Le réglage « Moteur de traduction » apparaît dans
Réglages › Langues › Traduction (avec mention explicite de confidentialité).

Plateformes : Linux, macOS, Windows (C++ et Lit communs).
"""

PROVIDER_H = r'''// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef CHROME_BROWSER_TRANSLATE_BLUELIUM_TRANSLATION_PROVIDER_H_
#define CHROME_BROWSER_TRANSLATE_BLUELIUM_TRANSLATION_PROVIDER_H_

#include <memory>

#include "components/translate/core/browser/translation_provider.h"

class GURL;

namespace translate {

// Online page-translation provider backed by user-configured DeepL or
// LibreTranslate credentials stored in local_state. Inactive by default until
// the user explicitly selects and configures an engine in Settings.
class BlueliumTranslationProvider : public TranslationProvider {
 public:
  BlueliumTranslationProvider();
  BlueliumTranslationProvider(const BlueliumTranslationProvider&) = delete;
  BlueliumTranslationProvider& operator=(const BlueliumTranslationProvider&) =
      delete;
  ~BlueliumTranslationProvider() override;

  // TranslationProvider:
  bool IsAvailable() const override;
  bool SendsTextOffDevice() const override;
  TranslationBatchLimits GetBatchLimits() const override;
  std::unique_ptr<TranslationSession> StartSession(const GURL& url) override;
};

}  // namespace translate

#endif  // CHROME_BROWSER_TRANSLATE_BLUELIUM_TRANSLATION_PROVIDER_H_
'''

PROVIDER_CC = r'''// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "chrome/browser/translate/bluelium_translation_provider.h"

#include <algorithm>
#include <list>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "base/functional/bind.h"
#include "base/json/json_reader.h"
#include "base/json/json_writer.h"
#include "base/memory/scoped_refptr.h"
#include "base/strings/string_util.h"
#include "base/strings/utf_string_conversions.h"
#include "base/time/time.h"
#include "base/values.h"
#include "chrome/browser/browser_process.h"
#include "chrome/browser/net/system_network_context_manager.h"
#include "chrome/common/pref_names.h"
#include "components/prefs/pref_service.h"
#include "net/base/net_errors.h"
#include "net/http/http_request_headers.h"
#include "net/traffic_annotation/network_traffic_annotation.h"
#include "services/network/public/cpp/resource_request.h"
#include "services/network/public/cpp/shared_url_loader_factory.h"
#include "services/network/public/cpp/simple_url_loader.h"
#include "services/network/public/mojom/fetch_api.mojom.h"
#include "services/network/public/mojom/url_response_head.mojom.h"
#include "url/gurl.h"

namespace translate {

namespace {

constexpr size_t kMaxResponseBytes = 2 * 1024 * 1024;
constexpr base::TimeDelta kRequestTimeout = base::Seconds(30);

constexpr net::NetworkTrafficAnnotationTag kBlueliumTranslateTrafficAnnotation =
    net::DefineNetworkTrafficAnnotation("bluelium_page_translate", R"(
      semantics {
        sender: "Bluelium Page Translation"
        description:
          "Translates visible text on the current web page using the "
          "online translation engine explicitly configured by the user "
          "(DeepL or LibreTranslate)."
        trigger:
          "The user initiates translation of a page after configuring a "
          "translation engine in Settings."
        data:
          "Text segments extracted from the current page and source/target "
          "language codes, plus the user's API key if configured."
        destination: OTHER
        destination_other:
          "The DeepL API or the user-configured LibreTranslate server."
      }
      policy {
        cookies_allowed: NO
        setting:
          "Controlled by Settings > Languages > Translate > Translation engine "
          "(disabled by default)."
        policy_exception_justification:
          "Feature is opt-in and disabled by default."
      })");

struct ProviderConfig {
  std::string provider;
  std::string deepl_api_key;
  std::string libre_url;
  std::string libre_api_key;
};

std::string Trimmed(std::string_view input) {
  return std::string(base::TrimWhitespaceASCII(input, base::TRIM_ALL));
}

ProviderConfig ReadConfig() {
  ProviderConfig config;
  PrefService* local_state =
      g_browser_process ? g_browser_process->local_state() : nullptr;
  if (!local_state) {
    return config;
  }
  config.provider =
      Trimmed(local_state->GetString(prefs::kBlueliumTranslateProvider));
  config.deepl_api_key =
      Trimmed(local_state->GetString(prefs::kBlueliumTranslateDeepLApiKey));
  config.libre_url =
      Trimmed(local_state->GetString(prefs::kBlueliumTranslateLibreUrl));
  config.libre_api_key =
      Trimmed(local_state->GetString(prefs::kBlueliumTranslateLibreApiKey));
  return config;
}

GURL BuildLibreTranslateEndpoint(const std::string& raw_url) {
  std::string base_url = Trimmed(raw_url);
  while (!base_url.empty() && base_url.back() == '/') {
    base_url.pop_back();
  }
  if (base_url.empty()) {
    return GURL();
  }
  GURL parsed(base_url);
  if (!parsed.is_valid() || !parsed.SchemeIsHTTPOrHTTPS()) {
    return GURL();
  }
  if (base::EndsWith(base_url, "/translate",
                     base::CompareCase::INSENSITIVE_ASCII)) {
    return parsed;
  }
  GURL endpoint(base_url + "/translate");
  return (endpoint.is_valid() && endpoint.SchemeIsHTTPOrHTTPS()) ? endpoint
                                                                 : GURL();
}

bool IsAutoLanguage(std::string_view lang) {
  return lang.empty() ||
         base::EqualsCaseInsensitiveASCII(lang, "auto") ||
         base::EqualsCaseInsensitiveASCII(lang, "und");
}

std::string NormalizeCodeUpper(std::string_view lang) {
  std::string code = base::ToUpperASCII(Trimmed(lang));
  std::replace(code.begin(), code.end(), '_', '-');
  return code;
}

std::string BaseLanguageUpper(std::string_view upper_code) {
  const size_t dash = upper_code.find('-');
  return std::string(dash == std::string_view::npos ? upper_code
                                                    : upper_code.substr(0, dash));
}

// Maps a Chromium language code to a DeepL v2 target_lang code.
std::string ToDeepLTargetLang(std::string_view chromium_lang) {
  const std::string code = NormalizeCodeUpper(chromium_lang);
  if (code.empty()) {
    return std::string();
  }
  if (code == "EN-GB" || code == "EN-AU" || code == "EN-NZ" ||
      code == "EN-ZA") {
    return "EN-GB";
  }
  if (code == "EN" || base::StartsWith(code, "EN-")) {
    return "EN-US";
  }
  if (code == "PT-BR") {
    return "PT-BR";
  }
  if (code == "PT" || base::StartsWith(code, "PT-")) {
    return "PT-PT";
  }
  if (code == "ZH-TW" || code == "ZH-HK" || code == "ZH-HANT") {
    return "ZH-HANT";
  }
  if (code == "ZH" || code == "ZH-CN" || code == "ZH-SG" ||
      code == "ZH-HANS" || base::StartsWith(code, "ZH-")) {
    return "ZH-HANS";
  }
  if (code == "ES-419") {
    return "ES-419";
  }
  const std::string base_lang = BaseLanguageUpper(code);
  if (base_lang == "NO" || base_lang == "NB") {
    return "NB";
  }
  if (base_lang == "IW" || base_lang == "HE") {
    return "HE";
  }
  return base_lang;
}

// Maps a Chromium language code to a DeepL v2 source_lang code (base code only).
std::string ToDeepLSourceLang(std::string_view chromium_lang) {
  if (IsAutoLanguage(chromium_lang)) {
    return std::string();
  }
  const std::string base_lang =
      BaseLanguageUpper(NormalizeCodeUpper(chromium_lang));
  if (base_lang == "NO" || base_lang == "NB") {
    return "NB";
  }
  if (base_lang == "IW" || base_lang == "HE") {
    return "HE";
  }
  return base_lang;
}

// Maps a DeepL detected_source_language back to a Chromium language code.
std::string FromDeepLLang(std::string_view deepl_lang) {
  std::string code = base::ToLowerASCII(Trimmed(deepl_lang));
  if (code.empty()) {
    return std::string();
  }
  if (code == "nb") {
    return "no";
  }
  if (code == "zh" || code == "zh-hans") {
    return "zh-CN";
  }
  if (code == "zh-hant") {
    return "zh-TW";
  }
  const size_t dash = code.find('-');
  if (dash != std::string::npos) {
    code.resize(dash);
  }
  return code;
}

// Maps a Chromium language code to a LibreTranslate ISO 639-1 code.
std::string ToLibreTranslateLang(std::string_view chromium_lang,
                                 bool allow_auto) {
  if (IsAutoLanguage(chromium_lang)) {
    return allow_auto ? "auto" : std::string();
  }
  std::string code = base::ToLowerASCII(Trimmed(chromium_lang));
  std::replace(code.begin(), code.end(), '_', '-');
  if (code == "zh-tw" || code == "zh-hk" || code == "zh-hant") {
    return "zt";
  }
  if (code == "zh" || base::StartsWith(code, "zh-")) {
    return "zh";
  }
  const size_t dash = code.find('-');
  if (dash != std::string::npos) {
    code.resize(dash);
  }
  if (code == "iw") {
    return "he";
  }
  if (code == "nb") {
    return "no";
  }
  return code;
}

std::string FromLibreTranslateLang(std::string_view libre_lang) {
  std::string code = base::ToLowerASCII(Trimmed(libre_lang));
  if (code == "zt") {
    return "zh-TW";
  }
  if (code == "zh") {
    return "zh-CN";
  }
  if (code == "nb") {
    return "no";
  }
  return code;
}

int GetHttpResponseCode(const network::SimpleURLLoader* loader) {
  if (loader && loader->ResponseInfo() && loader->ResponseInfo()->headers) {
    return loader->ResponseInfo()->headers->response_code();
  }
  return 0;
}

bool BodyMentionsLanguage(const std::optional<std::string>& body) {
  if (!body) {
    return false;
  }
  const std::string lower = base::ToLowerASCII(*body);
  return lower.find("language") != std::string::npos ||
         lower.find("target_lang") != std::string::npos ||
         lower.find("source_lang") != std::string::npos ||
         lower.find("not supported") != std::string::npos;
}

TranslateErrors MapHttpError(const network::SimpleURLLoader* loader,
                             const std::optional<std::string>& body) {
  const int status = GetHttpResponseCode(loader);
  if (status == 0) {
    return TranslateErrors::NETWORK;
  }
  // Invalid API key or quota exceeded: fail immediately instead of retrying.
  if (status == 401 || status == 403 || status == 456) {
    return TranslateErrors::INITIALIZATION_ERROR;
  }
  if (status == 400 && BodyMentionsLanguage(body)) {
    return TranslateErrors::UNSUPPORTED_LANGUAGE;
  }
  return TranslateErrors::TRANSLATION_ERROR;
}

// Base helper that owns active SimpleURLLoaders so destroying the session
// automatically cancels in-flight HTTP requests.
class HttpTranslationSession : public PlainTextTranslationSession {
 public:
  explicit HttpTranslationSession(
      scoped_refptr<network::SharedURLLoaderFactory> url_loader_factory)
      : url_loader_factory_(std::move(url_loader_factory)) {}
  ~HttpTranslationSession() override = default;

 protected:
  using LoaderList = std::list<std::unique_ptr<network::SimpleURLLoader>>;
  using LoaderIter = LoaderList::iterator;
  using HttpCallback =
      base::OnceCallback<void(const network::SimpleURLLoader* loader,
                              std::optional<std::string> body)>;

  void PostJson(const GURL& endpoint,
                const std::string& auth_header_value,
                const base::DictValue& payload,
                HttpCallback callback) {
    if (!url_loader_factory_ || !endpoint.is_valid()) {
      std::move(callback).Run(nullptr, std::nullopt);
      return;
    }

    std::optional<std::string> serialized = base::WriteJson(payload);
    if (!serialized) {
      std::move(callback).Run(nullptr, std::nullopt);
      return;
    }

    auto request = std::make_unique<network::ResourceRequest>();
    request->url = endpoint;
    request->method = "POST";
    request->credentials_mode = network::mojom::CredentialsMode::kOmit;
    if (!auth_header_value.empty()) {
      request->headers.SetHeader(net::HttpRequestHeaders::kAuthorization,
                                 auth_header_value);
    }

    auto loader = network::SimpleURLLoader::Create(
        std::move(request), kBlueliumTranslateTrafficAnnotation);
    loader->SetAllowHttpErrorResults(true);
    loader->SetTimeoutDuration(kRequestTimeout);
    loader->AttachStringForUpload(*serialized,
                                  "application/json; charset=utf-8");

    LoaderIter it = active_loaders_.insert(active_loaders_.end(),
                                           std::move(loader));
    (*it)->DownloadToString(
        url_loader_factory_.get(),
        base::BindOnce(&HttpTranslationSession::OnHttpComplete,
                       base::Unretained(this), it, std::move(callback)),
        kMaxResponseBytes);
  }

 private:
  void OnHttpComplete(LoaderIter it,
                      HttpCallback callback,
                      std::optional<std::string> body) {
    std::unique_ptr<network::SimpleURLLoader> loader = std::move(*it);
    active_loaders_.erase(it);
    std::move(callback).Run(loader.get(), std::move(body));
  }

  scoped_refptr<network::SharedURLLoaderFactory> url_loader_factory_;
  LoaderList active_loaders_;
};

class DeepLSession : public HttpTranslationSession {
 public:
  DeepLSession(scoped_refptr<network::SharedURLLoaderFactory> factory,
               std::string api_key)
      : HttpTranslationSession(std::move(factory)),
        api_key_(std::move(api_key)) {}
  ~DeepLSession() override = default;

 protected:
  void TranslateTexts(const std::string& source_lang,
                      const std::string& target_lang,
                      std::vector<std::u16string> texts,
                      TextsCallback callback) override {
    if (texts.empty()) {
      std::move(callback).Run(std::vector<std::u16string>(), source_lang,
                              TranslateErrors::NONE);
      return;
    }

    const std::string deepl_target = ToDeepLTargetLang(target_lang);
    if (deepl_target.empty()) {
      std::move(callback).Run(std::nullopt, source_lang,
                              TranslateErrors::UNSUPPORTED_LANGUAGE);
      return;
    }

    base::ListValue text_list;
    for (const std::u16string& text : texts) {
      text_list.Append(base::UTF16ToUTF8(text));
    }

    base::DictValue payload;
    payload.Set("text", std::move(text_list));
    payload.Set("target_lang", deepl_target);
    const std::string deepl_source = ToDeepLSourceLang(source_lang);
    if (!deepl_source.empty()) {
      payload.Set("source_lang", deepl_source);
    }

    const GURL endpoint(
        base::EndsWith(api_key_, ":fx", base::CompareCase::INSENSITIVE_ASCII)
            ? "https://api-free.deepl.com/v2/translate"
            : "https://api.deepl.com/v2/translate");

    PostJson(endpoint, "DeepL-Auth-Key " + api_key_, payload,
             base::BindOnce(&DeepLSession::OnResponse, base::Unretained(this),
                            source_lang, texts.size(), std::move(callback)));
  }

 private:
  void OnResponse(std::string requested_source,
                  size_t expected_count,
                  TextsCallback callback,
                  const network::SimpleURLLoader* loader,
                  std::optional<std::string> body) {
    const int status = GetHttpResponseCode(loader);
    if (!loader || loader->NetError() != net::OK || status < 200 ||
        status >= 300 || !body) {
      std::move(callback).Run(std::nullopt, requested_source,
                              MapHttpError(loader, body));
      return;
    }

    std::optional<base::DictValue> root =
        base::JSONReader::ReadDict(*body, base::JSON_PARSE_RFC);
    if (!root) {
      std::move(callback).Run(std::nullopt, requested_source,
                              TranslateErrors::TRANSLATION_ERROR);
      return;
    }

    const base::ListValue* list = root->FindList("translations");
    if (!list || list->size() != expected_count) {
      std::move(callback).Run(std::nullopt, requested_source,
                              TranslateErrors::TRANSLATION_ERROR);
      return;
    }

    std::vector<std::u16string> results;
    results.reserve(expected_count);
    std::string detected_source;
    for (const base::Value& item : *list) {
      const base::DictValue* entry = item.GetIfDict();
      const std::string* translated = entry ? entry->FindString("text") : nullptr;
      if (!translated) {
        std::move(callback).Run(std::nullopt, requested_source,
                                TranslateErrors::TRANSLATION_ERROR);
        return;
      }
      results.push_back(base::UTF8ToUTF16(*translated));
      if (detected_source.empty()) {
        if (const std::string* lang =
                entry->FindString("detected_source_language")) {
          detected_source = FromDeepLLang(*lang);
        }
      }
    }

    const std::string final_source =
        IsAutoLanguage(requested_source) ? detected_source : requested_source;
    std::move(callback).Run(std::move(results), final_source,
                            TranslateErrors::NONE);
  }

  std::string api_key_;
};

class LibreTranslateSession : public HttpTranslationSession {
 public:
  LibreTranslateSession(scoped_refptr<network::SharedURLLoaderFactory> factory,
                        GURL endpoint,
                        std::string api_key)
      : HttpTranslationSession(std::move(factory)),
        endpoint_(std::move(endpoint)),
        api_key_(std::move(api_key)) {}
  ~LibreTranslateSession() override = default;

 protected:
  void TranslateTexts(const std::string& source_lang,
                      const std::string& target_lang,
                      std::vector<std::u16string> texts,
                      TextsCallback callback) override {
    if (texts.empty()) {
      std::move(callback).Run(std::vector<std::u16string>(), source_lang,
                              TranslateErrors::NONE);
      return;
    }

    const std::string libre_target =
        ToLibreTranslateLang(target_lang, /*allow_auto=*/false);
    if (libre_target.empty()) {
      std::move(callback).Run(std::nullopt, source_lang,
                              TranslateErrors::UNSUPPORTED_LANGUAGE);
      return;
    }

    base::ListValue q_list;
    for (const std::u16string& text : texts) {
      q_list.Append(base::UTF16ToUTF8(text));
    }

    base::DictValue payload;
    payload.Set("q", std::move(q_list));
    payload.Set("source", ToLibreTranslateLang(source_lang, /*allow_auto=*/true));
    payload.Set("target", libre_target);
    payload.Set("format", "text");
    if (!api_key_.empty()) {
      payload.Set("api_key", api_key_);
    }

    PostJson(endpoint_, std::string(), payload,
             base::BindOnce(&LibreTranslateSession::OnResponse,
                            base::Unretained(this), source_lang, texts.size(),
                            std::move(callback)));
  }

 private:
  void OnResponse(std::string requested_source,
                  size_t expected_count,
                  TextsCallback callback,
                  const network::SimpleURLLoader* loader,
                  std::optional<std::string> body) {
    const int status = GetHttpResponseCode(loader);
    if (!loader || loader->NetError() != net::OK || status < 200 ||
        status >= 300 || !body) {
      std::move(callback).Run(std::nullopt, requested_source,
                              MapHttpError(loader, body));
      return;
    }

    std::optional<base::DictValue> root =
        base::JSONReader::ReadDict(*body, base::JSON_PARSE_RFC);
    if (!root) {
      std::move(callback).Run(std::nullopt, requested_source,
                              TranslateErrors::TRANSLATION_ERROR);
      return;
    }

    std::vector<std::u16string> results;
    if (const base::ListValue* list = root->FindList("translatedText")) {
      if (list->size() != expected_count) {
        std::move(callback).Run(std::nullopt, requested_source,
                                TranslateErrors::TRANSLATION_ERROR);
        return;
      }
      results.reserve(expected_count);
      for (const base::Value& item : *list) {
        if (!item.is_string()) {
          std::move(callback).Run(std::nullopt, requested_source,
                                  TranslateErrors::TRANSLATION_ERROR);
          return;
        }
        results.push_back(base::UTF8ToUTF16(item.GetString()));
      }
    } else if (expected_count == 1) {
      const std::string* single = root->FindString("translatedText");
      if (!single) {
        std::move(callback).Run(std::nullopt, requested_source,
                                TranslateErrors::TRANSLATION_ERROR);
        return;
      }
      results.push_back(base::UTF8ToUTF16(*single));
    } else {
      std::move(callback).Run(std::nullopt, requested_source,
                              TranslateErrors::TRANSLATION_ERROR);
      return;
    }

    std::string detected_source;
    if (const base::DictValue* detected = root->FindDict("detectedLanguage")) {
      if (const std::string* lang = detected->FindString("language")) {
        detected_source = FromLibreTranslateLang(*lang);
      }
    } else if (const base::ListValue* detected_list =
                   root->FindList("detectedLanguage")) {
      for (const base::Value& entry : *detected_list) {
        if (const base::DictValue* dict = entry.GetIfDict()) {
          if (const std::string* lang = dict->FindString("language")) {
            detected_source = FromLibreTranslateLang(*lang);
            if (!detected_source.empty()) {
              break;
            }
          }
        }
      }
    }

    const std::string final_source =
        IsAutoLanguage(requested_source) ? detected_source : requested_source;
    std::move(callback).Run(std::move(results), final_source,
                            TranslateErrors::NONE);
  }

  GURL endpoint_;
  std::string api_key_;
};

class UnavailableSession : public PlainTextTranslationSession {
 public:
  UnavailableSession() = default;
  ~UnavailableSession() override = default;

 protected:
  void TranslateTexts(const std::string& source_lang,
                      const std::string& target_lang,
                      std::vector<std::u16string> texts,
                      TextsCallback callback) override {
    std::move(callback).Run(std::nullopt, source_lang,
                            TranslateErrors::INITIALIZATION_ERROR);
  }
};

}  // namespace

BlueliumTranslationProvider::BlueliumTranslationProvider() = default;
BlueliumTranslationProvider::~BlueliumTranslationProvider() = default;

bool BlueliumTranslationProvider::IsAvailable() const {
  const ProviderConfig config = ReadConfig();
  if (config.provider == "deepl") {
    return !config.deepl_api_key.empty();
  }
  if (config.provider == "libretranslate") {
    return BuildLibreTranslateEndpoint(config.libre_url).is_valid();
  }
  return false;
}

bool BlueliumTranslationProvider::SendsTextOffDevice() const {
  return true;
}

TranslationBatchLimits BlueliumTranslationProvider::GetBatchLimits() const {
  const ProviderConfig config = ReadConfig();
  if (config.provider == "deepl") {
    // DeepL allows up to 50 texts and ~128 KiB per request.
    return {.max_segments = 50, .max_characters = 8000};
  }
  if (config.provider == "libretranslate") {
    return {.max_segments = 30, .max_characters = 4000};
  }
  return TranslationProvider::GetBatchLimits();
}

std::unique_ptr<TranslationSession> BlueliumTranslationProvider::StartSession(
    const GURL& url) {
  const ProviderConfig config = ReadConfig();
  SystemNetworkContextManager* network_manager =
      g_browser_process ? g_browser_process->system_network_context_manager()
                        : nullptr;
  scoped_refptr<network::SharedURLLoaderFactory> factory =
      network_manager ? network_manager->GetSharedURLLoaderFactory() : nullptr;
  if (!factory) {
    return std::make_unique<UnavailableSession>();
  }

  if (config.provider == "deepl" && !config.deepl_api_key.empty()) {
    return std::make_unique<DeepLSession>(std::move(factory),
                                          config.deepl_api_key);
  }
  if (config.provider == "libretranslate") {
    GURL endpoint = BuildLibreTranslateEndpoint(config.libre_url);
    if (endpoint.is_valid()) {
      return std::make_unique<LibreTranslateSession>(
          std::move(factory), std::move(endpoint), config.libre_api_key);
    }
  }
  return std::make_unique<UnavailableSession>();
}

}  // namespace translate
'''

HANDLER_H = r'''// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#ifndef CHROME_BROWSER_UI_WEBUI_SETTINGS_BLUELIUM_TRANSLATE_HANDLER_H_
#define CHROME_BROWSER_UI_WEBUI_SETTINGS_BLUELIUM_TRANSLATE_HANDLER_H_

#include "base/values.h"
#include "chrome/browser/ui/webui/settings/settings_page_ui_handler.h"
#include "components/prefs/pref_change_registrar.h"

namespace settings {

// WebUI handler for Bluelium's browser-wide translation engine settings in
// Settings > Languages > Translate.
class BlueliumTranslateHandler : public SettingsPageUIHandler {
 public:
  BlueliumTranslateHandler();
  BlueliumTranslateHandler(const BlueliumTranslateHandler&) = delete;
  BlueliumTranslateHandler& operator=(const BlueliumTranslateHandler&) = delete;
  ~BlueliumTranslateHandler() override;

  // SettingsPageUIHandler:
  void RegisterMessages() override;
  void OnJavascriptAllowed() override;
  void OnJavascriptDisallowed() override;

 private:
  base::DictValue CreateConfig() const;
  void HandleGetConfig(const base::ListValue& args);
  void HandleSetConfig(const base::ListValue& args);
  void OnPrefChanged();

  PrefChangeRegistrar local_state_registrar_;
};

}  // namespace settings

#endif  // CHROME_BROWSER_UI_WEBUI_SETTINGS_BLUELIUM_TRANSLATE_HANDLER_H_
'''

HANDLER_CC = r'''// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "chrome/browser/ui/webui/settings/bluelium_translate_handler.h"

#include <string>

#include "base/functional/bind.h"
#include "base/strings/string_util.h"
#include "chrome/browser/browser_process.h"
#include "chrome/common/pref_names.h"
#include "components/prefs/pref_service.h"
#include "content/public/browser/web_ui.h"

namespace settings {

namespace {

bool IsValidProvider(const std::string& provider) {
  return provider == "none" || provider == "deepl" ||
         provider == "libretranslate";
}

std::string Trimmed(const std::string& input) {
  return std::string(base::TrimWhitespaceASCII(input, base::TRIM_ALL));
}

}  // namespace

BlueliumTranslateHandler::BlueliumTranslateHandler() = default;
BlueliumTranslateHandler::~BlueliumTranslateHandler() = default;

void BlueliumTranslateHandler::RegisterMessages() {
  web_ui()->RegisterMessageCallback(
      "getBlueliumTranslateConfig",
      base::BindRepeating(&BlueliumTranslateHandler::HandleGetConfig,
                          base::Unretained(this)));
  web_ui()->RegisterMessageCallback(
      "setBlueliumTranslateConfig",
      base::BindRepeating(&BlueliumTranslateHandler::HandleSetConfig,
                          base::Unretained(this)));
}

void BlueliumTranslateHandler::OnJavascriptAllowed() {
  PrefService* local_state =
      g_browser_process ? g_browser_process->local_state() : nullptr;
  if (!local_state) {
    return;
  }
  local_state_registrar_.Init(local_state);
  auto callback = base::BindRepeating(
      &BlueliumTranslateHandler::OnPrefChanged, base::Unretained(this));
  local_state_registrar_.Add(prefs::kBlueliumTranslateProvider, callback);
  local_state_registrar_.Add(prefs::kBlueliumTranslateDeepLApiKey, callback);
  local_state_registrar_.Add(prefs::kBlueliumTranslateLibreUrl, callback);
  local_state_registrar_.Add(prefs::kBlueliumTranslateLibreApiKey, callback);
}

void BlueliumTranslateHandler::OnJavascriptDisallowed() {
  local_state_registrar_.RemoveAll();
}

base::DictValue BlueliumTranslateHandler::CreateConfig() const {
  PrefService* local_state =
      g_browser_process ? g_browser_process->local_state() : nullptr;
  std::string provider = "none";
  std::string deepl_key;
  std::string libre_url;
  std::string libre_key;
  if (local_state) {
    provider = local_state->GetString(prefs::kBlueliumTranslateProvider);
    if (!IsValidProvider(provider)) {
      provider = "none";
    }
    deepl_key = local_state->GetString(prefs::kBlueliumTranslateDeepLApiKey);
    libre_url = local_state->GetString(prefs::kBlueliumTranslateLibreUrl);
    libre_key = local_state->GetString(prefs::kBlueliumTranslateLibreApiKey);
  }
  return base::DictValue()
      .Set("provider", provider)
      .Set("deeplApiKey", deepl_key)
      .Set("libreUrl", libre_url)
      .Set("libreApiKey", libre_key);
}

void BlueliumTranslateHandler::HandleGetConfig(const base::ListValue& args) {
  AllowJavascript();
  CHECK_EQ(args.size(), 1u);
  ResolveJavascriptCallback(args[0], CreateConfig());
}

void BlueliumTranslateHandler::HandleSetConfig(const base::ListValue& args) {
  AllowJavascript();
  if (args.size() != 1u || !args[0].is_dict()) {
    return;
  }
  PrefService* local_state =
      g_browser_process ? g_browser_process->local_state() : nullptr;
  if (!local_state) {
    return;
  }
  const base::DictValue& dict = args[0].GetDict();
  if (const std::string* provider = dict.FindString("provider")) {
    if (IsValidProvider(*provider)) {
      local_state->SetString(prefs::kBlueliumTranslateProvider, *provider);
    }
  }
  if (const std::string* deepl_key = dict.FindString("deeplApiKey")) {
    local_state->SetString(prefs::kBlueliumTranslateDeepLApiKey,
                           Trimmed(*deepl_key));
  }
  if (const std::string* libre_url = dict.FindString("libreUrl")) {
    local_state->SetString(prefs::kBlueliumTranslateLibreUrl,
                           Trimmed(*libre_url));
  }
  if (const std::string* libre_key = dict.FindString("libreApiKey")) {
    local_state->SetString(prefs::kBlueliumTranslateLibreApiKey,
                           Trimmed(*libre_key));
  }
}

void BlueliumTranslateHandler::OnPrefChanged() {
  FireWebUIListener("bluelium-translate-config-changed", CreateConfig());
}

}  // namespace settings
'''

NEW_FILES = {
    'chrome/browser/translate/bluelium_translation_provider.h': PROVIDER_H,
    'chrome/browser/translate/bluelium_translation_provider.cc': PROVIDER_CC,
    'chrome/browser/ui/webui/settings/bluelium_translate_handler.h': HANDLER_H,
    'chrome/browser/ui/webui/settings/bluelium_translate_handler.cc': HANDLER_CC,
}

EDITS = [
    # --- Activer kHeliumTranslate par défaut (inactif sans moteur configuré) -
    (
        'components/translate/core/common/translate_features.cc',
        'BASE_FEATURE(kHeliumTranslate, base::FEATURE_DISABLED_BY_DEFAULT);\n',
        'BASE_FEATURE(kHeliumTranslate, base::FEATURE_ENABLED_BY_DEFAULT);\n',
    ),
    # --- Masquer l'entrée « Traduire » du menu principal sans moteur prêt ----
    (
        'chrome/browser/ui/toolbar/app_menu_model.cc',
        '  if (translate::HasTranslationProvider()) {\n'
        '    AddItemWithStringIdAndVectorIcon(this, IDC_SHOW_TRANSLATE,\n',
        '  if (translate::GetTranslationProvider()) {\n'
        '    AddItemWithStringIdAndVectorIcon(this, IDC_SHOW_TRANSLATE,\n',
    ),
    # --- Préférences globales (local_state) : bluelium.translate.* -----------
    (
        'chrome/common/pref_names.h',
        'inline constexpr char kHeliumCrashReportingMode[] =\n'
        '    "helium.crash_reporting.mode";\n',
        'inline constexpr char kHeliumCrashReportingMode[] =\n'
        '    "helium.crash_reporting.mode";\n\n'
        '// Bluelium : moteur de traduction des pages (local_state, commun aux profils).\n'
        'inline constexpr char kBlueliumTranslateProvider[] =\n'
        '    "bluelium.translate.provider";\n'
        'inline constexpr char kBlueliumTranslateDeepLApiKey[] =\n'
        '    "bluelium.translate.deepl_api_key";\n'
        'inline constexpr char kBlueliumTranslateLibreUrl[] =\n'
        '    "bluelium.translate.libretranslate_url";\n'
        'inline constexpr char kBlueliumTranslateLibreApiKey[] =\n'
        '    "bluelium.translate.libretranslate_api_key";\n',
    ),
    (
        'chrome/browser/prefs/browser_prefs.cc',
        '  registry->RegisterIntegerPref(\n'
        '      prefs::kHeliumCrashReportingMode,\n'
        '      static_cast<int>(helium::CrashReportingMode::kAsk));\n',
        '  registry->RegisterIntegerPref(\n'
        '      prefs::kHeliumCrashReportingMode,\n'
        '      static_cast<int>(helium::CrashReportingMode::kAsk));\n'
        '  // Bluelium : moteur de traduction des pages (désactivé par défaut).\n'
        '  registry->RegisterStringPref(prefs::kBlueliumTranslateProvider, "none");\n'
        '  registry->RegisterStringPref(prefs::kBlueliumTranslateDeepLApiKey,\n'
        '                               std::string());\n'
        '  registry->RegisterStringPref(prefs::kBlueliumTranslateLibreUrl,\n'
        '                               std::string());\n'
        '  registry->RegisterStringPref(prefs::kBlueliumTranslateLibreApiKey,\n'
        '                               std::string());\n',
    ),
    # --- Compilation et enregistrement du TranslationProvider Bluelium -------
    (
        'chrome/browser/translate/BUILD.gn',
        '  public = [\n'
        '    "chrome_translate_client.h",\n',
        '  public = [\n'
        '    "bluelium_translation_provider.h",\n'
        '    "chrome_translate_client.h",\n',
    ),
    (
        'chrome/browser/translate/BUILD.gn',
        '  sources = [\n'
        '    "chrome_translate_client.cc",\n',
        '  sources = [\n'
        '    "bluelium_translation_provider.cc",\n'
        '    "chrome_translate_client.cc",\n',
    ),
    (
        'chrome/browser/translate/BUILD.gn',
        '    "//services/metrics/public/cpp:ukm_builders",\n',
        '    "//net",\n'
        '    "//services/metrics/public/cpp:ukm_builders",\n'
        '    "//services/network/public/cpp",\n'
        '    "//services/network/public/mojom",\n',
    ),
    (
        'chrome/browser/chrome_browser_main.cc',
        '#include "chrome/browser/translate/translate_service.h"\n',
        '#include "chrome/browser/translate/bluelium_translation_provider.h"\n'
        '#include "chrome/browser/translate/translate_service.h"\n'
        '#include "components/translate/core/browser/translation_provider.h"\n',
    ),
    (
        'chrome/browser/chrome_browser_main.cc',
        '  media::AudioManager::SetGlobalAppName(\n'
        '      l10n_util::GetStringUTF8(IDS_SHORT_PRODUCT_NAME));\n',
        '  media::AudioManager::SetGlobalAppName(\n'
        '      l10n_util::GetStringUTF8(IDS_SHORT_PRODUCT_NAME));\n\n'
        '  // Bluelium : enregistrer le moteur de traduction avant la création\n'
        '  // des profils (inactif tant qu\'aucun service n\'est configuré).\n'
        '  translate::RegisterTranslationProvider(\n'
        '      std::make_unique<translate::BlueliumTranslationProvider>());\n',
    ),
    # --- Handler WebUI Paramètres › Langues › Traduction ---------------------
    (
        'chrome/browser/ui/webui/settings/BUILD.gn',
        '    "helium_crash_reporting_handler.h",\n',
        '    "bluelium_translate_handler.h",\n'
        '    "helium_crash_reporting_handler.h",\n',
    ),
    (
        'chrome/browser/ui/webui/settings/BUILD.gn',
        '    "helium_crash_reporting_handler.cc",\n',
        '    "bluelium_translate_handler.cc",\n'
        '    "helium_crash_reporting_handler.cc",\n',
    ),
    (
        'chrome/browser/ui/webui/settings/settings_ui.cc',
        '#include "chrome/browser/ui/webui/settings/helium_crash_reporting_handler.h"\n',
        '#include "chrome/browser/ui/webui/settings/bluelium_translate_handler.h"\n'
        '#include "chrome/browser/ui/webui/settings/helium_crash_reporting_handler.h"\n',
    ),
    (
        'chrome/browser/ui/webui/settings/settings_ui.cc',
        '  AddSettingsPageUIHandler(std::make_unique<HeliumCrashReportingHandler>());\n',
        '  AddSettingsPageUIHandler(std::make_unique<HeliumCrashReportingHandler>());\n'
        '  AddSettingsPageUIHandler(std::make_unique<BlueliumTranslateHandler>());\n',
    ),
    # --- Chaînes localisées (français / anglais par défaut) ------------------
    (
        'chrome/browser/ui/webui/settings/settings_localized_strings_provider.cc',
        '  html_source->AddBoolean("enableHeliumTranslate",\n'
        '                          translate::HasTranslationProvider());\n',
        '  html_source->AddBoolean("enableHeliumTranslate",\n'
        '                          translate::HasTranslationProvider());\n'
        '  {\n'
        '    const bool fr =\n'
        '        g_browser_process &&\n'
        '        g_browser_process->GetApplicationLocale().starts_with("fr");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateProviderLabel",\n'
        '        fr ? "Moteur de traduction" : "Translation engine");\n'
        '    html_source->AddString("blueliumTranslateProviderNone",\n'
        '                           fr ? "Aucun" : "None");\n'
        '    html_source->AddString("blueliumTranslateProviderDeepL", "DeepL");\n'
        '    html_source->AddString("blueliumTranslateProviderLibre",\n'
        '                           "LibreTranslate");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateProviderPrivacyNote",\n'
        '        fr ? "Le texte des pages traduites est envoyé à ce service."\n'
        '           : "Text from translated pages is sent to this service.");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateDeepLKeyLabel",\n'
        '        fr ? "Clé d’API DeepL" : "DeepL API key");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateDeepLKeyPlaceholder",\n'
        '        "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx:fx");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateLibreUrlLabel",\n'
        '        fr ? "Adresse du serveur LibreTranslate"\n'
        '           : "LibreTranslate server URL");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateLibreUrlPlaceholder",\n'
        '        "https://libretranslate.com");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateLibreKeyLabel",\n'
        '        fr ? "Clé d’API (facultative)" : "API key (optional)");\n'
        '    html_source->AddString(\n'
        '        "blueliumTranslateLibreKeyPlaceholder",\n'
        '        fr ? "Facultative" : "Optional");\n'
        '  }\n',
    ),
    # --- Interface Paramètres › Langues › Traduction (Lit) -------------------
    (
        'chrome/browser/resources/settings/languages_page/translate_page.html.ts',
        '<settings-section page-title="$i18n{translatePageTitle}">\n'
        '  <settings-toggle-button id="offerTranslateOtherLanguages"\n',
        '<settings-section page-title="$i18n{translatePageTitle}">\n'
        '<div class="cr-row first">\n'
        '  <div class="flex cr-padded-text">\n'
        '    <div id="blueliumTranslateProviderLabel">\n'
        '      $i18n{blueliumTranslateProviderLabel}\n'
        '    </div>\n'
        '    <div class="secondary">\n'
        '      $i18n{blueliumTranslateProviderPrivacyNote}\n'
        '    </div>\n'
        '  </div>\n'
        '  <select id="blueliumTranslateProvider" class="md-select"\n'
        '      aria-labelledby="blueliumTranslateProviderLabel"\n'
        '      @change="${this.onBlueliumTranslateProviderChange_}">\n'
        '    <option value="none"\n'
        '        ?selected="${this.blueliumTranslateProvider_ === \'none\'}">\n'
        '      $i18n{blueliumTranslateProviderNone}\n'
        '    </option>\n'
        '    <option value="deepl"\n'
        '        ?selected="${this.blueliumTranslateProvider_ === \'deepl\'}">\n'
        '      $i18n{blueliumTranslateProviderDeepL}\n'
        '    </option>\n'
        '    <option value="libretranslate"\n'
        '        ?selected="${this.blueliumTranslateProvider_ === \'libretranslate\'}">\n'
        '      $i18n{blueliumTranslateProviderLibre}\n'
        '    </option>\n'
        '  </select>\n'
        '</div>\n'
        '${this.blueliumTranslateProvider_ === \'deepl\' ? html`\n'
        '  <div class="cr-row continuation">\n'
        '    <cr-input id="blueliumDeepLApiKey" class="flex" type="password"\n'
        '        label="$i18n{blueliumTranslateDeepLKeyLabel}"\n'
        '        placeholder="$i18n{blueliumTranslateDeepLKeyPlaceholder}"\n'
        '        .value="${this.blueliumDeepLApiKey_}"\n'
        '        spellcheck="false"\n'
        '        @value-changed="${this.onBlueliumDeepLApiKeyValueChanged_}">\n'
        '    </cr-input>\n'
        '  </div>\n'
        '` : \'\'}\n'
        '${this.blueliumTranslateProvider_ === \'libretranslate\' ? html`\n'
        '  <div class="cr-row continuation">\n'
        '    <cr-input id="blueliumLibreUrl" class="flex" type="url"\n'
        '        label="$i18n{blueliumTranslateLibreUrlLabel}"\n'
        '        placeholder="$i18n{blueliumTranslateLibreUrlPlaceholder}"\n'
        '        .value="${this.blueliumLibreUrl_}"\n'
        '        spellcheck="false"\n'
        '        @value-changed="${this.onBlueliumLibreUrlValueChanged_}">\n'
        '    </cr-input>\n'
        '  </div>\n'
        '  <div class="cr-row continuation">\n'
        '    <cr-input id="blueliumLibreApiKey" class="flex" type="password"\n'
        '        label="$i18n{blueliumTranslateLibreKeyLabel}"\n'
        '        placeholder="$i18n{blueliumTranslateLibreKeyPlaceholder}"\n'
        '        .value="${this.blueliumLibreApiKey_}"\n'
        '        spellcheck="false"\n'
        '        @value-changed="${this.onBlueliumLibreApiKeyValueChanged_}">\n'
        '    </cr-input>\n'
        '  </div>\n'
        '` : \'\'}\n'
        '  <settings-toggle-button id="offerTranslateOtherLanguages" class="hr"\n',
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        "import 'chrome://resources/cr_elements/cr_icon_button/cr_icon_button.js';\n",
        "import 'chrome://resources/cr_elements/cr_icon_button/cr_icon_button.js';\n"
        "import 'chrome://resources/cr_elements/cr_input/cr_input.js';\n",
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        "import {I18nMixinLit} from 'chrome://resources/cr_elements/i18n_mixin_lit.js';\n",
        "import {I18nMixinLit} from 'chrome://resources/cr_elements/i18n_mixin_lit.js';\n"
        "import {WebUiListenerMixinLit} from 'chrome://resources/cr_elements/web_ui_listener_mixin_lit.js';\n"
        "import {sendWithPromise} from 'chrome://resources/js/cr.js';\n",
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        'const SettingsTranslatePageElementBase =\n'
        '    PrefServiceObserverMixinLit(I18nMixinLit(CrLitElement));\n',
        'interface BlueliumTranslateConfig {\n'
        '  provider: string;\n'
        '  deeplApiKey: string;\n'
        '  libreUrl: string;\n'
        '  libreApiKey: string;\n'
        '}\n\n'
        'const SettingsTranslatePageElementBase =\n'
        '    PrefServiceObserverMixinLit(WebUiListenerMixinLit(I18nMixinLit(CrLitElement)));\n',
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        '      addLanguagesDialogLanguages_: {type: Array},\n'
        '      translateEnabledPref_: {type: Object},\n',
        '      addLanguagesDialogLanguages_: {type: Array},\n'
        '      translateEnabledPref_: {type: Object},\n'
        '      blueliumTranslateProvider_: {type: String},\n'
        '      blueliumDeepLApiKey_: {type: String},\n'
        '      blueliumLibreUrl_: {type: String},\n'
        '      blueliumLibreApiKey_: {type: String},\n',
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        '  protected accessor addLanguagesDialogLanguages_:\n'
        '      chrome.languageSettingsPrivate.Language[] = [];\n',
        '  protected accessor addLanguagesDialogLanguages_:\n'
        '      chrome.languageSettingsPrivate.Language[] = [];\n'
        '  protected accessor blueliumTranslateProvider_: string = \'none\';\n'
        '  protected accessor blueliumDeepLApiKey_: string = \'\';\n'
        '  protected accessor blueliumLibreUrl_: string = \'\';\n'
        '  protected accessor blueliumLibreApiKey_: string = \'\';\n',
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        '    this.mirrorPrefs({\n'
        '      \'translate.enabled\': \'translateEnabledPref_\',\n'
        '    });\n',
        '    this.mirrorPrefs({\n'
        '      \'translate.enabled\': \'translateEnabledPref_\',\n'
        '    });\n\n'
        '    this.addWebUiListener(\n'
        '        \'bluelium-translate-config-changed\',\n'
        '        (config: BlueliumTranslateConfig) =>\n'
        '            this.applyBlueliumTranslateConfig_(config));\n'
        '    sendWithPromise<BlueliumTranslateConfig>(\'getBlueliumTranslateConfig\')\n'
        '        .then(config => this.applyBlueliumTranslateConfig_(config));\n',
    ),
    (
        'chrome/browser/resources/settings/languages_page/translate_page.ts',
        '  protected onTargetLanguageChange_() {\n',
        '  private applyBlueliumTranslateConfig_(config: BlueliumTranslateConfig) {\n'
        '    this.blueliumTranslateProvider_ = config.provider || \'none\';\n'
        '    this.blueliumDeepLApiKey_ = config.deeplApiKey || \'\';\n'
        '    this.blueliumLibreUrl_ = config.libreUrl || \'\';\n'
        '    this.blueliumLibreApiKey_ = config.libreApiKey || \'\';\n'
        '  }\n\n'
        '  protected onBlueliumTranslateProviderChange_(e: Event) {\n'
        '    const provider = (e.target as HTMLSelectElement).value;\n'
        '    this.blueliumTranslateProvider_ = provider;\n'
        '    chrome.send(\'setBlueliumTranslateConfig\', [{provider}]);\n'
        '  }\n\n'
        '  protected onBlueliumDeepLApiKeyValueChanged_(e: CustomEvent<{value: string}>) {\n'
        '    const deeplApiKey = e.detail.value;\n'
        '    if (deeplApiKey === this.blueliumDeepLApiKey_) {\n'
        '      return;\n'
        '    }\n'
        '    this.blueliumDeepLApiKey_ = deeplApiKey;\n'
        '    chrome.send(\'setBlueliumTranslateConfig\', [{deeplApiKey}]);\n'
        '  }\n\n'
        '  protected onBlueliumLibreUrlValueChanged_(e: CustomEvent<{value: string}>) {\n'
        '    const libreUrl = e.detail.value;\n'
        '    if (libreUrl === this.blueliumLibreUrl_) {\n'
        '      return;\n'
        '    }\n'
        '    this.blueliumLibreUrl_ = libreUrl;\n'
        '    chrome.send(\'setBlueliumTranslateConfig\', [{libreUrl}]);\n'
        '  }\n\n'
        '  protected onBlueliumLibreApiKeyValueChanged_(e: CustomEvent<{value: string}>) {\n'
        '    const libreApiKey = e.detail.value;\n'
        '    if (libreApiKey === this.blueliumLibreApiKey_) {\n'
        '      return;\n'
        '    }\n'
        '    this.blueliumLibreApiKey_ = libreApiKey;\n'
        '    chrome.send(\'setBlueliumTranslateConfig\', [{libreApiKey}]);\n'
        '  }\n\n'
        '  protected onTargetLanguageChange_() {\n',
    ),
]
