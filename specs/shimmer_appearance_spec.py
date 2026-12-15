"""Bluelium : favicons du profil et suivi du thème natif dans Shimmer.

S'applique après shimmer-sessions. Shimmer est une WebUI, pas une extension :
les icônes passent par FaviconService, sans permission d'hôte ni lecture réseau.
Les PNG en data: restent lisibles par les canvas (analyse et teinte des icônes),
contrairement aux images chrome://favicon2 d'une autre origine.
"""

UI = 'chrome/browser/ui/webui/new_tab_page/glyphe_shimmer_ui.cc'
JS = 'third_party/shimmer/assets/index-DwBHeBUD.js'
NEW_FILES = {}

PERMISSIONS = r'''  // Bluelium : le réglage contrôle les icônes locales, sans accès aux sites.
  const iconKey = 'bluelium-native-favicons';
  const iconsEnabled = () => {
    try { return localStorage.getItem(iconKey) !== 'off'; } catch { return true; }
  };
  const event = () => {
    const listeners = new Set();
    return {
      addListener: (fn) => listeners.add(fn),
      removeListener: (fn) => listeners.delete(fn),
      hasListener: (fn) => listeners.has(fn),
      emit: (value) => { for (const fn of listeners) fn(value); },
    };
  };
  const added = event();
  const removed = event();
  const supported = (request) => !!(request && !request.origins?.length &&
      request.permissions?.length && request.permissions.every(
          (name) => ['favicon', 'topSites', 'sessions'].includes(name)));
  const granted = (request) => supported(request) &&
      (!request.permissions.includes('favicon') || iconsEnabled());
  const setIcons = (enabled) => {
    try { localStorage.setItem(iconKey, enabled ? 'on' : 'off'); } catch {}
    (iconsEnabled() ? added : removed).emit({permissions: ['favicon']});
  };
  chrome.permissions = {
    contains: async (request) => granted(request),
    request: async (request) => {
      if (!supported(request)) return false;
      if (request.permissions.includes('favicon')) setIcons(true);
      return granted(request);
    },
    remove: async (request) => {
      if (!supported(request) || request.permissions.length !== 1 ||
          request.permissions[0] !== 'favicon') return false;
      setIcons(false);
      return !iconsEnabled();
    },
    onAdded: added,
    onRemoved: removed,
  };
  window.addEventListener('storage', (event) => {
    if (event.key === iconKey || event.key === null) {
      (iconsEnabled() ? added : removed).emit({permissions: ['favicon']});
    }
  });
  // Bluelium : pont privé de la page interne, sans simuler une extension.
  window.glypheBrowser = {
    getTheme: () => call('glypheTheme'),
    getFavicon: (url) => iconsEnabled() ? call('glypheFavicon', url) : Promise.resolve(''),
  };
  const previousListener = window.cr.webUIListenerCallback;
  window.cr.webUIListenerCallback = (name, ...args) => {
    if (name === 'glyphe-theme-changed') {
      window.dispatchEvent(new Event(name));
    } else if (previousListener) {
      previousListener(name, ...args);
    }
  };'''

