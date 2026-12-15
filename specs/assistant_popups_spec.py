"""Bluelium : ouvrir les pop-ups et liens target=_blank depuis l'onglet IA.

Les vues web de l'onglet IA (`glyphe_assistant.cc`) utilisaient un
`views::WebView` nu, dont le `WebContentsDelegate` par défaut ignore
`OpenURLFromTab` et détruit les `WebContents` passés à `AddNewContents`.
Cliquer sur un lien `target=_blank` (liens de téléchargement dans un chat) ou
sur un bouton `window.open` (comme « Sign in with Google » sur claude.ai) ne
faisait donc rien.

`AssistantWebView` délègue désormais `OpenURLFromTab` et `AddNewContents` à la
fenêtre du navigateur (`BrowserWindowInterface::OpenURL` et
`BrowserWebContentsDelegate::AddNewContents`), en préservant `window.opener`
pour les pop-ups OAuth et en ouvrant les liens externes dans un nouvel onglet.

S'applique après assistant_extensions_spec.py.
"""

_CC = 'chrome/browser/ui/views/side_panel/glyphe_assistant.cc'

NEW_FILES = {}

EDITS = [
    (
        _CC,
        '#include "ui/views/controls/webview/webview.h"\n',
        '#include "chrome/browser/ui/browser_tabstrip.h"  // nogncheck\n'
        '#include "chrome/browser/ui/browser_web_contents_delegate/browser_web_contents_delegate.h"  // nogncheck\n'
        '#include "content/public/browser/navigation_controller.h"\n'
        '#include "content/public/browser/web_contents.h"\n'
        '#include "content/public/common/referrer.h"\n'
        '#include "ui/base/page_transition_types.h"\n'
        '#include "ui/base/window_open_disposition.h"\n'
        '#include "ui/views/controls/webview/webview.h"\n',
    ),
    (
        _CC,
        '// Panneau : groupe segmenté + fermeture en haut, vues web dessous.\n',
        '// Bluelium : WebView de l’onglet IA qui transmet target=_blank et\n'
        '// window.open (pop-ups OAuth, téléchargements) à la fenêtre hôte.\n'
        'class AssistantWebView : public views::WebView {\n'
        '  METADATA_HEADER(AssistantWebView, views::WebView)\n'
        '\n'
        ' public:\n'
        '  AssistantWebView(BrowserWindowInterface* browser, Profile* profile)\n'
        '      : views::WebView(profile), browser_(browser) {\n'
        '    SetAcceleratorHandling(views::WebContentsAcceleratorHandling::kEnabled);\n'
        '  }\n'
        '\n'
        '  content::WebContents* OpenURLFromTab(\n'
        '      content::WebContents* source,\n'
        '      const content::OpenURLParams& params,\n'
        '      base::OnceCallback<void(content::NavigationHandle&)>\n'
        '          navigation_handle_callback) override {\n'
        '    if (params.disposition == WindowOpenDisposition::kCurrentTab) {\n'
        '      if (!source) {\n'
        '        return nullptr;\n'
        '      }\n'
        '      base::WeakPtr<content::NavigationHandle> handle =\n'
        '          source->GetController().LoadURLWithParams(\n'
        '              content::NavigationController::LoadURLParams(params));\n'
        '      if (navigation_handle_callback && handle) {\n'
        '        std::move(navigation_handle_callback).Run(*handle);\n'
        '      }\n'
        '      return source;\n'
        '    }\n'
        '    if (!browser_) {\n'
        '      return nullptr;\n'
        '    }\n'
        '    return browser_->OpenURL(params, std::move(navigation_handle_callback));\n'
        '  }\n'
        '\n'
        '  content::WebContents* AddNewContents(\n'
        '      content::WebContents* source,\n'
        '      std::unique_ptr<content::WebContents> new_contents,\n'
        '      const GURL& target_url,\n'
        '      WindowOpenDisposition disposition,\n'
        '      const blink::mojom::WindowFeatures& window_features,\n'
        '      bool user_gesture,\n'
        '      bool* was_blocked) override {\n'
        '    if (!browser_ || !new_contents) {\n'
        '      return nullptr;\n'
        '    }\n'
        '    if (disposition == WindowOpenDisposition::kCurrentTab) {\n'
        '      disposition = WindowOpenDisposition::kNewForegroundTab;\n'
        '    }\n'
        '    if (disposition == WindowOpenDisposition::kSaveToDisk) {\n'
        '      content::OpenURLParams open_params(\n'
        '          target_url, content::Referrer(), disposition,\n'
        '          ui::PAGE_TRANSITION_LINK, /*is_renderer_initiated=*/true);\n'
        '      return browser_->OpenURL(open_params, {});\n'
        '    }\n'
        '    if (BrowserWebContentsDelegate* delegate =\n'
        '            BrowserWebContentsDelegate::From(browser_)) {\n'
        '      return delegate->AddNewContents(source, std::move(new_contents),\n'
        '                                      target_url, disposition,\n'
        '                                      window_features, user_gesture,\n'
        '                                      was_blocked);\n'
        '    }\n'
        '    return chrome::AddWebContents(\n'
        '        browser_, source, std::move(new_contents), target_url, disposition,\n'
        '        window_features, NavigateParams::WindowAction::kShowWindow,\n'
        '        user_gesture);\n'
        '  }\n'
        '\n'
        ' private:\n'
        '  raw_ptr<BrowserWindowInterface> browser_;\n'
        '};\n'
        '\n'
        'BEGIN_METADATA(AssistantWebView)\n'
        'END_METADATA\n'
        '\n'
        '// Panneau : groupe segmenté + fermeture en haut, vues web dessous.\n',
    ),
    (
        _CC,
        '      auto web_view = std::make_unique<views::WebView>(profile_);\n',
        '      auto web_view = std::make_unique<AssistantWebView>(browser_, profile_);\n',
    ),
]
