"""Bluelium : ouvrir l'extension Claude ou ChatGPT depuis l'onglet IA.

Dans l'en-tête de l'onglet IA, à gauche du bouton de fermeture, un bouton
« pièce de puzzle » apparaît quand Claude ou ChatGPT est affiché (Gemini et
Le Chat n'ont pas d'extension officielle, le bouton est masqué) :

- extension installée et activée : même effet qu'un clic sur son icône dans la
  barre d'outils (panneau latéral de l'extension, popup ou action) ;
- sinon : sa fiche sur le Chrome Web Store, dans un onglet.

Extensions : Claude `fcoeoabgfenejglbffodgkkbkcdhcgfn`, ChatGPT
`hehggadaopoacecdllhhajmbjkdcmajg` (voir docs/connexion-ia.md). L'infobulle
suit l'état de l'extension (installée ou non) grâce à un observateur du
registre d'extensions.

S'applique sur le résultat de assistant_tabs_contrast_spec.py.
"""
NEW_FILES = {}
_CC = 'chrome/browser/ui/views/side_panel/glyphe_assistant.cc'
EDITS = [
 (_CC,
  '#include "components/vector_icons/vector_icons.h"\n',
  '#include "components/vector_icons/vector_icons.h"\n'
  '// Bluelium : extensions Claude et ChatGPT.\n'
  '#include <string>\n'
  '#include "base/location.h"\n'
  '#include "base/memory/weak_ptr.h"\n'
  '#include "base/scoped_observation.h"\n'
  '#include "base/task/single_thread_task_runner.h"\n'
  '#include "chrome/browser/ui/extensions/extensions_container.h"  // nogncheck\n'
  '#include "chrome/browser/ui/singleton_tabs.h"  // nogncheck\n'
  '#include "chrome/browser/ui/toolbar/toolbar_action_view_model.h"  // nogncheck\n'
  '#include "extensions/browser/extension_registry.h"  // nogncheck\n'
  '#include "extensions/browser/extension_registry_observer.h"  // nogncheck\n'
  '#include "extensions/common/extension_urls.h"  // nogncheck\n'),

 (_CC,
  'int ClampIndex(int index) {\n'
  '  return index >= 0 && index < kAssistantCount ? index : 0;\n'
  '}\n',
  'int ClampIndex(int index) {\n'
  '  return index >= 0 && index < kAssistantCount ? index : 0;\n'
  '}\n'
  '\n'
  '// Bluelium : extension officielle de l’assistant (Gemini et Le Chat n’en\n'
  '// ont pas).\n'
  'const char* ExtensionIdFor(int index) {\n'
  '  switch (index) {\n'
  '    case 0:\n'
  '      return "fcoeoabgfenejglbffodgkkbkcdhcgfn";  // Claude\n'
  '    case 1:\n'
  '      return "hehggadaopoacecdllhhajmbjkdcmajg";  // ChatGPT\n'
  '    default:\n'
  '      return nullptr;\n'
  '  }\n'
  '}\n'
  '\n'
  '// Comme un clic sur l’icône de l’extension dans la barre d’outils : panneau\n'
  '// latéral, popup ou action, selon l’extension. Lancé hors du rappel du\n'
  '// bouton, car le panneau de l’extension remplace l’onglet IA.\n'
  'void RunExtensionAction(base::WeakPtr<BrowserWindowInterface> browser,\n'
  '                        const std::string& extension_id) {\n'
  '  if (!browser) {\n'
  '    return;\n'
  '  }\n'
  '  ExtensionsContainer* container = ExtensionsContainer::From(*browser);\n'
  '  ToolbarActionViewModel* action =\n'
  '      container ? container->GetActionForId(extension_id) : nullptr;\n'
  '  if (action) {\n'
  '    action->ExecuteUserAction(\n'
  '        ToolbarActionViewModel::InvocationSource::kMenuEntry);\n'
  '  }\n'
  '}\n'),

 (_CC,
  'class AssistantView : public views::View {\n'
  '  METADATA_HEADER(AssistantView, views::View)\n',
  'class AssistantView : public views::View,\n'
  '                      public extensions::ExtensionRegistryObserver {\n'
  '  METADATA_HEADER(AssistantView, views::View)\n'),

 (_CC,
  '    auto* close = header->AddChildView(\n',
  '    // Bluelium : extension de l’assistant (Claude, ChatGPT).\n'
  '    extension_ = header->AddChildView(\n'
  '        views::CreateVectorImageButtonWithNativeTheme(\n'
  '            base::BindRepeating(&AssistantView::OnExtension,\n'
  '                                base::Unretained(this)),\n'
  '            vector_icons::kChromeExtensionIcon, 16));\n'
  '    extension_->SetPreferredSize(gfx::Size(30, 30));\n'
  '\n'
  '    auto* close = header->AddChildView(\n'),

 (_CC,
  '                   base::BindRepeating(&AssistantView::Sync,\n'
  '                                       base::Unretained(this)));\n'
  '    Sync();\n'
  '  }\n',
  '                   base::BindRepeating(&AssistantView::Sync,\n'
  '                                       base::Unretained(this)));\n'
  '    extension_observation_.Observe(\n'
  '        extensions::ExtensionRegistry::Get(profile_));\n'
  '    Sync();\n'
  '  }\n'
  '\n'
  '  // extensions::ExtensionRegistryObserver :\n'
  '  void OnExtensionLoaded(content::BrowserContext* browser_context,\n'
  '                         const extensions::Extension* extension) override {\n'
  '    UpdateExtensionButton();\n'
  '  }\n'
  '  void OnExtensionUnloaded(content::BrowserContext* browser_context,\n'
  '                           const extensions::Extension* extension,\n'
  '                           extensions::UnloadedExtensionReason reason) override {\n'
  '    UpdateExtensionButton();\n'
  '  }\n'),

 (_CC,
  '    UpdateButtonColors();\n'
  '    InvalidateLayout();\n'
  '  }\n',
  '    UpdateButtonColors();\n'
  '    UpdateExtensionButton();\n'
  '    InvalidateLayout();\n'
  '  }\n'
  '\n'
  '  bool IsExtensionEnabled(const char* extension_id) const {\n'
  '    return extensions::ExtensionRegistry::Get(profile_)\n'
  '        ->enabled_extensions()\n'
  '        .Contains(extension_id);\n'
  '  }\n'
  '\n'
  '  // Visible pour Claude et ChatGPT ; l’infobulle dit ce que fait le clic.\n'
  '  void UpdateExtensionButton() {\n'
  '    const int current = CurrentAssistant(profile_);\n'
  '    const char* extension_id = ExtensionIdFor(current);\n'
  '    extension_->SetVisible(extension_id != nullptr);\n'
  '    if (!extension_id) {\n'
  '      return;\n'
  '    }\n'
  '    const std::u16string text =\n'
  '        std::u16string(IsExtensionEnabled(extension_id)\n'
  '                           ? u"Ouvrir l’extension "\n'
  '                           : u"Installer l’extension ") +\n'
  '        GetInfo(current).name;\n'
  '    extension_->SetTooltipText(text);\n'
  '    extension_->GetViewAccessibility().SetName(text);\n'
  '  }\n'
  '\n'
  '  void OnExtension() {\n'
  '    const char* extension_id = ExtensionIdFor(CurrentAssistant(profile_));\n'
  '    if (!extension_id) {\n'
  '      return;\n'
  '    }\n'
  '    if (!IsExtensionEnabled(extension_id)) {\n'
  '      ShowSingletonTab(\n'
  '          browser_, GURL(extension_urls::GetWebstoreItemDetailURLPrefix() +\n'
  '                         extension_id));\n'
  '      return;\n'
  '    }\n'
  '    base::SingleThreadTaskRunner::GetCurrentDefault()->PostTask(\n'
  '        FROM_HERE, base::BindOnce(&RunExtensionAction, browser_->GetWeakPtr(),\n'
  '                                  std::string(extension_id)));\n'
  '  }\n'),

 (_CC,
  '  raw_ptr<views::View> body_ = nullptr;\n',
  '  raw_ptr<views::View> body_ = nullptr;\n'
  '  // Bluelium : bouton de l’extension de l’assistant.\n'
  '  raw_ptr<views::ImageButton> extension_ = nullptr;\n'
  '  base::ScopedObservation<extensions::ExtensionRegistry,\n'
  '                          extensions::ExtensionRegistryObserver>\n'
  '      extension_observation_{this};\n'),
]