THEME = '''// Bluelium : couleurs réellement calculées par le navigateur (Prism,
// accent libre, OLED et nuit), plutôt qu'une seconde palette Material.
base::DictValue GlypheShimmerTheme(Profile* profile,
                                  const ui::ColorProvider& provider) {
  // Les jetons translucides (ceux de la Nuit) sont posés sur la surface :
  // sans alpha, Red(0x29) devenait un rouge plein dans le fond d'étoiles.
  const SkColor surface = provider.GetColor(ui::kColorSysSurface);
  const auto hex = [surface](SkColor color) {
    color = color_utils::GetResultingPaintColor(color, surface);
    return base::StringPrintf("#%02x%02x%02x", SkColorGetR(color),
                              SkColorGetG(color), SkColorGetB(color));
  };
  SkColor seed = ui::kGlyphePrismSeed;
  if (const ThemeService* theme = ThemeServiceFactory::GetForProfile(profile);
      theme && !theme->GetIsGrayscale() && theme->GetUserColor()) {
    seed = *theme->GetUserColor();
  }
  base::DictValue result;
  result.Set("seed", hex(seed));
  // Prism (bleu par défaut) : Shimmer garde ses propres couleurs, comme
  // sans « Couleur du navigateur » ; seul le mode clair ou sombre suit.
  result.Set("shimmerDefault", seed == ui::kGlyphePrismSeed &&
                                   !ui::IsGlypheOled() &&
                                   !ui::IsGlypheRedNight());
  result.Set("dark", color_utils::IsDark(provider.GetColor(ui::kColorSysSurface)));
  base::DictValue colors;
  const auto add = [&](const char* name, ui::ColorId id) {
    colors.Set(name, hex(provider.GetColor(id)));
  };
  add("--bg-surface", ui::kColorSysSurface);
  add("--background", ui::kColorSysSurface);
  add("--primary", ui::kColorSysOnSurface);
  add("--secondary", ui::kColorSysOnSurfaceVariant);
  add("--tertiary", ui::kColorSysOutline);
  add("--white", ui::kColorSysOnPrimary);
  add("--helium-blue", ui::kColorSysPrimary);
  add("--helium-blue-hover", ui::kColorSysPrimary);
  add("--helium-blue-press", ui::kColorSysPrimary);
  add("--helium-elevated", ui::kColorSysPrimary);
  add("--tooltip-bg", ui::kColorSysSurfaceContainerHigh);
  add("--bg-gradient-start", ui::kColorSysSurfaceContainerLow);
  add("--bg-gradient-end", ui::kColorSysPrimaryContainer);
  add("--intro-gradient-start", ui::kColorSysSurfaceContainerLow);
  add("--intro-gradient-end", ui::kColorSysPrimaryContainer);
  add("--stars-top", ui::kColorSysSurfaceContainerLowest);
  add("--stars-bottom", ui::kColorSysPrimaryContainer);
  add("--star-color", ui::kColorSysOnPrimaryContainer);
  if (ui::IsGlypheRedNight()) {
    // Nuit : ciel noir comme en OLED, étoiles rouges atténuées.
    const SkColor red = ui::GlypheRedNightColor();
    colors.Set("--stars-top", hex(SK_ColorBLACK));
    colors.Set("--stars-bottom", hex(SkColorSetA(red, 0x1a)));
    colors.Set("--star-color", hex(SkColorSetA(red, 0xb0)));
  }
  result.Set("colors", std::move(colors));
  return result;
}

'''

METHODS = '''  // Bluelium : observer le fournisseur de la fenêtre couvre aussi le mode
  // système et les mises à jour différées des couleurs après Personnaliser.
  void OnColorProviderChanged() override {
    if (web_contents() && IsJavascriptAllowed()) {
      FireWebUIListener("glyphe-theme-changed");
    }
  }

  void OnJavascriptDisallowed() override {
    favicon_tasks_.TryCancelAll();
    weak_factory_.InvalidateWeakPtrs();
  }

  void HandleTheme(const base::ListValue& args) {
    if (args.size() != 1 || !args[0].is_string()) {
      return;
    }
    AllowJavascript();
    ResolveJavascriptCallback(
        args[0], GlypheShimmerTheme(profile_, web_contents()->GetColorProvider()));
  }

  // Bluelium : consultation de la base locale uniquement, aucun fetch du site.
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
  }

'''

