"""Bluelium : favicons haute résolution sur les raccourcis de Shimmer Tabs.

Causes corrigées :
1. Sur bureau, `FaviconDriverImpl` n'instanciait que `NON_TOUCH_16_DIP` (16/32 px) :
   on ajoute un second gestionnaire `TOUCH_LARGEST` (types `kTouchIcon`,
   `kTouchPrecomposedIcon`, `kWebManifestIcon`, disjoints de `kFavicon`) pour
   mettre en cache localement les icônes haute définition des sites visités,
   sans toucher aux favicons d'onglets ni appeler de serveur tiers.
2. `glyphe-shim.js` et Shimmer demandent la taille physique
   `round(64 * devicePixelRatio)` (128 px sur écran Retina 2×, bornée à
   [32, 256]).
3. `GlypheShimmerHandler::HandleFavicon` utilise `GetLargestRawFaviconForPageURL`
   en privilégiant `kWebManifestIcon` / `kTouchPrecomposedIcon` / `kTouchIcon`
   avant `kFavicon`, avec recherche sur l'URL exacte, puis l'origine, puis
   repli par hôte (`GetRawFaviconForPageURL(..., fallback_to_host=true)`), en
   conservant toujours le bitmap de plus grande taille.

S'applique après shimmer-appearance et shimmer-search.
"""

UI = 'chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc'
JS = 'third_party/shimmer/assets/index-DwBHeBUD.js'
DRIVER = 'components/favicon/core/favicon_driver_impl.cc'

NEW_FILES = {}

OLD_FAVICON_METHODS = '''  // Bluelium : consultation de la base locale uniquement, aucun fetch du site.
  void HandleFavicon(const base::ListValue& args) {
    if (args.size() != 2 || !args[0].is_string() || !args[1].is_string()) {
      return;
    }
    AllowJavascript();
    const GURL url(args[1].GetString());
    auto* service = FaviconServiceFactory::GetForProfile(
        profile_, ServiceAccessType::EXPLICIT_ACCESS);
    if (!service || !url.is_valid() || !url.SchemeIsHTTPOrHTTPS()) {
      ResolveJavascriptCallback(args[0], base::Value(""));
      return;
    }
    service->GetRawFaviconForPageURL(
        url, {favicon_base::IconType::kFavicon}, 64, true,
        base::BindOnce(&GlypheShimmerHandler::OnFavicon,
                       weak_factory_.GetWeakPtr(), args[0].GetString()),
        &favicon_tasks_);
  }

  void OnFavicon(const std::string& callback_id,
                 const favicon_base::FaviconRawBitmapResult& bitmap) {
    if (!IsJavascriptAllowed()) {
      return;
    }
    std::string data;
    if (bitmap.is_valid()) {
      data = "data:image/png;base64," + base::Base64Encode(*bitmap.bitmap_data);
    }
    ResolveJavascriptCallback(base::Value(callback_id), base::Value(data));
  }'''

