"""Bluelium : atténuation des icônes hors focus (extensions, bouclier, IA) et fondu.

Quand la fenêtre perd le focus (notamment sur macOS où
`PlatformStyle::kInactiveWidgetControlsAppearDisabled` est vrai) :
1. Le bouton IA (`PinnedActionToolbarButton`) ne définissait pas `STATE_DISABLED`,
   si bien que le logo Claude/ChatGPT/Gemini/Le Chat restait en couleur active.
   On lui affecte désormais le masque `kColorToolbarButtonIconInactive`.
2. Les extensions épinglées (`ToolbarActionView`, ex. Bitwarden) renvoient un
   `ImageModel::FromImageGenerator`, que `ui::GetDefaultDisabledIconFromImageModel`
   retournait sans modification ; et le bouclier uBlock appelait ce helper sans
   `ColorProvider`, laissant l'icône vectorielle blanche. On génère une image
   atténuée (opacité 0,45) pour les extensions et `kColorToolbarButtonIconInactive`
   pour le bouclier et son compteur.
3. `LabelButton` anime le passage actif ↔ inactif sur 160 ms (fondu croisé entre
   `STATE_NORMAL` et `STATE_DISABLED` via `CreateBlendedImage` et `AlphaBlend`),
   en respectant `ShouldRenderRichAnimation()` et `PrefersReducedMotion()`.
"""

PATB = 'chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc'
TAV = 'chrome/browser/ui/views/toolbar/toolbar_action_view.cc'
LB_H = 'ui/views/controls/button/label_button.h'
LB_CC = 'ui/views/controls/button/label_button.cc'
LB_IMG = 'ui/views/controls/button/label_button_image_container.cc'

NEW_FILES = {}

