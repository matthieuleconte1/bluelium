"""Bluelium : image dans l'image automatique en quittant l'onglet de la vidéo.

Quand une vidéo joue avec le son et qu'on change d'onglet, elle passe en image
dans l'image, sans que le site ait à le demander (mécanisme Chromium
« browser-initiated automatic picture-in-picture », activé par défaut) et sans
la demande d'autorisation par site. Un site bloqué à la main reste bloqué.

Réglage : préférence `bluelium.auto_pip` (activée par défaut), avec un
interrupteur dans la fenêtre du lecteur multimédia (contrôles multimédias de la
barre d'outils). Désactivée, aucune image dans l'image automatique.
"""

PIP = 'chrome/browser/picture_in_picture/'
GMC = 'chrome/browser/ui/views/global_media_controls/'

NEW_FILES = {}

EDITS = [
    # --- Mécanisme Chromium activé par défaut -------------------------------
    (
        'third_party/blink/renderer/platform/runtime_enabled_features.json5',
        '      name: "BrowserInitiatedAutomaticPictureInPicture",\n'
        '      public: true,\n'
        '      status: "experimental",\n',
        '      name: "BrowserInitiatedAutomaticPictureInPicture",\n'
        '      public: true,\n'
        '      status: "stable",\n',
    ),
    # --- Préférence ---------------------------------------------------------
    (
        'chrome/common/pref_names.h',
        'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n',
        'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n'
        '// Bluelium : image dans l\'image automatique en quittant l\'onglet.\n'
        'inline constexpr char kBlueliumAutoPip[] = "bluelium.auto_pip";\n',
    ),
    (
        'chrome/browser/ui/prefs/prefs_tab_helper.cc',
        '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n',
        '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n'
        '  registry->RegisterBooleanPref(prefs::kBlueliumAutoPip, true);\n',
    ),
    # --- Lecture de la préférence (partagée) --------------------------------
    (
        PIP + 'auto_pip_setting_helper.h',
        'class AutoPipSettingHelper {\n',
        '// Bluelium : interrupteur « image dans l\'image automatique ».\n'
        'bool IsBlueliumAutoPipEnabled(content::WebContents* web_contents);\n\n'
        'class AutoPipSettingHelper {\n',
    ),
    (
        PIP + 'auto_pip_setting_helper.cc',
        '#include "chrome/browser/profiles/profile.h"\n',
        '#include "chrome/browser/profiles/profile.h"\n'
        '#include "chrome/common/pref_names.h"\n'
        '#include "components/prefs/pref_service.h"\n',
    ),
    (
        PIP + 'auto_pip_setting_helper.cc',
        '// static\n'
        'std::unique_ptr<AutoPipSettingHelper>\n'
        'AutoPipSettingHelper::CreateForWebContents(\n',
        'bool IsBlueliumAutoPipEnabled(content::WebContents* web_contents) {\n'
        '  if (!web_contents) {\n'
        '    return false;\n'
        '  }\n'
        '  Profile* profile =\n'
        '      Profile::FromBrowserContext(web_contents->GetBrowserContext());\n'
        '  return profile && profile->GetPrefs()->GetBoolean(prefs::kBlueliumAutoPip);\n'
        '}\n\n'
        '// static\n'
        'std::unique_ptr<AutoPipSettingHelper>\n'
        'AutoPipSettingHelper::CreateForWebContents(\n',
    ),
    # Pas de demande d'autorisation quand l'interrupteur est activé.
    (
        PIP + 'auto_pip_setting_helper.cc',
        '  if (setting == CONTENT_SETTING_ASK && auto_blocker_) {\n'
        '    if (auto_blocker_->IsEmbargoed(\n',
        '  if (setting == CONTENT_SETTING_ASK &&\n'
        '      IsBlueliumAutoPipEnabled(web_contents_.get())) {\n'
        '    return CONTENT_SETTING_ALLOW;\n'
        '  }\n\n'
        '  if (setting == CONTENT_SETTING_ASK && auto_blocker_) {\n'
        '    if (auto_blocker_->IsEmbargoed(\n',
    ),
    # --- Décision d'entrer en image dans l'image ----------------------------
    (
        PIP + 'auto_picture_in_picture_tab_helper.cc',
        '  // Don\'t try to autopip if picture-in-picture is currently disabled.\n',
        '  // Bluelium : interrupteur désactivé, pas d\'image dans l\'image auto.\n'
        '  if (!IsBlueliumAutoPipEnabled(web_contents())) {\n'
        '    return false;\n'
        '  }\n\n'
        '  // Don\'t try to autopip if picture-in-picture is currently disabled.\n',
    ),
    (
        PIP + 'auto_picture_in_picture_tab_helper.cc',
        '  auto setting = host_content_settings_map_->GetContentSetting(\n'
        '      url, url, ContentSettingsType::AUTO_PICTURE_IN_PICTURE);\n',
        '  auto setting = host_content_settings_map_->GetContentSetting(\n'
        '      url, url, ContentSettingsType::AUTO_PICTURE_IN_PICTURE);\n'
        '  // Bluelium : « demander » vaut « autoriser » quand l\'interrupteur est\n'
        '  // activé (pas de demande, pas de seuil d\'engagement). Un blocage\n'
        '  // choisi pour le site reste respecté.\n'
        '  if (setting == CONTENT_SETTING_ASK &&\n'
        '      IsBlueliumAutoPipEnabled(web_contents())) {\n'
        '    return CONTENT_SETTING_ALLOW;\n'
        '  }\n',
    ),
    # --- Interrupteur dans la fenêtre du lecteur multimédia -----------------
    (
        GMC + 'media_dialog_view.h',
        '  void OnLiveCaptionButtonPressed();\n',
        '  void OnLiveCaptionButtonPressed();\n'
        '  void OnBlueliumAutoPipButtonPressed();\n'
        '  void OnBlueliumAutoPipChanged();\n'
        '  void InitializeBlueliumAutoPipSection();\n',
    ),
    (
        GMC + 'media_dialog_view.h',
        '  raw_ptr<views::View> live_caption_container_ = nullptr;\n',
        '  raw_ptr<views::View> bluelium_auto_pip_container_ = nullptr;\n'
        '  raw_ptr<views::ToggleButton> bluelium_auto_pip_button_ = nullptr;\n'
        '  raw_ptr<views::View> live_caption_container_ = nullptr;\n',
    ),
    (
        GMC + 'media_dialog_view.cc',
        '#include "chrome/browser/profiles/profile.h"\n',
        '#include "chrome/browser/profiles/profile.h"\n'
        '#include "chrome/common/pref_names.h"\n',
    ),
    (
        GMC + 'media_dialog_view.cc',
        '  pref_change_registrar_->Add(\n'
        '      prefs::kLiveCaptionEnabled,\n',
        '  pref_change_registrar_->Add(\n'
        '      prefs::kBlueliumAutoPip,\n'
        '      base::BindRepeating(&MediaDialogView::OnBlueliumAutoPipChanged,\n'
        '                          base::Unretained(this)));\n'
        '  pref_change_registrar_->Add(\n'
        '      prefs::kLiveCaptionEnabled,\n',
    ),
    (
        GMC + 'media_dialog_view.cc',
        '  set_margins(gfx::Insets());\n'
        '  if (!captions::IsLiveCaptionFeatureSupported()) {\n'
        '    SetLayoutManager(std::make_unique<views::FillLayout>());\n'
        '    return;\n'
        '  }\n'
        '  SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
        '                       views::BoxLayout::Orientation::kVertical))\n'
        '      ->set_cross_axis_alignment(views::BoxLayout::CrossAxisAlignment::kCenter);\n'
        '\n',
        '  set_margins(gfx::Insets());\n'
        '  SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
        '                       views::BoxLayout::Orientation::kVertical))\n'
        '      ->set_cross_axis_alignment(views::BoxLayout::CrossAxisAlignment::kCenter);\n'
        '\n'
        '  // Bluelium : image dans l\'image automatique, sous le lecteur.\n'
        '  InitializeBlueliumAutoPipSection();\n'
        '  if (!captions::IsLiveCaptionFeatureSupported()) {\n'
        '    return;\n'
        '  }\n'
        '\n',
    ),
    (
        GMC + 'media_dialog_view.cc',
        'void MediaDialogView::UpdateBubbleSize() {\n'
        '  SizeToContents();\n'
        '  if (!captions::IsLiveCaptionFeatureSupported()) {\n'
        '    return;\n'
        '  }\n'
        '  const int width = active_sessions_view_->GetPreferredSize().width();\n',
        'void MediaDialogView::UpdateBubbleSize() {\n'
        '  const int width = active_sessions_view_->GetPreferredSize().width();\n'
        '  if (bluelium_auto_pip_container_) {\n'
        '    bluelium_auto_pip_container_->SetPreferredSize(gfx::Size(\n'
        '        width,\n'
        '        bluelium_auto_pip_container_->GetHeightForWidth(width)));\n'
        '  }\n'
        '  SizeToContents();\n'
        '  if (!captions::IsLiveCaptionFeatureSupported()) {\n'
        '    return;\n'
        '  }\n',
    ),
    (
        GMC + 'media_dialog_view.cc',
        'void MediaDialogView::InitializeLiveCaptionSection() {\n',
        'void MediaDialogView::InitializeBlueliumAutoPipSection() {\n'
        '  auto container = std::make_unique<View>();\n'
        '  container->AddChildView(std::make_unique<views::ImageView>(\n'
        '      ui::ImageModel::FromVectorIcon(\n'
        '          features::IsRoundedIconsEnabled()\n'
        '              ? vector_icons::kPictureInPictureAltIcon\n'
        '              : vector_icons::kPictureInPictureAltOldIcon,\n'
        '          ui::kColorIcon, kImageWidthDip)));\n'
        '\n'
        '  auto* title = container->AddChildView(std::make_unique<views::Label>(\n'
        '      u"Image dans l\u2019image en quittant l\u2019onglet"));\n'
        '  title->SetHorizontalAlignment(gfx::HorizontalAlignment::ALIGN_LEFT);\n'
        '  title->SetMultiLine(true);\n'
        '\n'
        '  auto button = std::make_unique<views::ToggleButton>(base::BindRepeating(\n'
        '      &MediaDialogView::OnBlueliumAutoPipButtonPressed,\n'
        '      base::Unretained(this)));\n'
        '  button->SetIsOn(profile_->GetPrefs()->GetBoolean(prefs::kBlueliumAutoPip));\n'
        '  button->GetViewAccessibility().SetName(std::u16string(title->GetText()));\n'
        '  bluelium_auto_pip_button_ = container->AddChildView(std::move(button));\n'
        '\n'
        '  auto* layout = container->SetLayoutManager(std::make_unique<views::BoxLayout>(\n'
        '      views::BoxLayout::Orientation::kHorizontal,\n'
        '      gfx::Insets::VH(kVerticalMarginDip, kHorizontalMarginDip),\n'
        '      ChromeLayoutProvider::Get()->GetDistanceMetric(\n'
        '          DISTANCE_RICH_HOVER_BUTTON_ICON_HORIZONTAL)));\n'
        '  layout->set_cross_axis_alignment(\n'
        '      views::BoxLayout::CrossAxisAlignment::kCenter);\n'
        '  layout->SetFlexForView(title, 1);\n'
        '  bluelium_auto_pip_container_ = AddChildView(std::move(container));\n'
        '}\n'
        '\n'
        'void MediaDialogView::OnBlueliumAutoPipButtonPressed() {\n'
        '  profile_->GetPrefs()->SetBoolean(\n'
        '      prefs::kBlueliumAutoPip,\n'
        '      !profile_->GetPrefs()->GetBoolean(prefs::kBlueliumAutoPip));\n'
        '}\n'
        '\n'
        'void MediaDialogView::OnBlueliumAutoPipChanged() {\n'
        '  if (bluelium_auto_pip_button_) {\n'
        '    bluelium_auto_pip_button_->SetIsOn(\n'
        '        profile_->GetPrefs()->GetBoolean(prefs::kBlueliumAutoPip));\n'
        '  }\n'
        '}\n'
        '\n'
        'void MediaDialogView::InitializeLiveCaptionSection() {\n',
    ),
]
