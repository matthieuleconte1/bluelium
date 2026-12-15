"""Bluelium : traduction des pages hors ligne (Bergamot, modèles de Firefox).

Ajoute le moteur « Sur l'appareil » au fournisseur de translate_provider_spec,
et en fait le moteur par défaut :
- le moteur Bergamot (WebAssembly, celui de Firefox) tourne dans une page
  cachée chrome://bluelium-traduction/ ; le texte des pages ne quitte pas la
  machine, donc Helium propose la traduction automatiquement (IsOnDevice) ;
- à la première traduction d'une langue, le moteur (5 Mo) et le modèle de la
  paire (~40 Mo) sont téléchargés depuis Mozilla (Remote Settings) et vérifiés
  par SHA-256, dans <profil utilisateur>/Bluelium Traduction/ ;
- sans modèle direct, la traduction passe par l'anglais (de → en → fr) ;
- chaque segment part en un seul texte HTML : la phrase garde son contexte et
  ses liens ou mises en forme restent à leur place.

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
    TP + 'bergamot-translator.js': (HERE / 'bergamot-translator.js').read_text(),
}

PROVIDER = 'chrome/browser/translate/bluelium_translation_provider.cc'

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
     'bool BlueliumTranslationProvider::IsOnDevice() const {\n'
     '  return false;\n'
     '}\n',
     'bool BlueliumTranslationProvider::IsOnDevice() const {\n'
     '  // Bergamot : le texte reste sur la machine.\n'
     '  return ReadConfig().provider == "bergamot";\n'
     '}\n'),
    (PROVIDER,
     'TranslationBatchLimits BlueliumTranslationProvider::GetBatchLimits() const {\n'
     '  const ProviderConfig config = ReadConfig();\n',
     'TranslationBatchLimits BlueliumTranslationProvider::GetBatchLimits() const {\n'
     '  const ProviderConfig config = ReadConfig();\n'
     '  if (config.provider == "bergamot") {\n'
     '    // ~1 s de calcul par lot : la page se traduit au fil de l\'eau.\n'
     '    return {.max_segments = 40, .max_characters = 4000};\n'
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
     '             "se télécharge une fois (environ 40 Mo, depuis Mozilla)."\n'
     '           : "Page text stays on this device. Each language is "\n'
     '             "downloaded once (about 40 MB, from Mozilla).");\n'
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
    ('chrome/browser/resources/settings/languages_page/translate_page.ts',
     '  protected accessor blueliumTranslateProvider_: string = \'none\';\n',
     '  protected accessor blueliumTranslateProvider_: string = \'bergamot\';\n'),
]