EDITS = [
    # --- 1. Bouton IA : état STATE_DISABLED atténué hors focus ---------------
    (
        PATB,
        '  gfx::ImageSkia logo = glyphe::AssistantIcon(\n'
        '      glyphe::CurrentAssistant(browser_->GetProfile())).Rasterize(colors);\n'
        '  logo = gfx::ImageSkiaOperations::CreateColorMask(logo, icon);\n'
        '  for (auto state : {STATE_NORMAL, STATE_HOVERED, STATE_PRESSED}) {\n'
        '    SetImageModel(state, ui::ImageModel::FromImageSkia(logo));\n'
        '  }\n',
        '  gfx::ImageSkia raw_logo = glyphe::AssistantIcon(\n'
        '      glyphe::CurrentAssistant(browser_->GetProfile())).Rasterize(colors);\n'
        '  gfx::ImageSkia logo =\n'
        '      gfx::ImageSkiaOperations::CreateColorMask(raw_logo, icon);\n'
        '  for (auto state : {STATE_NORMAL, STATE_HOVERED, STATE_PRESSED}) {\n'
        '    SetImageModel(state, ui::ImageModel::FromImageSkia(logo));\n'
        '  }\n'
        '  // Bluelium : atténuer le logo IA lorsque la fenêtre est inactive.\n'
        '  const SkColor inactive_icon =\n'
        '      glyphe_active && !ui::BlueliumDarkOutline()\n'
        '          ? SkColorSetA(on_seed, 0x73)\n'
        '          : colors->GetColor(kColorToolbarButtonIconInactive);\n'
        '  SetImageModel(\n'
        '      STATE_DISABLED,\n'
        '      ui::ImageModel::FromImageSkia(\n'
        '          gfx::ImageSkiaOperations::CreateColorMask(raw_logo,\n'
        '                                                    inactive_icon)));\n',
    ),
    # --- 2. Extensions (Bitwarden…) et bouclier uBlock : STATE_DISABLED ------
    (
        TAV,
        '#include "ui/gfx/image/image_skia.h"\n',
        '#include "ui/gfx/image/image_skia.h"\n'
        '#include "ui/gfx/image/image_skia_operations.h"\n',
    ),
    (
        TAV,
        '      SetEnabledTextColors(kColorToolbarButtonIcon);\n',
        '      SetEnabledTextColors(kColorToolbarButtonIcon);\n'
        '      SetTextColor(views::Button::STATE_DISABLED,\n'
        '                   kColorToolbarButtonIconInactive);\n',
    ),
    (
        TAV,
        '      icon = ui::ImageModel::FromVectorIcon(vector_icons::kShieldIcon,\n'
        '                                           kColorToolbarButtonIcon, 18);\n'
        '    } else {\n'
        '      icon = view_model_->GetIcon(web_contents, GetPreferredSize());\n'
        '    }\n'
        '    if (!icon.IsEmpty()) {\n'
        '      SetImageModel(views::Button::STATE_NORMAL, icon);\n'
        '      SetImageModel(views::Button::STATE_DISABLED,\n'
        '                    ui::GetDefaultDisabledIconFromImageModel(icon));\n'
        '    }\n',
        '      icon = ui::ImageModel::FromVectorIcon(vector_icons::kShieldIcon,\n'
        '                                           kColorToolbarButtonIcon, 18);\n'
        '    } else {\n'
        '      icon = view_model_->GetIcon(web_contents, GetPreferredSize());\n'
        '    }\n'
        '    if (!icon.IsEmpty()) {\n'
        '      SetImageModel(views::Button::STATE_NORMAL, icon);\n'
        '      if (view_model_->GetId() == "blockjmkbacgjkknlgpkjjiijinjdanf") {\n'
        '        // Bluelium : bouclier atténué comme les autres boutons hors focus.\n'
        '        SetImageModel(views::Button::STATE_DISABLED,\n'
        '                      ui::ImageModel::FromVectorIcon(\n'
        '                          vector_icons::kShieldIcon,\n'
        '                          kColorToolbarButtonIconInactive, 18));\n'
        '      } else {\n'
        '        // Bluelium : les icônes d’extension sont des ImageGenerator que\n'
        '        // GetDefaultDisabledIconFromImageModel laisse intactes ; on applique\n'
        '        // une atténuation à la rastérisation pour la fenêtre inactive.\n'
        '        gfx::Size icon_size = icon.Size();\n'
        '        if (icon_size.IsEmpty()) {\n'
        '          icon_size = GetPreferredSize();\n'
        '        }\n'
        '        if (icon_size.IsEmpty()) {\n'
        '          icon_size = gfx::Size(16, 16);\n'
        '        }\n'
        '        SetImageModel(\n'
        '            views::Button::STATE_DISABLED,\n'
        '            ui::ImageModel::FromImageGenerator(\n'
        '                base::BindRepeating(\n'
        '                    [](ui::ImageModel src, const ui::ColorProvider* provider) {\n'
        '                      gfx::ImageSkia skia = src.Rasterize(provider);\n'
        '                      return skia.isNull()\n'
        '                                 ? skia\n'
        '                                 : gfx::ImageSkiaOperations::\n'
        '                                       CreateTransparentImage(skia, 0.45);\n'
        '                    },\n'
        '                    icon),\n'
        '                icon_size));\n'
        '      }\n'
        '    }\n',
    ),
    # --- 3. Fondu 160 ms sur le passage actif / inactif (LabelButton) --------
    (
        LB_H,
        '#include "ui/gfx/geometry/rounded_corners_f.h"\n',
        '#include "ui/gfx/animation/slide_animation.h"\n'
        '#include "ui/gfx/geometry/rounded_corners_f.h"\n',
    ),
    (
        LB_H,
        '  // Gets the image shown for state.\n'
        '  virtual gfx::ImageSkia GetImage(ButtonState state) const;\n',
        '  // Gets the image shown for state.\n'
        '  virtual gfx::ImageSkia GetImage(ButtonState state) const;\n'
        '  // Bluelium : image courante, éventuellement fondue pendant la\n'
        '  // transition actif/inactif de la fenêtre.\n'
        '  gfx::ImageSkia GetVisualImage() const;\n'
        '  // Publics comme dans Button : IconLabelBubbleView les appelle.\n'
        '  void AnimationProgressed(const gfx::Animation* animation) override;\n'
        '  void AnimationEnded(const gfx::Animation* animation) override;\n',
    ),
    (
        LB_H,
        '  // Updates the portions of the object that might change in response to a\n'
        '  // change in the value returned by GetVisualState().\n'
        '  void VisualStateChanged();\n',
        '  // Updates the portions of the object that might change in response to a\n'
        '  // change in the value returned by GetVisualState().\n'
        '  void VisualStateChanged();\n'
        '  void OnWidgetPaintAsActiveChanged();\n',
    ),
    (
        LB_H,
        '  base::CallbackListSubscription paint_as_active_subscription_;\n',
        '  base::CallbackListSubscription paint_as_active_subscription_;\n'
        '  gfx::SlideAnimation inactive_fade_animation_{this};\n',
    ),
    (
        LB_CC,
        '#include "ui/gfx/animation/throb_animation.h"\n',
        '#include "ui/gfx/animation/animation.h"\n'
        '#include "ui/gfx/animation/throb_animation.h"\n'
        '#include "ui/gfx/animation/tween.h"\n'
        '#include "ui/gfx/image/image_skia_operations.h"\n',
    ),
    (
        LB_CC,
        'void LabelButton::AddedToWidget() {\n'
        '  if (appear_disabled_in_inactive_widget_) {\n'
        '    paint_as_active_subscription_ =\n'
        '        GetWidget()->RegisterPaintAsActiveChangedCallback(base::BindRepeating(\n'
        '            &LabelButton::VisualStateChanged, base::Unretained(this)));\n'
        '    // Set the initial state correctly.\n'
        '    VisualStateChanged();\n'
        '  }\n'
        '}\n'
        '\n'
        'void LabelButton::RemovedFromWidget() {\n'
        '  paint_as_active_subscription_ = {};\n'
        '}\n',
        'void LabelButton::AddedToWidget() {\n'
        '  if (appear_disabled_in_inactive_widget_) {\n'
        '    inactive_fade_animation_.SetSlideDuration(base::Milliseconds(160));\n'
        '    inactive_fade_animation_.SetTweenType(gfx::Tween::FAST_OUT_SLOW_IN);\n'
        '    inactive_fade_animation_.Reset(\n'
        '        GetVisualState() != STATE_DISABLED ? 1.0 : 0.0);\n'
        '    paint_as_active_subscription_ =\n'
        '        GetWidget()->RegisterPaintAsActiveChangedCallback(base::BindRepeating(\n'
        '            &LabelButton::OnWidgetPaintAsActiveChanged,\n'
        '            base::Unretained(this)));\n'
        '    // Set the initial state correctly.\n'
        '    VisualStateChanged();\n'
        '  }\n'
        '}\n'
        '\n'
        'void LabelButton::RemovedFromWidget() {\n'
        '  inactive_fade_animation_.Stop();\n'
        '  paint_as_active_subscription_ = {};\n'
        '}\n',
    ),
    (
        LB_CC,
        'void LabelButton::StateChanged(ButtonState old_state) {\n'
        '  Button::StateChanged(old_state);\n'
        '  ResetLabelEnabledColor();\n'
        '  VisualStateChanged();\n'
        '}\n',
        'void LabelButton::StateChanged(ButtonState old_state) {\n'
        '  Button::StateChanged(old_state);\n'
        '  if (GetState() == STATE_DISABLED) {\n'
        '    inactive_fade_animation_.Reset(0.0);\n'
        '  }\n'
        '  ResetLabelEnabledColor();\n'
        '  VisualStateChanged();\n'
        '}\n',
    ),
    (
        LB_CC,
        'void LabelButton::VisualStateChanged() {\n'
        '  if (GetWidget()) {\n'
        '    UpdateImage();\n'
        '    UpdateBackgroundColor();\n'
        '  }\n'
        '  label_->SetEnabled(GetVisualState() != STATE_DISABLED);\n'
        '}\n',
        'gfx::ImageSkia LabelButton::GetVisualImage() const {\n'
        '  if (inactive_fade_animation_.is_animating() &&\n'
        '      GetState() != STATE_DISABLED) {\n'
        '    const gfx::ImageSkia active_img = GetImage(GetState());\n'
        '    const gfx::ImageSkia inactive_img = GetImage(STATE_DISABLED);\n'
        '    if (!active_img.isNull() && !inactive_img.isNull() &&\n'
        '        active_img.size() == inactive_img.size()) {\n'
        '      return gfx::ImageSkiaOperations::CreateBlendedImage(\n'
        '          inactive_img, active_img,\n'
        '          inactive_fade_animation_.GetCurrentValue());\n'
        '    }\n'
        '  }\n'
        '  return GetImage(GetVisualState());\n'
        '}\n'
        '\n'
        'void LabelButton::OnWidgetPaintAsActiveChanged() {\n'
        '  const bool show_active = GetVisualState() != STATE_DISABLED;\n'
        '  if (GetState() == STATE_DISABLED || !GetWidget() || !IsDrawn() ||\n'
        '      !gfx::Animation::ShouldRenderRichAnimation() ||\n'
        '      gfx::Animation::PrefersReducedMotion()) {\n'
        '    inactive_fade_animation_.Reset(show_active ? 1.0 : 0.0);\n'
        '    VisualStateChanged();\n'
        '    return;\n'
        '  }\n'
        '  if (show_active) {\n'
        '    inactive_fade_animation_.Show();\n'
        '  } else {\n'
        '    inactive_fade_animation_.Hide();\n'
        '  }\n'
        '  if (!inactive_fade_animation_.is_animating()) {\n'
        '    VisualStateChanged();\n'
        '  }\n'
        '}\n'
        '\n'
        'void LabelButton::AnimationProgressed(const gfx::Animation* animation) {\n'
        '  if (animation != &inactive_fade_animation_) {\n'
        '    Button::AnimationProgressed(animation);\n'
        '    return;\n'
        '  }\n'
        '  if (!GetWidget()) {\n'
        '    return;\n'
        '  }\n'
        '  UpdateImage();\n'
        '  const auto* colors = GetColorProvider();\n'
        '  if (colors && !GetText().empty() && button_state_colors_[GetState()] &&\n'
        '      button_state_colors_[STATE_DISABLED]) {\n'
        '    const SkColor active_color =\n'
        '        button_state_colors_[GetState()]->ResolveToSkColor(colors);\n'
        '    const SkColor inactive_color =\n'
        '        button_state_colors_[STATE_DISABLED]->ResolveToSkColor(colors);\n'
        '    label_->SetEnabled(true);\n'
        '    label_->SetEnabledColor(color_utils::AlphaBlend(\n'
        '        active_color, inactive_color,\n'
        '        static_cast<float>(inactive_fade_animation_.GetCurrentValue())));\n'
        '  }\n'
        '}\n'
        '\n'
        'void LabelButton::AnimationEnded(const gfx::Animation* animation) {\n'
        '  if (animation != &inactive_fade_animation_) {\n'
        '    Button::AnimationEnded(animation);\n'
        '    return;\n'
        '  }\n'
        '  VisualStateChanged();\n'
        '  ResetLabelEnabledColor();\n'
        '}\n'
        '\n'
        'void LabelButton::VisualStateChanged() {\n'
        '  if (GetWidget()) {\n'
        '    UpdateImage();\n'
        '    UpdateBackgroundColor();\n'
        '  }\n'
        '  label_->SetEnabled(GetVisualState() != STATE_DISABLED);\n'
        '}\n',
    ),
    (
        LB_IMG,
        '        button->GetImage(button->GetVisualState())));',
        '        button->GetVisualImage()));  // Bluelium : fondu actif/inactif',
    ),
]
