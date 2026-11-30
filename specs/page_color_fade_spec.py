"""Helium Glyphe : couleur de la page dans la barre, sans artefact et en fondu.

Avant : BrowserWidget::GetColorProviderKey lisait la couleur de la page active
à chaque appel, donc à chaque dessin. Les zones redessinées seules (animation
de chargement des onglets, bouton recharger) prenaient la nouvelle couleur
pendant que le reste du cadre gardait l’ancienne : rectangles de mauvaise
couleur dans la barre.

Après : la fenêtre garde la couleur affichée et ne la change qu’avec un unique
ThemeChanged(). Les teintes trop saturées sont adoucies (SoftenGlyphePageColor)
pour éviter les flashs néon, puis un calque solide GPU (ui::LAYER_SOLID_COLOR)
assure le fondu (200 ms, EASE_IN_OUT) sans boucle de repeinture ni éviction de
cache. Les changements de couleur pendant un chargement (fond blanc puis couleur
du site) restent regroupés : 120 ms de calme avant le fondu.

Se place après prism-ui (reprend son code de clé de couleurs).
"""

BW = 'chrome/browser/ui/views/frame/browser_widget'
CWV = 'chrome/browser/ui/views/frame/contents_web_view'

NEW_FILES = {}

EDITS = [
  # --- BrowserWidget : couleur affichée stable + fondu GPU. ---
  (BW + '.h',
   '#include "base/memory/raw_ptr.h"\n',
   '#include "base/memory/raw_ptr.h"\n'
   '#include "base/timer/timer.h"\n'
   '#include "third_party/skia/include/core/SkColor.h"\n'
   '#include "ui/compositor/layer.h"\n'),
  (BW + '.h',
   '  TabDragKind tab_drag_kind() const { return tab_drag_kind_; }\n',
   '  TabDragKind tab_drag_kind() const { return tab_drag_kind_; }\n\n'
   '  // Helium Glyphe : relit la couleur de la page active et passe en fondu\n'
   '  // à la nouvelle couleur de la barre. `immediate` saute l’attente de\n'
   '  // stabilisation (changement d’onglet, option basculée).\n'
   '  void UpdateGlyphePageColor(bool immediate);\n'),
  (BW + '.h',
   '  raw_ptr<BrowserView> browser_view_;\n',
   '  raw_ptr<BrowserView> browser_view_;\n\n'
   '  // Helium Glyphe : fondu GPU de la couleur de page.\n'
   '  void StartGlyphePageColorFade();\n'
   '  void HideGlyphePageColorWash();\n'
   '  // Couleur lue par GetColorProviderKey. Ne change qu’avec ThemeChanged(),\n'
   '  // jamais entre deux dessins partiels.\n'
   '  std::optional<SkColor> glyphe_shown_page_color_;\n'
   '  std::optional<SkColor> glyphe_target_page_color_;\n'
   '  std::unique_ptr<ui::Layer> glyphe_color_wash_layer_;\n'
   '  SkColor glyphe_color_wash_color_ = SK_ColorTRANSPARENT;\n'
   '  base::OneShotTimer glyphe_settle_timer_;\n'
   '  base::OneShotTimer glyphe_wash_hide_timer_;\n'),
  (BW + '.h',
   '#include <optional>\n',
   '#include <memory>\n#include <optional>\n'),

  (BW + '.cc',
   '  // Helium Glyphe : couleur de la page active dans la barre du haut\n'
   '  // (champ réservé aux applis web, libre pour une fenêtre normale).\n'
   '  else if (!ui::IsGlypheRedNight() &&\n'
   '           profile->GetPrefs()->GetBoolean(prefs::kGlypheFollowPageColor)) {\n'
   '    if (content::WebContents* contents =\n'
   '            browser_view_->GetActiveWebContents()) {\n'
   '      std::optional<SkColor> page = contents->GetThemeColor();\n'
   '      if (!page || SkColorGetA(*page) == SK_AlphaTRANSPARENT) {\n'
   '        page = contents->GetBackgroundColor();\n'
   '      }\n'
   '      // theme-color souvent semi-transparente (YouTube) : rendue opaque.\n'
   '      if (page && SkColorGetA(*page) != SK_AlphaTRANSPARENT) {\n'
   '        key.app_background_color = SkColorSetA(*page, SK_AlphaOPAQUE);\n'
   '      }\n'
   '    }\n'
   '  }\n',
   '  // Helium Glyphe : couleur de la page active dans la barre du haut\n'
   '  // (champ réservé aux applis web, libre pour une fenêtre normale).\n'
   '  // Valeur mémorisée, mise à jour par UpdateGlyphePageColor() avec un\n'
   '  // ThemeChanged() : la lire en direct ici colorait seulement les zones\n'
   '  // redessinées.\n'
   '  else if (glyphe_shown_page_color_ && !ui::IsGlypheRedNight()) {\n'
   '    key.app_background_color = *glyphe_shown_page_color_;\n'
   '  }\n'),
  (BW + '.cc',
   '#include "ui/color/glyphe_red_night.h"\n',
   '#include "ui/color/glyphe_red_night.h"\n'
   '#include "chrome/browser/ui/views/frame/top_container_view.h"\n'
   '#include "ui/color/color_id.h"\n'
   '#include "ui/color/color_provider.h"\n'
   '#include "ui/compositor/layer.h"\n'
   '#include "ui/compositor/layer_animator.h"\n'
   '#include "ui/compositor/layer_solid_color.h"\n'
   '#include "ui/compositor/scoped_layer_animation_settings.h"\n'
   '#include "ui/gfx/animation/animation.h"\n'
   '#include "ui/gfx/animation/tween.h"\n'
   '#include "ui/gfx/color_utils.h"\n'
   '#include "ui/gfx/geometry/rect.h"\n'),
  (BW + '.cc',
   'void BrowserWidget::OnMenuClosed() {\n',
   'namespace {\n\n'
   'SkColor SoftenGlyphePageColor(SkColor raw, SkColor neutral_frame) {\n'
   '  color_utils::HSL hsl;\n'
   '  color_utils::SkColorToHSL(raw, &hsl);\n'
   '  // Limite douce au-delà de 0.45 (max ~0.58) pour éviter les flashs néon.\n'
   '  if (hsl.s > 0.45) {\n'
   '    hsl.s = 0.45 + (hsl.s - 0.45) * 0.25;\n'
   '  }\n'
   '  const SkColor calmed = color_utils::HSLToSkColor(hsl, SK_AlphaOPAQUE);\n'
   '  // Léger rappel de 12 % vers le cadre neutre du thème pour la cohésion.\n'
   '  return color_utils::AlphaBlend(calmed, neutral_frame, 0.88f);\n'
   '}\n\n'
   '}  // namespace\n\n'
   'void BrowserWidget::UpdateGlyphePageColor(bool immediate) {\n'
   '  if (!browser_view_) {\n'
   '    return;\n'
   '  }\n'
   '  Profile* profile = browser_view_->browser()->GetProfile();\n'
   '  const bool follow =\n'
   '      !ui::IsGlypheRedNight() &&\n'
   '      !web_app::AppBrowserController::From(browser_view_->browser()) &&\n'
   '      profile->GetPrefs()->GetBoolean(prefs::kGlypheFollowPageColor);\n'
   '  std::optional<SkColor> target;\n'
   '  // Nouvel onglet : couleurs du thème, comme Shimmer qui les suit.\n'
   '  content::WebContents* active = browser_view_->GetActiveWebContents();\n'
   '  const bool new_tab_page =\n'
   '      active && active->GetVisibleURL().SchemeIs("chrome") &&\n'
   '      (active->GetVisibleURL().host() == "new-tab-page" ||\n'
   '       active->GetVisibleURL().host() == "newtab");\n'
   '  if (follow && !new_tab_page) {\n'
   '    content::WebContents* contents = active;\n'
   '    std::optional<SkColor> page;\n'
   '    if (contents) {\n'
   '      page = contents->GetThemeColor();\n'
   '      if (!page || SkColorGetA(*page) == SK_AlphaTRANSPARENT) {\n'
   '        page = contents->GetBackgroundColor();\n'
   '      }\n'
   '    }\n'
   '    if (!page || SkColorGetA(*page) == SK_AlphaTRANSPARENT) {\n'
   '      // Couleur pas encore connue (chargement) : on garde la précédente\n'
   '      // plutôt que de repasser par le thème.\n'
   '      if (glyphe_target_page_color_) {\n'
   '        return;\n'
   '      }\n'
   '    } else {\n'
   '      // theme-color souvent semi-transparente (YouTube) : rendue opaque,\n'
   '      // puis adoucie pour éviter les flashs néon.\n'
   '      const SkColor opaque = SkColorSetA(*page, SK_AlphaOPAQUE);\n'
   '      const SkColor neutral_frame =\n'
   '          GetColorProvider()\n'
   '              ? GetColorProvider()->GetColor(ui::kColorSysBase)\n'
   '              : (color_utils::IsDark(opaque)\n'
   '                     ? SkColorSetRGB(0x18, 0x1a, 0x20)\n'
   '                     : SkColorSetRGB(0xf4, 0xf5, 0xf7));\n'
   '      target = SoftenGlyphePageColor(opaque, neutral_frame);\n'
   '    }\n'
   '  }\n'
   '  if (target == glyphe_target_page_color_) {\n'
   '    if (immediate && glyphe_settle_timer_.IsRunning()) {\n'
   '      glyphe_settle_timer_.Stop();\n'
   '      StartGlyphePageColorFade();\n'
   '    }\n'
   '    return;\n'
   '  }\n'
   '  glyphe_target_page_color_ = target;\n'
   '  if (immediate || !target || !glyphe_shown_page_color_) {\n'
   '    glyphe_settle_timer_.Stop();\n'
   '    StartGlyphePageColorFade();\n'
   '    return;\n'
   '  }\n'
   '  // Pendant un chargement la couleur change plusieurs fois de suite (fond\n'
   '  // blanc, puis celui du site) : on attend qu’elle se stabilise.\n'
   '  glyphe_settle_timer_.Start(\n'
   '      FROM_HERE, base::Milliseconds(120),\n'
   '      base::BindOnce(&BrowserWidget::StartGlyphePageColorFade,\n'
   '                     base::Unretained(this)));\n'
   '}\n\n'
   'void BrowserWidget::StartGlyphePageColorFade() {\n'
   '  if (glyphe_shown_page_color_ == glyphe_target_page_color_) {\n'
   '    return;\n'
   '  }\n'
   '  const ui::ColorProvider* old_colors = GetColorProvider();\n'
   '  std::optional<SkColor> old_bg;\n'
   '  if (old_colors) {\n'
   '    old_bg = old_colors->GetColor(ui::kColorFrameActive);\n'
   '    if (glyphe_color_wash_layer_ && glyphe_color_wash_layer_->visible() &&\n'
   '        glyphe_color_wash_layer_->opacity() > 0.f) {\n'
   '      old_bg = color_utils::AlphaBlend(\n'
   '          glyphe_color_wash_color_, *old_bg,\n'
   '          glyphe_color_wash_layer_->opacity());\n'
   '    }\n'
   '  }\n'
   '  glyphe_shown_page_color_ = glyphe_target_page_color_;\n'
   '  ThemeChanged();\n'
   '  if (!old_bg || !browser_view_ ||\n'
   '      !gfx::Animation::ShouldRenderRichAnimation()) {\n'
   '    if (glyphe_color_wash_layer_) {\n'
   '      glyphe_wash_hide_timer_.Stop();\n'
   '      glyphe_color_wash_layer_->GetAnimator()->StopAnimating();\n'
   '      glyphe_color_wash_layer_->SetOpacity(0.0f);\n'
   '      glyphe_color_wash_layer_->SetVisible(false);\n'
   '    }\n'
   '    return;\n'
   '  }\n'
   '  const ui::ColorProvider* new_colors = GetColorProvider();\n'
   '  if (!new_colors ||\n'
   '      new_colors->GetColor(ui::kColorFrameActive) == *old_bg) {\n'
   '    return;\n'
   '  }\n'
   '  views::View* top_container = browser_view_->top_container();\n'
   '  if (!top_container || top_container->size().IsEmpty()) {\n'
   '    return;\n'
   '  }\n'
   '  if (!top_container->layer()) {\n'
   '    top_container->SetPaintToLayer();\n'
   '    top_container->layer()->SetFillsBoundsOpaquely(false);\n'
   '  }\n'
   '  if (!glyphe_color_wash_layer_) {\n'
   '    glyphe_color_wash_layer_ =\n'
   '        ui::Layer::Create(ui::LAYER_SOLID_COLOR);\n'
   '    glyphe_color_wash_layer_->SetName("GlyphePageColorWash");\n'
   '    top_container->layer()->Add(glyphe_color_wash_layer_.get());\n'
   '    top_container->layer()->StackAtBottom(glyphe_color_wash_layer_.get());\n'
   '  } else if (glyphe_color_wash_layer_->parent() != top_container->layer()) {\n'
   '    top_container->layer()->Add(glyphe_color_wash_layer_.get());\n'
   '    top_container->layer()->StackAtBottom(glyphe_color_wash_layer_.get());\n'
   '  }\n'
   '  glyphe_color_wash_color_ = *old_bg;\n'
   '  glyphe_color_wash_layer_->GetAnimator()->StopAnimating();\n'
   '  glyphe_color_wash_layer_->SetBounds(gfx::Rect(top_container->size()));\n'
   '  glyphe_color_wash_layer_->AsSolidColor()->SetColor(\n'
   '      SkColor4f::FromColor(*old_bg));\n'
   '  glyphe_color_wash_layer_->SetOpacity(1.0f);\n'
   '  glyphe_color_wash_layer_->SetVisible(true);\n'
   '  {\n'
   '    ui::ScopedLayerAnimationSettings settings(\n'
   '        glyphe_color_wash_layer_->GetAnimator());\n'
   '    settings.SetTransitionDuration(base::Milliseconds(200));\n'
   '    settings.SetTweenType(gfx::Tween::EASE_IN_OUT);\n'
   '    settings.SetPreemptionStrategy(\n'
   '        ui::LayerAnimator::IMMEDIATELY_ANIMATE_TO_NEW_TARGET);\n'
   '    glyphe_color_wash_layer_->SetOpacity(0.0f);\n'
   '  }\n'
   '  glyphe_wash_hide_timer_.Start(\n'
   '      FROM_HERE, base::Milliseconds(210),\n'
   '      base::BindOnce(&BrowserWidget::HideGlyphePageColorWash,\n'
   '                     base::Unretained(this)));\n'
   '}\n\n'
   'void BrowserWidget::HideGlyphePageColorWash() {\n'
   '  if (glyphe_color_wash_layer_ &&\n'
   '      glyphe_color_wash_layer_->opacity() == 0.0f) {\n'
   '    glyphe_color_wash_layer_->SetVisible(false);\n'
   '  }\n'
   '}\n\n'
   'void BrowserWidget::OnMenuClosed() {\n'),

  # --- ContentsWebView : délègue à la fenêtre. ---
  (CWV + '.cc',
   'void ContentsWebView::UpdateGlyphePageColor() {\n'
   '  // La clé de couleurs de la fenêtre lit la couleur de la page active\n'
   '  // (BrowserWidget::GetColorProviderKey) : il suffit de la recalculer\n'
   '  // quand cette couleur change.\n'
   '  if (!GetWidget() || !glyphe_pref_registrar_.prefs()) {\n'
   '    return;\n'
   '  }\n'
   '  const bool follow = glyphe_pref_registrar_.prefs()->GetBoolean(\n'
   '      prefs::kGlypheFollowPageColor);\n'
   '  std::optional<SkColor> color;\n'
   '  if (follow && web_contents()) {\n'
   '    color = web_contents()->GetThemeColor();\n'
   '    if (!color) {\n'
   '      color = web_contents()->GetBackgroundColor();\n'
   '    }\n'
   '  }\n'
   '  if (follow == glyphe_follow_page_ && color == glyphe_page_color_) {\n'
   '    return;\n'
   '  }\n'
   '  glyphe_follow_page_ = follow;\n'
   '  glyphe_page_color_ = color;\n'
   '  GetWidget()->ThemeChanged();\n'
   '}\n\n'
   'void ContentsWebView::DidChangeThemeColor() {\n'
   '  UpdateGlyphePageColor();\n'
   '}\n\n'
   'void ContentsWebView::OnBackgroundColorChanged() {\n'
   '  UpdateGlyphePageColor();\n'
   '}\n',
   'void ContentsWebView::UpdateGlyphePageColor() {\n'
   '  UpdateGlyphePageColorFor(/*immediate=*/true);\n'
   '}\n\n'
   'void ContentsWebView::UpdateGlyphePageColorFor(bool immediate) {\n'
   '  // La fenêtre garde la couleur affichée et gère le fondu.\n'
   '  views::Widget* widget = GetWidget();\n'
   '  if (!widget) {\n'
   '    return;\n'
   '  }\n'
   '  BrowserView* browser_view =\n'
   '      BrowserView::GetBrowserViewForNativeWindow(widget->GetNativeWindow());\n'
   '  if (browser_view && browser_view->browser_widget()) {\n'
   '    browser_view->browser_widget()->UpdateGlyphePageColor(immediate);\n'
   '  }\n'
   '}\n\n'
   'void ContentsWebView::DidChangeThemeColor() {\n'
   '  UpdateGlyphePageColorFor(/*immediate=*/false);\n'
   '}\n\n'
   'void ContentsWebView::OnBackgroundColorChanged() {\n'
   '  UpdateGlyphePageColorFor(/*immediate=*/false);\n'
   '}\n'),
  (CWV + '.cc',
   '      ui::SetGlypheRedNight(glyphe_on);\n'
   '      ui::ColorProviderManager::Get().ResetColorProviderCache();\n'
   '      ui::NativeTheme::GetInstanceForNativeUi()->NotifyOnNativeThemeUpdated();\n'
   '    }\n',
   '      ui::SetGlypheRedNight(glyphe_on);\n'
   '      ui::ColorProviderManager::Get().ResetColorProviderCache();\n'
   '      ui::NativeTheme::GetInstanceForNativeUi()->NotifyOnNativeThemeUpdated();\n'
   '      UpdateGlyphePageColor();\n'
   '    }\n'),
  (CWV + '.cc',
   '#include "chrome/browser/ui/views/frame/contents_web_view.h"\n',
   '#include "chrome/browser/ui/views/frame/contents_web_view.h"\n\n'
   '#include "chrome/browser/ui/views/frame/browser_view.h"\n'
   '#include "chrome/browser/ui/views/frame/browser_widget.h"\n'),
  (CWV + '.h',
   '  std::optional<SkColor> glyphe_page_color_;\n'
   '  bool glyphe_follow_page_ = false;\n',
   '  void UpdateGlyphePageColorFor(bool immediate);\n'),
]

# Zone libre de la barre d'onglets (après le « + ») restée à l'ancienne
# couleur : un changement de thème ne redessine que les vues qui le demandent,
# et ThemedBackground (fond de la région des onglets) ne le demandait pas.
# Onglets et boutons se redessinaient, pas le fond entre eux et les boutons
# de fenêtre.
EDITS += [
  ('chrome/browser/ui/views/frame/themed_background.h',
   '  void Paint(gfx::Canvas* canvas, views::View* view) const override;\n',
   '  void Paint(gfx::Canvas* canvas, views::View* view) const override;\n'
   '  // Glyphe : redessin à chaque changement de couleurs (couleur de page).\n'
   '  void OnViewThemeChanged(views::View* view) override;\n'),
  ('chrome/browser/ui/views/frame/themed_background.cc',
   'void ThemedBackground::Paint(gfx::Canvas* canvas, views::View* view) const {\n',
   'void ThemedBackground::OnViewThemeChanged(views::View* view) {\n'
   '  views::Background::OnViewThemeChanged(view);\n'
   '  view->SchedulePaint();\n'
   '}\n\n'
   'void ThemedBackground::Paint(gfx::Canvas* canvas, views::View* view) const {\n'),
]
