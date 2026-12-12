"""Bluelium : icône du moteur de recherche dans la barre d'adresse pendant la saisie.

Pendant la saisie d'une recherche, la loupe à gauche du champ est remplacée par
le logo du moteur utilisé (moteur par défaut, ou celui du mot-clé), dessiné en
résolution native (Retina @2x) avec des coins arrondis (`SkRRect`, rayon ~28 %
de la taille, soit 4,5 px sur 16 px) pour s'intégrer proprement dans la barre
d'adresse arrondie. Champ vide : la loupe reste.

Helium vide le `favicon_url` des moteurs préinstallés (pas de requête vers le
moteur pour son favicon, break-favicons.patch) et active les logos intégrés
(`enable_builtin_search_provider_assets`, fix-search-engine-icons.patch). On
prend le logo intégré du moteur (`IDR_SEARCH_ENGINE_<MOTEUR>_IMAGE`, celui des
réglages), et le favicon en cache (lui aussi arrondi) pour un moteur ajouté à
la main.
"""

NEW_FILES = {}

OV = 'chrome/browser/ui/omnibox/omnibox_view.cc'

EDITS = [
    (OV,
     '#include "chrome/browser/ui/omnibox/omnibox_edit_model.h"\n',
     '#include "chrome/browser/ui/omnibox/omnibox_edit_model.h"\n'
     '#include "chrome/browser/resources_util.h"  // nogncheck\n'
     '#include "components/search_engines/template_url.h"\n'
     '#include "third_party/skia/include/core/SkPath.h"\n'
     '#include "third_party/skia/include/core/SkRRect.h"\n'
     '#include "ui/base/resource/resource_bundle.h"\n'
     '#include "ui/gfx/canvas.h"\n'
     '#include "ui/gfx/geometry/rect_f.h"\n'
     '#include "ui/gfx/geometry/size_f.h"\n'
     '#include "ui/gfx/geometry/skia_conversions.h"\n'
     '#include "ui/gfx/image/canvas_image_source.h"\n'
     '#include "ui/gfx/image/image_skia.h"\n'),
    (OV,
     '// Return true if the given match uses a vector icon with a background.\n'
     'bool HasVectorIconBackground(const AutocompleteMatch& match) {\n'
     '  return match.type == omnibox::AutocompleteMatchType::kHistoryCluster ||\n'
     '         match.type == omnibox::AutocompleteMatchType::kPedal;\n'
     '}\n',
     '// Return true if the given match uses a vector icon with a background.\n'
     'bool HasVectorIconBackground(const AutocompleteMatch& match) {\n'
     '  return match.type == omnibox::AutocompleteMatchType::kHistoryCluster ||\n'
     '         match.type == omnibox::AutocompleteMatchType::kPedal;\n'
     '}\n'
     '\n'
     '// Bluelium : logo de moteur de recherche redimensionné à la volée\n'
     '// (net en @2x) et découpé en carré arrondi.\n'
     'class RoundedSearchEngineIconSource : public gfx::CanvasImageSource {\n'
     ' public:\n'
     '  RoundedSearchEngineIconSource(const gfx::ImageSkia& image,\n'
     '                                const gfx::Size& size,\n'
     '                                float radius)\n'
     '      : gfx::CanvasImageSource(size), image_(image), radius_(radius) {}\n'
     '\n'
     '  void Draw(gfx::Canvas* canvas) override {\n'
     '    if (image_.isNull() || size().IsEmpty()) {\n'
     '      return;\n'
     '    }\n'
     '    const gfx::RectF bounds(gfx::SizeF(size()));\n'
     '    canvas->Save();\n'
     '    canvas->ClipPath(SkPath::RRect(SkRRect::MakeRectXY(\n'
     '                         gfx::RectFToSkRect(bounds), radius_, radius_)),\n'
     '                     /*do_anti_alias=*/true);\n'
     '    const gfx::Size src_size = image_.size();\n'
     '    canvas->DrawImageInt(image_, 0, 0, src_size.width(), src_size.height(),\n'
     '                         0, 0, size().width(), size().height(),\n'
     '                         /*filter=*/true);\n'
     '    canvas->Restore();\n'
     '  }\n'
     '\n'
     ' private:\n'
     '  gfx::ImageSkia image_;\n'
     '  float radius_;\n'
     '};\n'
     '\n'
     'gfx::ImageSkia MakeRoundedSearchEngineIcon(const gfx::ImageSkia& image,\n'
     '                                           int dip_size) {\n'
     '  const float radius = std::max(4.0f, static_cast<float>(dip_size) * 0.28f);\n'
     '  return gfx::CanvasImageSource::MakeImageSkia<RoundedSearchEngineIconSource>(\n'
     '      image, gfx::Size(dip_size, dip_size), radius);\n'
     '}\n'),
    (OV,
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n',
     '        return ui::ImageModel::FromImage(icon);\n'
     '      }\n'
     '    }\n'
     '    // Bluelium : logo arrondi du moteur (Kagi, DuckDuckGo…) au lieu de\n'
     '    // la loupe, seulement pendant la saisie.\n'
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
     '              MakeRoundedSearchEngineIcon(*logo, dip_size));\n'
     '        }\n'
     '      }\n'
     '      if (engine) {\n'
     '        favicon = controller()->client()->GetFaviconForKeywordSearchProvider(\n'
     '            engine, std::move(on_icon_fetched));\n'
     '        if (!favicon.IsEmpty()) {\n'
     '          return ui::ImageModel::FromImageSkia(\n'
     '              MakeRoundedSearchEngineIcon(favicon.AsImageSkia(), dip_size));\n'
     '        }\n'
     '      }\n'
     '    }\n'
     '\n'
     '  } else if (match.type != omnibox::AutocompleteMatchType::kHistoryCluster) {\n'),
]