NEW_FAVICON_METHODS = '''  // Bluelium : consultation locale haute définition (touch / manifest / favicon)
  // dimensionnée par devicePixelRatio, sans appel réseau.
  static int BitmapEdge(const favicon_base::FaviconRawBitmapResult& bitmap) {
    if (!bitmap.is_valid()) {
      return 0;
    }
    return std::max(bitmap.pixel_size.width(), bitmap.pixel_size.height());
  }

  static base::span<const favicon_base::IconTypeSet> HighResIconTypes() {
    static constexpr std::array<favicon_base::IconTypeSet, 2> kTypes = {{
        {favicon_base::IconType::kWebManifestIcon,
         favicon_base::IconType::kTouchPrecomposedIcon,
         favicon_base::IconType::kTouchIcon},
        {favicon_base::IconType::kFavicon},
    }};
    return kTypes;
  }

  void HandleFavicon(const base::ListValue& args) {
    if (args.size() < 2 || !args[0].is_string() || !args[1].is_string()) {
      return;
    }
    AllowJavascript();
    const std::string callback_id = args[0].GetString();
    const GURL url(args[1].GetString());
    int desired_size = 128;
    if (args.size() >= 3) {
      if (const auto size_int = args[2].GetIfInt()) {
        desired_size = std::clamp(*size_int, 32, 256);
      } else if (const auto size_double = args[2].GetIfDouble()) {
        desired_size =
            std::clamp(static_cast<int>(*size_double), 32, 256);
      }
    }
    auto* service = FaviconServiceFactory::GetForProfile(
        profile_, ServiceAccessType::EXPLICIT_ACCESS);
    if (!service || !url.is_valid() || !url.SchemeIsHTTPOrHTTPS()) {
      ResolveJavascriptCallback(base::Value(callback_id), base::Value(""));
      return;
    }
    service->GetLargestRawFaviconForPageURL(
        url, HighResIconTypes(), desired_size,
        base::BindOnce(&GlypheShimmerHandler::OnPageLargestFavicon,
                       weak_factory_.GetWeakPtr(), callback_id, url,
                       desired_size),
        &favicon_tasks_);
  }

  void OnPageLargestFavicon(
      const std::string& callback_id,
      const GURL& url,
      int desired_size,
      const favicon_base::FaviconRawBitmapResult& bitmap) {
    if (!IsJavascriptAllowed()) {
      return;
    }
    if (BitmapEdge(bitmap) >= desired_size) {
      OnFavicon(callback_id, bitmap);
      return;
    }
    auto* service = FaviconServiceFactory::GetForProfile(
        profile_, ServiceAccessType::EXPLICIT_ACCESS);
    const GURL origin = url.DeprecatedGetOriginAsURL();
    if (service && origin.is_valid() && origin != url) {
      service->GetLargestRawFaviconForPageURL(
          origin, HighResIconTypes(), desired_size,
          base::BindOnce(&GlypheShimmerHandler::OnOriginLargestFavicon,
                         weak_factory_.GetWeakPtr(), callback_id, url,
                         desired_size, bitmap),
          &favicon_tasks_);
      return;
    }
    OnOriginLargestFavicon(callback_id, url, desired_size, bitmap,
                           favicon_base::FaviconRawBitmapResult());
  }

  void OnOriginLargestFavicon(
      const std::string& callback_id,
      const GURL& url,
      int desired_size,
      const favicon_base::FaviconRawBitmapResult& page_bitmap,
      const favicon_base::FaviconRawBitmapResult& origin_bitmap) {
    if (!IsJavascriptAllowed()) {
      return;
    }
    const favicon_base::FaviconRawBitmapResult& best =
        BitmapEdge(origin_bitmap) > BitmapEdge(page_bitmap) ? origin_bitmap
                                                            : page_bitmap;
    if (BitmapEdge(best) >= desired_size) {
      OnFavicon(callback_id, best);
      return;
    }
    auto* service = FaviconServiceFactory::GetForProfile(
        profile_, ServiceAccessType::EXPLICIT_ACCESS);
    if (!service) {
      OnFavicon(callback_id, best);
      return;
    }
    service->GetRawFaviconForPageURL(
        url,
        {favicon_base::IconType::kWebManifestIcon,
         favicon_base::IconType::kTouchPrecomposedIcon,
         favicon_base::IconType::kTouchIcon,
         favicon_base::IconType::kFavicon},
        desired_size, /*fallback_to_host=*/true,
        base::BindOnce(&GlypheShimmerHandler::OnHostFallbackFavicon,
                       weak_factory_.GetWeakPtr(), callback_id, best),
        &favicon_tasks_);
  }

  void OnHostFallbackFavicon(
      const std::string& callback_id,
      const favicon_base::FaviconRawBitmapResult& previous_best,
      const favicon_base::FaviconRawBitmapResult& fallback_bitmap) {
    if (!IsJavascriptAllowed()) {
      return;
    }
    const favicon_base::FaviconRawBitmapResult& best =
        BitmapEdge(fallback_bitmap) > BitmapEdge(previous_best)
            ? fallback_bitmap
            : previous_best;
    OnFavicon(callback_id, best);
  }

  void OnFavicon(const std::string& callback_id,
                 const favicon_base::FaviconRawBitmapResult& bitmap) {
    if (!IsJavascriptAllowed()) {
      return;
    }
    std::string data;
    if (bitmap.is_valid()) {
      data = "data:image/png;base64," + base::Base64Encode(*bitmap.bitmap_data);
    }
    ResolveJavascriptCallback(base::Value(callback_id), base::Value(data));
  }'''

EDITS = [
    (
        DRIVER,
        '  } else {\n'
        '    handlers_.push_back(std::make_unique<FaviconHandler>(\n'
        '        favicon_service_, this, FaviconDriverObserver::NON_TOUCH_16_DIP));\n'
        '  }\n',
        '  } else {\n'
        '    handlers_.push_back(std::make_unique<FaviconHandler>(\n'
        '        favicon_service_, this, FaviconDriverObserver::NON_TOUCH_16_DIP));\n'
        '    // Bluelium : mettre aussi en cache les icônes haute définition\n'
        '    // (touch / manifest) localement pour les raccourcis Shimmer Tabs.\n'
        '    handlers_.push_back(std::make_unique<FaviconHandler>(\n'
        '        favicon_service_, this, FaviconDriverObserver::TOUCH_LARGEST));\n'
        '  }\n',
    ),
    (
        UI,
        '#include "base/base64.h"\n',
        '#include <algorithm>\n'
        '#include <array>\n'
        '#include "base/base64.h"\n'
        '#include "base/containers/span.h"\n',
    ),
    (
        UI,
        "    getFavicon: (url) => iconsEnabled() ? call('glypheFavicon', url) : Promise.resolve(''),\n",
        "    getFavicon: (url, size) => iconsEnabled()\n"
        "        ? call('glypheFavicon', url,\n"
        "               Math.min(256, Math.max(32, Math.round((size || 64) * (window.devicePixelRatio || 1)))))\n"
        "        : Promise.resolve(''),\n",
    ),
    (UI, OLD_FAVICON_METHODS, NEW_FAVICON_METHODS),
    (
        JS,
        'function em(e){let t=new URL(chrome.runtime.getURL(`/_favicon/`));'
        'return t.searchParams.set(`pageUrl`,e),t.searchParams.set(`size`,`64`),t.toString()}',
        'function em(e){let t=new URL(chrome.runtime.getURL(`/_favicon/`));'
        'let s=Math.min(256,Math.max(64,Math.round(64*(window.devicePixelRatio||1))));'
        'return t.searchParams.set(`pageUrl`,e),t.searchParams.set(`size`,String(s)),t.toString()}'
        '/* Bluelium : HiDPI */',
    ),
    (
        JS,
        'async function rm(e){let n=await window.glypheBrowser.getFavicon(e);'
        'return{src:n,fullBleed:!1,...(n?await Ap(n)??{}:{})}}/* Bluelium : PNG natif. */',
        'async function rm(e){let n=await window.glypheBrowser.getFavicon(e,64);'
        'return{src:n,fullBleed:!1,...(n?await Ap(n)??{}:{})}}/* Bluelium : PNG natif HiDPI. */',
    ),
]
