"""Bluelium : icône du moteur de recherche dans la barre d'adresse pendant la saisie.

Chromium n'affiche l'icône du moteur que pour Google ; pour les autres (Kagi,
DuckDuckGo, Brave Search…, tous ceux que propose Helium) il garde la loupe.
Pendant la saisie d'une recherche, la loupe à gauche du champ est remplacée par
le favicon du moteur utilisé (moteur par défaut, ou celui du mot-clé). Champ
vide ou favicon inconnu : la loupe reste.
"""

NEW_FILES = {}

OV = 'chrome/browser/ui/omnibox/omnibox_view.cc'

EDITS = [
    (OV,
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n',
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '    // Bluelium : favicon du moteur (Kagi, DuckDuckGo…) au lieu de la loupe,\n'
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
     '      favicon = controller()->client()->GetFaviconForKeywordSearchProvider(\n'
     '          engine, std::move(on_icon_fetched));\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n'),
]
