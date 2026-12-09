"""Bluelium : barre de choix des IA en logos, pastille logo + nom pour l'active.

Choisi par Matthieu le 9 déc. : la rangée de boutons texte (Claude, ChatGPT,
Gemini, Le Chat) devient une rangée de logos. Seule l'IA active affiche son
nom à côté du logo, dans la pastille qui coulisse et s'élargit jusqu'à elle ;
les autres restent des logos un peu atténués, avec infobulle et nom
accessible.

Après assistant_spec.py et les specs qui retouchent l'onglet IA.
"""

NEW_FILES = {}

CC = 'chrome/browser/ui/views/side_panel/glyphe_assistant.cc'

EDITS = [
    (CC,
     '#include "ui/accessibility/ax_enums.mojom.h"\n',
     '#include "ui/accessibility/ax_enums.mojom.h"\n'
     '#include "ui/base/models/image_model.h"\n'),
    (CC,
     '      button->SetHorizontalAlignment(gfx::ALIGN_CENTER);\n'
     '      button->SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(0, 12)));\n'
     '      button->SetMinSize(gfx::Size(0, 28));\n',
     '      button->SetHorizontalAlignment(gfx::ALIGN_CENTER);\n'
     '      // Bluelium : logo de l’IA ; le nom ne s’affiche que pour l’active.\n'
     '      button->SetBorder(views::CreateEmptyBorder(gfx::Insets::VH(0, 8)));\n'
     '      button->SetMinSize(gfx::Size(32, 28));\n'
     '      button->SetImageModel(views::Button::STATE_NORMAL,\n'
     '                            ui::ImageModel::FromImageSkia(LoadLogo(i)));\n'
     '      button->SetImageLabelSpacing(6);\n'
     '      button->SetTooltipText(GetInfo(i).name);\n'),
    (CC,
     '      const bool on = i == current;\n'
     '      if (has_text_colors_) {\n',
     '      const bool on = i == current;\n'
     '      // Bluelium : nom visible seulement sur l’IA active.\n'
     '      buttons_[i]->SetText(on ? std::u16string(GetInfo(i).name)\n'
     '                              : std::u16string());\n'
     '      buttons_[i]->GetViewAccessibility().SetName(\n'
     '          std::u16string(GetInfo(i).name));\n'
     '      buttons_[i]->layer()->SetOpacity(on ? 1.0f : 0.72f);\n'
     '      if (has_text_colors_) {\n'),
    # La pastille suit aussi les changements de largeur des boutons.
    (CC,
     '    LayoutSuperclass<views::View>(this);\n'
     '    PositionPill(/*animate=*/false);\n',
     '    LayoutSuperclass<views::View>(this);\n'
     '    PositionPill(/*animate=*/pill_positioned_);\n'),
    (CC,
     '    settings.SetTransitionDuration(base::Milliseconds(150));\n',
     '    settings.SetTransitionDuration(base::Milliseconds(200));\n'),
]
