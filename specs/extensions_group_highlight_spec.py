"""Bluelium : surlignage des boutons de la pastille des extensions en carré arrondi.

Les boutons de la barre sont circulaires (Helium). Dans la pastille des
extensions (rayon 10 px, extensions_group_spec.py), un surlignage rond (bouton
« fermer le panneau latéral » quand le panneau est ouvert, survol des
extensions et du puzzle) jurait avec la pastille : ces boutons prennent un
rayon de 6 px, concentrique à la pastille (10 − 4).

Après extensions_group_spec.py.
"""

NEW_FILES = {}

TBH = 'chrome/browser/ui/views/toolbar/toolbar_button.h'
TBC = 'chrome/browser/ui/views/toolbar/toolbar_button.cc'
EH = 'chrome/browser/ui/views/extensions/extensions_toolbar_desktop.h'
E = 'chrome/browser/ui/views/extensions/extensions_toolbar_desktop.cc'

EDITS = [
    (TBH,
     '  void SetInternalPadding(gfx::Insets insets);\n\n'
     ' protected:\n',
     '  void SetInternalPadding(gfx::Insets insets);\n\n'
     '  // Bluelium : rayon imposé (boutons d\'une pastille), sinon circulaire.\n'
     '  void SetBlueliumCornerRadius(std::optional<int> radius);\n\n'
     ' protected:\n'),
    (TBH,
     ' private:\n'
     '  friend test::ToolbarButtonTestApi;\n',
     ' private:\n'
     '  friend test::ToolbarButtonTestApi;\n\n'
     '  std::optional<int> bluelium_corner_radius_;\n'),
    (TBC,
     'int ToolbarButton::GetRoundedCornerRadius() const {\n'
     '  return GetTargetSize().height() / 2;  // Glyphe: boutons circulaires de 30px\n'
     '}\n',
     'int ToolbarButton::GetRoundedCornerRadius() const {\n'
     '  if (bluelium_corner_radius_) {\n'
     '    return *bluelium_corner_radius_;\n'
     '  }\n'
     '  return GetTargetSize().height() / 2;  // Glyphe: boutons circulaires de 30px\n'
     '}\n\n'
     'void ToolbarButton::SetBlueliumCornerRadius(std::optional<int> radius) {\n'
     '  if (bluelium_corner_radius_ == radius) {\n'
     '    return;\n'
     '  }\n'
     '  bluelium_corner_radius_ = radius;\n'
     '  if (GetWidget()) {\n'
     '    UpdateColorsAndInsets();\n'
     '  }\n'
     '  SchedulePaint();\n'
     '}\n'),
    (EH,
     '  // Bluelium : pastille de groupe des extensions, rafraîchie au thème.\n'
     '  void OnThemeChanged() override;\n',
     '  // Bluelium : pastille de groupe des extensions, rafraîchie au thème.\n'
     '  void OnThemeChanged() override;\n'
     '  // Bluelium : surlignage des boutons de la pastille en carré arrondi.\n'
     '  void ViewHierarchyChanged(\n'
     '      const views::ViewHierarchyChangedDetails& details) override;\n'),
    (E,
     'void ExtensionsToolbarDesktop::OnThemeChanged() {\n'
     '  ToolbarIconContainerView::OnThemeChanged();\n'
     '  SchedulePaint();\n'
     '}\n',
     'void ExtensionsToolbarDesktop::OnThemeChanged() {\n'
     '  ToolbarIconContainerView::OnThemeChanged();\n'
     '  SchedulePaint();\n'
     '}\n\n'
     'void ExtensionsToolbarDesktop::ViewHierarchyChanged(\n'
     '    const views::ViewHierarchyChangedDetails& details) {\n'
     '  ToolbarIconContainerView::ViewHierarchyChanged(details);\n'
     '  if (details.is_add && details.parent == this) {\n'
     '    if (auto* button = views::AsViewClass<ToolbarButton>(details.child)) {\n'
     '      // Concentrique à la pastille (rayon 10 px).\n'
     '      button->SetBlueliumCornerRadius(6);\n'
     '    }\n'
     '  }\n'
     '}\n'),
]
