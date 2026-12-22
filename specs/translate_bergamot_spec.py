"""Bluelium : traduction des pages hors ligne (Bergamot, modèles de Firefox).

Ajoute le moteur « Sur l'appareil » au fournisseur de translate_provider_spec,
et en fait le moteur par défaut :
- le moteur Bergamot (WebAssembly, celui de Firefox) tourne dans une page
  cachée chrome://bluelium-traduction/ ; le texte des pages ne quitte pas la
  machine, donc Helium propose la traduction automatiquement (SendsTextOffDevice faux) ;
- à la première traduction d'une langue, le moteur (5 Mo) et le modèle de la
  paire (~40 Mo) sont téléchargés depuis le dépôt GitHub bluelium-modeles
  (copie de ceux de Firefox) et vérifiés
  par SHA-256, dans <profil utilisateur>/Bluelium Traduction/ ;
- sans modèle direct, la traduction passe par l'anglais (de → en → fr) ;
- chaque segment part en un seul texte HTML : la phrase garde son contexte et
  ses liens ou mises en forme (translate_sentences_spec) ;
- jusqu'à 4 moteurs en parallèle, un par ouvrier (ouvrier.js) ;
- les traductions restent en mémoire (8 Mo, 30 min sans usage, jamais sur
  disque) : retour en arrière, rechargement ou page du même site n'en refont
  que le texte nouveau.

Sources voisines : specs/bergamot/ (bergamot-translator.js de Firefox, MPL-2.0,
inchangé). Plateformes : Linux, macOS, Windows.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'bergamot'
CHROME = 'chrome/browser/translate/bergamot/'
TP = 'third_party/bergamot/'

NEW_FILES = {
    CHROME + 'BUILD.gn': (HERE / 'BUILD-chrome.gn').read_text(),
    CHROME + 'bluelium_bergamot.h': (HERE / 'bluelium_bergamot.h').read_text(),
    CHROME + 'bluelium_bergamot.cc': (HERE / 'bluelium_bergamot.cc').read_text(),
    TP + 'BUILD.gn': (HERE / 'BUILD.gn').read_text(),
    TP + 'README.chromium': (HERE / 'README.chromium').read_text(),
    TP + 'LICENSE': (HERE / 'LICENSE-MPL').read_text(),
    TP + 'index.html': (HERE / 'index.html').read_text(),
    TP + 'moteur.js': (HERE / 'moteur.js').read_text(),
    TP + 'ouvrier.js': (HERE / 'ouvrier.js').read_text(),
    TP + 'bergamot-translator.js': (HERE / 'bergamot-translator.js').read_text(),
}

PROVIDER = 'chrome/browser/translate/bluelium_translation_provider.cc'

# Reprise d'un build d'avant le changement (build-windows.py refresh).
REPRISE = [
    ('chrome/browser/ui/webui/settings/settings_localized_strings_provider.cc',
     '(environ 40 Mo, depuis Mozilla)', '(environ 40 Mo)'),
    ('chrome/browser/ui/webui/settings/settings_localized_strings_provider.cc',
     '(about 40 MB, from Mozilla)', '(about 40 MB)'),
]

EDITS = [
    # --- Fournisseur : le moteur « bergamot » ---------------------------------
    (PROVIDER,
     '#include "chrome/browser/net/system_network_context_manager.h"\n',
     '#include "chrome/browser/net/system_network_context_manager.h"\n'
     '#include "chrome/browser/translate/bergamot/bluelium_bergamot.h"\n'),
    (PROVIDER,
     'bool BlueliumTranslationProvider::IsAvailable() const {\n'
     '  const ProviderConfig config = ReadConfig();\n',
     'bool BlueliumTranslationProvider::IsAvailable() const {\n'
     '  const ProviderConfig config = ReadConfig();\n'
     '  if (config.provider == "bergamot") {\n'
     '    return true;\n'
     '  }\n'),
    (PROVIDER,
     'bool BlueliumTranslationProvider::SendsTextOffDevice() const {\n'
     '  return true;\n'
     '}\n',
     'bool BlueliumTranslationProvider::SendsTextOffDevice() const {\n'
     '  // Bergamot : le texte reste sur la machine.\n'
     '  return ReadConfig().provider != "bergamot";\n'
     '}\n'),
    (PROVIDER,
     'TranslationBatchLimits BlueliumTranslationProvider::GetBatchLimits() const {\n'
     '  const ProviderConfig config = ReadConfig();\n',
     'TranslationBatchLimits BlueliumTranslationProvider::GetBatchLimits() const {\n'
     '  const ProviderConfig config = ReadConfig();\n'
     '  if (config.provider == "bergamot") {\n'
     '    // Phrases entières ; l\'écran visible part seul, puis des lots\n'
     '    // d\'environ 1 s de calcul sur plusieurs cœurs.\n'
     '    return {.max_segments = 400,\n'
     '            .max_characters = 6000,\n'
     '            .whole_sentences = true};\n'
     '  }\n'),
    (PROVIDER,
     '    const GURL& url) {\n'
     '  const ProviderConfig config = ReadConfig();\n',
     '    const GURL& url) {\n'
     '  const ProviderConfig config = ReadConfig();\n'
     '  if (config.provider == "bergamot") {\n'
     '    return CreateBlueliumBergamotSession();\n'
     '  }\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.cc',
     '  return provider == "none" || provider == "deepl" ||\n',
     '  return provider == "none" || provider == "bergamot" ||\n'
     '         provider == "deepl" ||\n'),
    # --- Gestion du cache des modèles dans Paramètres ------------------------
    ('chrome/browser/ui/webui/settings/BUILD.gn',
     '    "//chrome/browser/ui/webui/settings/search/mojom",\n'
     '    "//chrome/browser/upgrade_detector",\n',
     '    "//chrome/browser/translate/bergamot",\n'
     '    "//chrome/browser/ui/webui/settings/search/mojom",\n'
     '    "//chrome/browser/upgrade_detector",\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.h',
     '#include "base/values.h"\n',
     '#include <string>\n\n'
     '#include "base/memory/weak_ptr.h"\n'
     '#include "base/values.h"\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.h',
     'namespace settings {\n',
     'namespace translate {\n'
     'struct BlueliumBergamotCacheStatus;\n'
     '}  // namespace translate\n\n'
     'namespace settings {\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.h',
     '  void HandleSetConfig(const base::ListValue& args);\n'
     '  void OnPrefChanged();\n'
     '\n'
     '  PrefChangeRegistrar local_state_registrar_;\n',
     '  void HandleSetConfig(const base::ListValue& args);\n'
     '  void HandleGetBergamotCache(const base::ListValue& args);\n'
     '  void HandleClearBergamotCache(const base::ListValue& args);\n'
     '  void ReplyBergamotCache(std::string callback_id,\n'
     '                          translate::BlueliumBergamotCacheStatus status);\n'
     '  void OnPrefChanged();\n'
     '\n'
     '  PrefChangeRegistrar local_state_registrar_;\n'
     '  base::WeakPtrFactory<BlueliumTranslateHandler> weak_factory_{this};\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.cc',
     '#include "chrome/browser/browser_process.h"\n',
     '#include "chrome/browser/browser_process.h"\n'
     '#include "chrome/browser/translate/bergamot/bluelium_bergamot.h"\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.cc',
     '  web_ui()->RegisterMessageCallback(\n'
     '      "setBlueliumTranslateConfig",\n'
     '      base::BindRepeating(&BlueliumTranslateHandler::HandleSetConfig,\n'
     '                          base::Unretained(this)));\n'
     '}\n',
     '  web_ui()->RegisterMessageCallback(\n'
     '      "setBlueliumTranslateConfig",\n'
     '      base::BindRepeating(&BlueliumTranslateHandler::HandleSetConfig,\n'
     '                          base::Unretained(this)));\n'
     '  web_ui()->RegisterMessageCallback(\n'
     '      "getBlueliumBergamotCache",\n'
     '      base::BindRepeating(&BlueliumTranslateHandler::HandleGetBergamotCache,\n'
     '                          base::Unretained(this)));\n'
     '  web_ui()->RegisterMessageCallback(\n'
     '      "clearBlueliumBergamotCache",\n'
     '      base::BindRepeating(\n'
     '          &BlueliumTranslateHandler::HandleClearBergamotCache,\n'
     '          base::Unretained(this)));\n'
     '}\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.cc',
     'void BlueliumTranslateHandler::OnJavascriptDisallowed() {\n'
     '  local_state_registrar_.RemoveAll();\n'
     '}\n',
     'void BlueliumTranslateHandler::OnJavascriptDisallowed() {\n'
     '  local_state_registrar_.RemoveAll();\n'
     '  weak_factory_.InvalidateWeakPtrs();\n'
     '}\n'),
    ('chrome/browser/ui/webui/settings/bluelium_translate_handler.cc',
     'void BlueliumTranslateHandler::OnPrefChanged() {\n',
     'void BlueliumTranslateHandler::HandleGetBergamotCache(\n'
     '    const base::ListValue& args) {\n'
     '  AllowJavascript();\n'
     '  if (args.size() != 1u || !args[0].is_string()) {\n'
     '    return;\n'
     '  }\n'
     '  translate::GetBlueliumBergamotCacheStatus(base::BindOnce(\n'
     '      &BlueliumTranslateHandler::ReplyBergamotCache,\n'
     '      weak_factory_.GetWeakPtr(), args[0].GetString()));\n'
     '}\n\n'
     'void BlueliumTranslateHandler::HandleClearBergamotCache(\n'
     '    const base::ListValue& args) {\n'
     '  AllowJavascript();\n'
     '  if (args.size() != 1u || !args[0].is_string()) {\n'
     '    return;\n'
     '  }\n'
     '  translate::ClearBlueliumBergamotCache(base::BindOnce(\n'
     '      &BlueliumTranslateHandler::ReplyBergamotCache,\n'
     '      weak_factory_.GetWeakPtr(), args[0].GetString()));\n'
     '}\n\n'
     'void BlueliumTranslateHandler::ReplyBergamotCache(\n'
     '    std::string callback_id,\n'
     '    translate::BlueliumBergamotCacheStatus status) {\n'
     '  if (!IsJavascriptAllowed()) {\n'
     '    return;\n'
     '  }\n'
     '  ResolveJavascriptCallback(\n'
     '      base::Value(callback_id),\n'
     '      base::DictValue()\n'
     '          .Set("languagePairs", status.language_pairs)\n'
     '          .Set("totalBytes", static_cast<double>(status.total_bytes)));\n'
     '}\n\n'
     'void BlueliumTranslateHandler::OnPrefChanged() {\n'),
    # Moteur par défaut : sur l'appareil.
    ('chrome/browser/prefs/browser_prefs.cc',
     '  registry->RegisterStringPref(prefs::kBlueliumTranslateProvider, "none");\n',
     '  registry->RegisterStringPref(prefs::kBlueliumTranslateProvider,\n'
     '                               "bergamot");\n'),
    # --- Compilation ----------------------------------------------------------
    ('chrome/browser/translate/BUILD.gn',
     '  deps = [\n'
     '    ":translate",\n'
     '    "//chrome/browser:browser_process",\n',
     '  deps = [\n'
     '    ":translate",\n'
     '    "//chrome/browser:browser_process",\n'
     '    "//chrome/browser/translate/bergamot",\n'),
    ('chrome/browser/ui/webui/BUILD.gn',
     '    "//chrome/browser/ui/webui/translate_internals",\n',
     '    "//chrome/browser/translate/bergamot",\n'
     '    "//chrome/browser/ui/webui/translate_internals",\n'),
    ('chrome/browser/ui/webui/chrome_web_ui_configs.cc',
     '#include "chrome/browser/ui/webui/version/version_ui.h"\n',
     '#include "chrome/browser/ui/webui/version/version_ui.h"\n'
     '#include "chrome/browser/translate/bergamot/bluelium_bergamot.h"\n'),
    ('chrome/browser/ui/webui/chrome_web_ui_configs.cc',
     '  map.AddWebUIConfig(std::make_unique<VersionUIConfig>());\n',
     '  map.AddWebUIConfig(std::make_unique<VersionUIConfig>());\n'
     '  map.AddWebUIConfig(std::make_unique<BlueliumTraductionUIConfig>());\n'),
    ('tools/gritsettings/resource_ids.spec',
     '  "<(SHARED_INTERMEDIATE_DIR)/THIS_IS_A_PLACEHOLDER.grd": {',
     '  "<(SHARED_INTERMEDIATE_DIR)/third_party/bergamot/bergamot_resources.grd": {\n'
     '    "META": {"sizes": {"includes": [20]}},\n'
     '    "includes": [11000],\n'
     '  },\n\n  "<(SHARED_INTERMEDIATE_DIR)/THIS_IS_A_PLACEHOLDER.grd": {'),
    ('chrome/chrome_paks.gni',
     '      "$root_gen_dir/third_party/pdfjs/resources/pdfjs_resources.pak",',
     '      "$root_gen_dir/third_party/pdfjs/resources/pdfjs_resources.pak",\n'
     '      "$root_gen_dir/third_party/bergamot/resources/bergamot_resources.pak",'),
    ('chrome/chrome_paks.gni',
     '      "//third_party/pdfjs",',
     '      "//third_party/pdfjs",\n      "//third_party/bergamot",'),
    # --- Réglages › Langues › Traduction ------------------------------------
    ('chrome/browser/ui/webui/settings/settings_localized_strings_provider.cc',
     '    html_source->AddString("blueliumTranslateProviderDeepL", "DeepL");\n',
     '    html_source->AddString(\n'
     '        "blueliumTranslateProviderBergamot",\n'
     '        fr ? "Sur l’appareil" : "On this device");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateProviderOfflineNote",\n'
     '        fr ? "Le texte des pages reste sur cet appareil. Chaque langue "\n'
     '             "se télécharge une fois (environ 40 Mo)."\n'
     '           : "Page text stays on this device. Each language is "\n'
     '             "downloaded once (about 40 MB).");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateModelsTitle",\n'
     '        fr ? "Modèles hors ligne" : "Offline models");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateModelsEmpty",\n'
     '        fr ? "Aucun modèle téléchargé — téléchargement automatique à la "\n'
     '             "première traduction."\n'
     '           : "No models downloaded yet — downloaded automatically on "\n'
     '             "first translation.");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateModelsOnePair",\n'
     '        fr ? "1 paire de langues sur l’appareil"\n'
     '           : "1 language pair on device");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateModelsManyPairs",\n'
     '        fr ? "paires de langues sur l’appareil"\n'
     '           : "language pairs on device");\n'
     '    html_source->AddString(\n'
     '        "blueliumTranslateModelsEngineOnly",\n'
     '        fr ? "Moteur sur l’appareil" : "Engine on device");\n'
     '    html_source->AddString("blueliumTranslateModelsUnitMb",\n'
     '                           fr ? "Mo" : "MB");\n'
     '    html_source->AddString("blueliumTranslateModelsClear",\n'
     '                           fr ? "Supprimer" : "Clear");\n'
     '    html_source->AddString("blueliumTranslateProviderDeepL", "DeepL");\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.html.ts',
     '    <div class="secondary">\n'
     '      $i18n{blueliumTranslateProviderPrivacyNote}\n'
     '    </div>\n',
     '    <div class="secondary">\n'
     '      ${this.i18n(this.blueliumTranslateProvider_ === \'bergamot\' ?\n'
     '          \'blueliumTranslateProviderOfflineNote\' :\n'
     '          \'blueliumTranslateProviderPrivacyNote\')}\n'
     '    </div>\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.html.ts',
     '      $i18n{blueliumTranslateProviderNone}\n'
     '    </option>\n',
     '      $i18n{blueliumTranslateProviderNone}\n'
     '    </option>\n'
     '    <option value="bergamot"\n'
     '        ?selected="${this.blueliumTranslateProvider_ === \'bergamot\'}">\n'
     '      $i18n{blueliumTranslateProviderBergamot}\n'
     '    </option>\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.html.ts',
     '${this.blueliumTranslateProvider_ === \'deepl\' ? html`\n',
     '${this.blueliumTranslateProvider_ === \'bergamot\' ? html`\n'
     '  <div class="cr-row continuation">\n'
     '    <div class="flex cr-padded-text">\n'
     '      <div>$i18n{blueliumTranslateModelsTitle}</div>\n'
     '      <div class="secondary">${this.blueliumBergamotSummary_()}</div>\n'
     '    </div>\n'
     '    <cr-button id="blueliumClearModels"\n'
     '        ?disabled="${this.blueliumBergamotBusy_ ||\n'
     '                     this.blueliumBergamotBytes_ <= 0}"\n'
     '        @click="${this.onBlueliumClearModelsClick_}">\n'
     '      $i18n{blueliumTranslateModelsClear}\n'
     '    </cr-button>\n'
     '  </div>\n'
     '` : \'\'}\n'
     '${this.blueliumTranslateProvider_ === \'deepl\' ? html`\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     'interface BlueliumTranslateConfig {\n',
     'interface BlueliumBergamotCache {\n'
     '  languagePairs: number;\n'
     '  totalBytes: number;\n'
     '}\n\n'
     'interface BlueliumTranslateConfig {\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     '      blueliumLibreApiKey_: {type: String},\n',
     '      blueliumLibreApiKey_: {type: String},\n'
     '      blueliumBergamotPairs_: {type: Number},\n'
     '      blueliumBergamotBytes_: {type: Number},\n'
     '      blueliumBergamotBusy_: {type: Boolean},\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     '  protected accessor blueliumTranslateProvider_: string = \'none\';\n',
     '  protected accessor blueliumTranslateProvider_: string = \'bergamot\';\n'
     '  protected accessor blueliumBergamotPairs_: number = 0;\n'
     '  protected accessor blueliumBergamotBytes_: number = 0;\n'
     '  protected accessor blueliumBergamotBusy_: boolean = false;\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     '    sendWithPromise<BlueliumTranslateConfig>(\'getBlueliumTranslateConfig\')\n'
     '        .then(config => this.applyBlueliumTranslateConfig_(config));\n',
     '    sendWithPromise<BlueliumTranslateConfig>(\'getBlueliumTranslateConfig\')\n'
     '        .then(config => this.applyBlueliumTranslateConfig_(config));\n'
     '    this.refreshBlueliumBergamotCache_();\n'),
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     '  protected onBlueliumTranslateProviderChange_(e: Event) {\n'
     '    const provider = (e.target as HTMLSelectElement).value;\n'
     '    this.blueliumTranslateProvider_ = provider;\n'
     '    chrome.send(\'setBlueliumTranslateConfig\', [{provider}]);\n'
     '  }\n',
     '  private refreshBlueliumBergamotCache_() {\n'
     '    sendWithPromise<BlueliumBergamotCache>(\'getBlueliumBergamotCache\')\n'
     '        .then(cache => {\n'
     '          this.blueliumBergamotPairs_ = cache.languagePairs || 0;\n'
     '          this.blueliumBergamotBytes_ = cache.totalBytes || 0;\n'
     '        });\n'
     '  }\n\n'
     '  protected blueliumBergamotSummary_(): string {\n'
     '    if (this.blueliumBergamotBytes_ <= 0) {\n'
     '      return this.i18n(\'blueliumTranslateModelsEmpty\');\n'
     '    }\n'
     '    const mb = Math.max(1, Math.round(\n'
     '        this.blueliumBergamotBytes_ / (1024 * 1024)));\n'
     '    const unit = this.i18n(\'blueliumTranslateModelsUnitMb\');\n'
     '    let label: string;\n'
     '    if (this.blueliumBergamotPairs_ === 1) {\n'
     '      label = this.i18n(\'blueliumTranslateModelsOnePair\');\n'
     '    } else if (this.blueliumBergamotPairs_ > 1) {\n'
     '      label = `${this.blueliumBergamotPairs_} ${\n'
     '          this.i18n(\'blueliumTranslateModelsManyPairs\')}`;\n'
     '    } else {\n'
     '      label = this.i18n(\'blueliumTranslateModelsEngineOnly\');\n'
     '    }\n'
     '    return `${label} · ${mb} ${unit}`;\n'
     '  }\n\n'
     '  protected onBlueliumClearModelsClick_() {\n'
     '    if (this.blueliumBergamotBusy_) {\n'
     '      return;\n'
     '    }\n'
     '    this.blueliumBergamotBusy_ = true;\n'
     '    sendWithPromise<BlueliumBergamotCache>(\'clearBlueliumBergamotCache\')\n'
     '        .then(cache => {\n'
     '          this.blueliumBergamotPairs_ = cache.languagePairs || 0;\n'
     '          this.blueliumBergamotBytes_ = cache.totalBytes || 0;\n'
     '        })\n'
     '        .finally(() => {\n'
     '          this.blueliumBergamotBusy_ = false;\n'
     '        });\n'
     '  }\n\n'
     '  protected onBlueliumTranslateProviderChange_(e: Event) {\n'
     '    const provider = (e.target as HTMLSelectElement).value;\n'
     '    this.blueliumTranslateProvider_ = provider;\n'
     '    chrome.send(\'setBlueliumTranslateConfig\', [{provider}]);\n'
     '    if (provider === \'bergamot\') {\n'
     '      this.refreshBlueliumBergamotCache_();\n'
     '    }\n'
     '  }\n'),
]
