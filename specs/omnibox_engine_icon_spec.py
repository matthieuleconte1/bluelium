"""Bluelium : icône du moteur de recherche dans la barre d'adresse pendant la saisie.

Pendant la saisie d'une recherche, la loupe à gauche du champ est remplacée par
le logo du moteur utilisé (moteur par défaut, ou celui du mot-clé). Champ vide :
la loupe reste.

Helium vide le `favicon_url` des moteurs préinstallés (pas de requête vers le
moteur pour son favicon, break-favicons.patch) et active les logos intégrés
(`enable_builtin_search_provider_assets`, fix-search-engine-icons.patch). Le
cache de favicons ne renvoie donc rien pour Kagi, DuckDuckGo, Brave… : on prend
le logo intégré du moteur (`IDR_SEARCH_ENGINE_<MOTEUR>_IMAGE`, celui des
réglages), et le favicon en cache seulement pour un moteur ajouté à la main.
"""

NEW_FILES = {}

OV = 'chrome/browser/ui/omnibox/omnibox_view.cc'

EDITS = [
    (OV,
     '#include "chrome/browser/ui/omnibox/omnibox_edit_model.h"\n',
     '#include "chrome/browser/ui/omnibox/omnibox_edit_model.h"\n'
     '#include "chrome/browser/resources_util.h"  // nogncheck\n'
     '#include "components/search_engines/template_url.h"\n'
     '#include "ui/base/resource/resource_bundle.h"\n'
     '#include "ui/gfx/image/image_skia.h"\n'
     '#include "ui/gfx/image/image_skia_operations.h"\n'
     '#include "skia/ext/image_operations.h"\n'),
    (OV,
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n',
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '    // Bluelium : logo du moteur (Kagi, DuckDuckGo…) au lieu de la loupe,\n'
     '    // seulement pendant la saisie.\n'
     '    if (controller()->edit_model()->user_input_in_progress() &&\n'
     '        !GetText().empty() &&\n'
     '        !(turl && turl->CreatedByEnterpriseSearchAggregatorPolicy())) {\n'
     '      const TemplateURL* engine =\n'
     '          turl ? turl\n'
     '               : controller()\n'
     '                     ->client()\n'
     '                     ->GetTemplateURLService()\n'
     '                     ->GetDefaultSearchProvider();\n'
     '      if (engine && engine->GetBaseBuiltinResourceId().has_value()) {\n'
     '        const int resource_id = ResourcesUtil::GetThemeResourceId(\n'
     '            engine->GetBuiltinImageResourceId());\n'
     '        const gfx::ImageSkia* logo =\n'
     '            resource_id > 0 ? ui::ResourceBundle::GetSharedInstance()\n'
     '                                  .GetImageSkiaNamed(resource_id)\n'
     '                            : nullptr;\n'
     '        if (logo && !logo->isNull()) {\n'
     '          return ui::ImageModel::FromImageSkia(\n'
     '              gfx::ImageSkiaOperations::CreateResizedImage(\n'
     '                  *logo, skia::ImageOperations::RESIZE_BEST,\n'
     '                  gfx::Size(dip_size, dip_size)));\n'
     '        }\n'
     '      }\n'
     '      if (engine) {\n'
     '        favicon = controller()->client()->GetFaviconForKeywordSearchProvider(\n'
     '            engine, std::move(on_icon_fetched));\n'
     '      }\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n'),
]