EDITS = [
    (UI, '#include "base/memory/raw_ptr.h"\n',
     '#include "base/memory/raw_ptr.h"\n'
     '#include "base/base64.h"\n'
     '#include "base/task/cancelable_task_tracker.h"\n'
     '#include "chrome/browser/favicon/favicon_service_factory.h"\n'
     '#include "components/favicon/core/favicon_service.h"\n'
     '#include "content/public/browser/web_contents.h"\n'
     '#include "content/public/browser/web_contents_observer.h"\n'
     '#include "ui/color/color_id.h"\n'
     '#include "ui/color/color_provider.h"\n'
     '#include "ui/color/glyphe_red_night.h"\n'
     '#include "ui/gfx/color_utils.h"\n'),
    (UI, '// Bluelium : API d\'extension attendues par Shimmer (voir glyphe-shim.js).\n',
     THEME + '// Bluelium : API d\'extension attendues par Shimmer (voir glyphe-shim.js).\n'),
    (UI, '''  // Seules les permissions d'API sont « accordées » : pas d'accès aux sites.
  const granted = (request) => !!(request && request.permissions &&
                                  !(request.origins && request.origins.length));
  chrome.permissions = {
    contains: async (request) => granted(request),
    request: async (request) => granted(request),
    onAdded: events,
    onRemoved: events,
  };''', PERMISSIONS),
    (UI, 'class GlypheShimmerHandler : public content::WebUIMessageHandler {',
     'class GlypheShimmerHandler : public content::WebUIMessageHandler,\n'
     '                             public content::WebContentsObserver {'),
    (UI, '  void RegisterMessages() override {\n',
     '  void RegisterMessages() override {\n'
     '    Observe(web_ui()->GetWebContents());\n'
     '    web_ui()->RegisterMessageCallback(\n'
     '        "glypheTheme",\n'
     '        base::BindRepeating(&GlypheShimmerHandler::HandleTheme,\n'
     '                            base::Unretained(this)));\n'
     '    web_ui()->RegisterMessageCallback(\n'
     '        "glypheFavicon",\n'
     '        base::BindRepeating(&GlypheShimmerHandler::HandleFavicon,\n'
     '                            base::Unretained(this)));\n'),
    (UI, ' private:\n  void HandleTopSites(', ' private:\n' + METHODS + '  void HandleTopSites('),
    (UI, '  raw_ptr<Profile> profile_;\n',
     '  raw_ptr<Profile> profile_;\n  base::CancelableTaskTracker favicon_tasks_;\n'),
    # Chromium 159 : dans la cible « impl » (voir shimmer_native_spec.py).
    ('chrome/browser/ui/webui/new_tab_page/BUILD.gn',
     '    # Bluelium : Shimmer (glyphe_shimmer_ui.cc).\n',
     '    # Bluelium : Shimmer (glyphe_shimmer_ui.cc).\n'
     '    "//chrome/browser/favicon",  # Bluelium : favicons locaux de Shimmer.\n'
     '    "//components/favicon/core",\n'),
    # Bluelium : remplacer la demande d'accès réseau par le réglage local.
    (JS,
   'ts={origins:[`https://*/*`,`http://*/*`]}',
   'ts={permissions:[`favicon`]}/* Bluelium : icônes locales. */'),
    (JS,
   '"./locales/en.json":uo,',
   '"./locales/en.json":{...uo,read_sites_own_hq:`Uses icons saved by the browser. Sites without a saved icon show a letter`},'),
    # Bluelium : contourner le cache vide des anciennes tentatives et les fetchs
    # réservés aux extensions ; les data: fonctionnent aussi dans les canvas.
    (JS,
   'function $p(e){let t=Np(e),n=e,r=Mp.get(n);return r||(r=(async()=>{let n=Zp()?null:await qp(e);if(n){let e=Tp+(n.s??n.l),t=await Pp(e);if(t?.src)return t;let r=await Yp(n);if(r)return await Fp(e,r),r;Qp()}let r=wp+t,i=await Pp(r),a=e=>e.src?e:rm(t);if(i&&Date.now()-i.at<Sp)return a(i);if(!await cs())return i?.src?i:rm(t);let o=await Up(t);return!o.src&&i?.src?i:(await Fp(r,o),a(o))})(),Mp.set(n,r),r)}',
   'function $p(e){return cs().then(t=>t?rm(e):{src:``,fullBleed:!1})}/* Bluelium : base locale. */'),
    (JS,
   'async function rm(e){let t={src:``,fullBleed:!1};if(typeof chrome>`u`||!chrome.runtime?.id)return t;let n=em(e);nm??=tm(em(`https://unknown.invalid/`));let[r,i]=await Promise.all([tm(n),nm]);return!r||r===i?t:{src:n,fullBleed:!1,...await Ap(n)??{}}}',
   'async function rm(e){let n=await window.glypheBrowser.getFavicon(e);return{src:n,fullBleed:!1,...(n?await Ap(n)??{}:{})}}/* Bluelium : PNG natif. */'),
    # Bluelium : garder le choix de suivi de Shimmer, mais employer les jetons
    # natifs et leur mode plutôt que la couleur du système ou du fond animé.
    (JS,
   'function es(e,t=0){let n=document.documentElement,',
   'var glypheBrowserTheme=null,glypheFollowBrowser=!1;function es(e,t=0){glypheFollowBrowser&&glypheBrowserTheme&&(e=glypheBrowserTheme.dark?`dark`:`light`);let n=document.documentElement,'),
    (JS,
   'async function Uh(){try{let e=await fetch(`glyphe-theme.json`,{cache:`no-store`});if(e.ok){let t=(await e.json()).seed;if(typeof t==`string`&&/^#[0-9a-f]{6}$/i.test(t))return t}}catch{}return null}/*Glyphe*/',
   'async function Uh(){try{let e=await window.glypheBrowser.getTheme();if(e&&/^#[0-9a-f]{6}$/i.test(e.seed)&&e.colors){glypheBrowserTheme=e;return e.seed}}catch{}return null}/* Bluelium : thème natif. */'),
    (JS,
   'function Wh(e){if(Nh?.seed!==e)return!1;',
   'function Wh(e){if(glypheFollowBrowser&&glypheBrowserTheme?.seed===e){let t=JSON.stringify(glypheBrowserTheme),n=Fh!==t,s=document.documentElement.style;es(glypheBrowserTheme.dark?`dark`:`light`);if(glypheBrowserTheme.shimmerDefault)for(let e of [...Object.keys(Mh),`--intro-gradient-start`,`--intro-gradient-end`])s.removeProperty(e);else for(let[e,t]of Object.entries(glypheBrowserTheme.colors))s.setProperty(e,t);return jh=e,Fh=t,n}if(Nh?.seed!==e)return!1;'),
    (JS,
   'async function qh(e=``){let t=await Uh(),',
   'async function qh(e=``){glypheFollowBrowser=!0;let t=await Uh(),'),
    (JS,
   'return Nh?.seed!==n&&await Ph(n),{changed:Wh(n),fromPolicy:!!t}',
   'return !glypheBrowserTheme&&Nh?.seed!==n&&await Ph(n),{changed:Wh(n),fromPolicy:!!t}/* Bluelium : palette native prioritaire. */'),
    (JS,
   'function Qh(e){return Ah.addEventListener(`change`,e),()=>Ah.removeEventListener(`change`,e)}',
   'function Qh(e){const t=()=>e();window.addEventListener(`glyphe-theme-changed`,t);Ah.addEventListener(`change`,t);return()=>{window.removeEventListener(`glyphe-theme-changed`,t);Ah.removeEventListener(`change`,t)}}/* Bluelium : suivi en direct. */'),
    (JS,
   'if(!W(i).browserTheme){F(k,null),',
   'if(!W(i).browserTheme){glypheFollowBrowser=!1;glypheBrowserTheme=null;for(let e of [`--intro-gradient-start`,`--intro-gradient-end`])document.documentElement.style.removeProperty(e);es(W(S));F(k,null),'),
    (JS,
   ':(F(k,null),$h()&&nn(Se))',
   ':(F(k,null),$h(),es(W(S)),nn(Se))/* Bluelium : restaurer le mode du fond. */'),
    (JS,
   'function $h(){let e=Fh!==``,t=document.documentElement.style;for(let e of Object.keys(Mh))t.removeProperty(e);',
   'function $h(){glypheFollowBrowser=!1;glypheBrowserTheme=null;let e=Fh!==``,t=document.documentElement.style;for(let e of [...Object.keys(Mh),`--intro-gradient-start`,`--intro-gradient-end`])t.removeProperty(e);'),
]
