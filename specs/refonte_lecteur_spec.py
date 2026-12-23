"""Bluelium : lecteur flottant, boutons de 30 et barre de 38.

S'applique après finitions.
"""

NEW_FILES = {
}

EDITS = [
  ('chrome/browser/ui/views/overlay/back_to_tab_button.cc',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '\n'
     'namespace {\n'
     '\n'
     'constexpr int kBackToTabButtonVerticalMargin = 5;\n'
     'constexpr int kBackToTabButtonHorizontalMargin = 28;\n'
     'constexpr int kBackToTabButtonSize = 24;\n'
     'constexpr int kBackToTabButtonIconSize = 16;\n'
     '\n',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '#include "ui/views/animation/ink_drop.h"\n'
     '#include "ui/views/background.h"\n'
     '\n'
     'namespace {\n'
     '\n'
     'constexpr int kBackToTabButtonMargin = 6;  // Bluelium : à gauche\n'
     'constexpr int kBackToTabButtonSize = 30;  // Bluelium\n'
     'constexpr int kBackToTabButtonIconSize = 18;\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/back_to_tab_button.cc',
     '\n'
     '  // Accessibility.\n',
     '\n'
     "  // Bluelium : bouton posé sur l'image, fond sombre au rayon 10.\n"
     '  SetBackground(views::CreateRoundedRectBackground(\n'
     '      SkColorSetARGB(0x9E, 10, 20, 36), 10));\n'
     '  views::InkDrop::Get(this)->SetLayerRegion(views::LayerRegion::kAbove);\n'
     '\n'
     '  // Accessibility.\n'),
  ('chrome/browser/ui/views/overlay/back_to_tab_button.cc',
     'void OverlayWindowBackToTabButton::SetPosition(const gfx::Size& size) {\n'
     '  views::ImageButton::SetPosition(gfx::Point(\n'
     '      size.width() - kBackToTabButtonSize - kBackToTabButtonHorizontalMargin,\n'
     '      kBackToTabButtonVerticalMargin));\n'
     '}\n',
     'void OverlayWindowBackToTabButton::SetPosition(const gfx::Size& size) {\n'
     '  views::ImageButton::SetPosition(\n'
     '      gfx::Point(kBackToTabButtonMargin, kBackToTabButtonMargin));\n'
     '}\n'),
  ('chrome/browser/ui/views/overlay/close_image_button.cc',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '\n'
     'namespace {\n'
     '\n'
     'constexpr int kCloseButtonTopMargin = 5;\n'
     'constexpr int kCloseButtonMargin = 4;\n'
     'constexpr int kCloseButtonSize = 24;\n'
     'constexpr int kCloseButtonIconSize = 16;\n'
     '\n',
     '#include "ui/views/accessibility/view_accessibility.h"\n'
     '#include "ui/views/animation/ink_drop.h"\n'
     '#include "ui/views/background.h"\n'
     '\n'
     'namespace {\n'
     '\n'
     'constexpr int kCloseButtonTopMargin = 6;\n'
     'constexpr int kCloseButtonMargin = 6;\n'
     'constexpr int kCloseButtonSize = 30;  // Bluelium\n'
     'constexpr int kCloseButtonIconSize = 18;\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/close_image_button.cc',
     '                                               kCloseButtonIconSize));\n'
     '\n',
     '                                               kCloseButtonIconSize));\n'
     '\n'
     "  // Bluelium : bouton posé sur l'image, fond sombre au rayon 10.\n"
     '  SetBackground(views::CreateRoundedRectBackground(\n'
     '      SkColorSetARGB(0x9E, 10, 20, 36), 10));\n'
     '  views::InkDrop::Get(this)->SetLayerRegion(views::LayerRegion::kAbove);\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/overlay_window_image_button.cc',
     '  views::InkDrop::Get(this)->SetBaseColor(kColorPipWindowForeground);\n'
     '  views::InstallCircleHighlightPathGenerator(this);\n'
     '\n',
     '  views::InkDrop::Get(this)->SetBaseColor(kColorPipWindowForeground);\n'
     '  // Bluelium : rayon des contrôles.\n'
     '  views::InstallRoundRectHighlightPathGenerator(this, gfx::Insets(), 10);\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/playback_image_button.cc',
     '\n'
     'constexpr int kPlaybackButtonIconSize = 24;\n'
     '\n',
     '\n'
     'constexpr int kPlaybackButtonIconSize = 20;  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/playback_image_button.cc',
     '          : vector_icons::kPlayArrowOldIcon,\n'
     '      ui::kColorSysOnSecondaryContainer, kPlaybackButtonIconSize);\n'
     '  pause_image_ = ui::ImageModel::FromVectorIcon(\n',
     '          : vector_icons::kPlayArrowOldIcon,\n'
     '      kColorPipWindowForeground, kPlaybackButtonIconSize);\n'
     '  pause_image_ = ui::ImageModel::FromVectorIcon(\n'),
  ('chrome/browser/ui/views/overlay/playback_image_button.cc',
     'void PlaybackImageButton::SetPlayButtonBackground() {\n'
     '  SetBackground(views::CreatePillBackground(ui::kColorSysSecondaryContainer));\n'
     '}\n'
     '\n'
     'void PlaybackImageButton::SetPauseButtonBackground() {\n'
     '  SetBackground(\n'
     '      views::CreatePillBackground(SkColorSetARGB(0x33, 0xFF, 0xFF, 0xFF)));\n'
     '}\n',
     'void PlaybackImageButton::SetPlayButtonBackground() {\n'
     '  // Bluelium : sans fond, le bouton est dans la barre du bas.\n'
     '}\n'
     '\n'
     'void PlaybackImageButton::SetPauseButtonBackground() {\n'
     '}\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '// Size for action buttons.\n'
     'constexpr gfx::Size kActionButtonSize(28, 28);\n'
     '\n',
     '// Size for action buttons.\n'
     'constexpr gfx::Size kActionButtonSize(30, 30);  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '  overlay_window->OnRootViewReady();\n'
     '\n',
     '  overlay_window->OnRootViewReady();\n'
     '\n'
     '  // Bluelium : coins de 16 sur Linux ; macOS et Windows 11 arrondissent la\n'
     '  // fenêtre eux-mêmes.\n'
     '#if BUILDFLAG(IS_LINUX)\n'
     '  if (ui::Layer* root_layer = overlay_window->GetRootView()->layer()) {\n'
     '    root_layer->SetRoundedCornerRadius(gfx::RoundedCornersF(16));\n'
     '    root_layer->SetIsFastRoundedCorner(true);\n'
     '  }\n'
     '#endif\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '  auto controls_scrim_view = std::make_unique<views::View>();\n'
     '  controls_scrim_view->SetBackground(\n'
     '      views::CreateSolidBackground(kColorPipWindowScrimFull));\n'
     '\n',
     '  auto controls_scrim_view = std::make_unique<views::View>();\n'
     "  // Bluelium : pas de voile sur l'image, chaque commande a son fond.\n"
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '          base::Unretained(this)));\n'
     '  play_pause_controls_view->SetSize({kCenterButtonSize, kCenterButtonSize});\n'
     '\n',
     '          base::Unretained(this)));\n'
     '  play_pause_controls_view->SetSize(kActionButtonSize);  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '  auto controls_bottom_scrim_view = std::make_unique<views::View>();\n'
     '  controls_bottom_scrim_view->SetBackground(\n'
     '      std::make_unique<GradientBackground>(\n'
     '          SkColor4f::FromColor(GetColorProvider()->GetColor(\n'
     '              kColorPipWindowScrimBottomGradientStart)),\n'
     '          SkColor4f::FromColor(GetColorProvider()->GetColor(\n'
     '              kColorPipWindowScrimBottomGradientEnd))));\n'
     '\n'
     '  auto favicon_view = std::make_unique<views::ImageView>();\n',
     '  auto controls_bottom_scrim_view = std::make_unique<views::View>();\n'
     '  auto favicon_view = std::make_unique<views::ImageView>();\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '          /*use_squiggly_line=*/false,\n'
     '          /*playing_foreground_color_id=*/ui::kColorSysPrimary,\n'
     '          /*playing_background_color_id=*/ui::kColorSysStateDisabled,\n'
     '          /*paused_foreground_color_id=*/ui::kColorSysStateDisabled,\n'
     '          /*paused_background_color_id=*/ui::kColorSysStateDisabled,\n',
     '          /*use_squiggly_line=*/false,\n'
     '          /*playing_foreground_color_id=*/kColorPipWindowForeground,\n'
     '          /*playing_background_color_id=*/ui::kColorSysStateDisabled,\n'
     '          /*paused_foreground_color_id=*/kColorPipWindowForeground,\n'
     '          /*paused_background_color_id=*/ui::kColorSysStateDisabled,\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '                                                  views::style::STYLE_BODY_4);\n'
     '  timestamp->SetEnabledColor(ui::kColorSysOnSurfaceSubtle);\n'
     '  timestamp->SetBackgroundColor(SK_ColorTRANSPARENT);\n'
     '  timestamp->SetHorizontalAlignment(gfx::ALIGN_LEFT);\n'
     '\n',
     '                                                  views::style::STYLE_BODY_4);\n'
     '  timestamp->SetEnabledColor(kColorPipWindowForeground);\n'
     '  timestamp->SetBackgroundColor(SK_ColorTRANSPARENT);\n'
     '  timestamp->SetHorizontalAlignment(gfx::ALIGN_RIGHT);  // Bluelium\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '      controls_container_view_->AddChildView(std::move(minimize_button));\n'
     '  back_to_tab_button_ =\n',
     '      controls_container_view_->AddChildView(std::move(minimize_button));\n'
     "  // Bluelium : deux boutons en haut, revenir à l'onglet et fermer.\n"
     '  minimize_button_->SetVisible(false);\n'
     '  back_to_tab_button_ =\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '      controls_container_view_->AddChildView(std::move(close_controls_view));\n'
     '\n',
     '      controls_container_view_->AddChildView(std::move(close_controls_view));\n'
     '\n'
     '  // Bluelium : barre de 38 au rayon 10, sous les commandes de lecture.\n'
     '  auto controls_bar_view = std::make_unique<views::View>();\n'
     '  controls_bar_view->SetBackground(views::CreateRoundedRectBackground(\n'
     '      SkColorSetARGB(0x9E, 10, 20, 36), 10));\n'
     '  controls_bar_view_ = playback_controls_container_view_->AddChildView(\n'
     '      std::move(controls_bar_view));\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '\n'
     '  constexpr int kTopControlsHeight = 34;\n'
     '  constexpr int kBottomControlsHeight = 64;\n'
     '  constexpr int kTopScrimHeight = 160;\n'
     '  constexpr int kBottomScrimHeight = 160;\n'
     '  constexpr int kFaviconLeftMargin = 8;\n'
     '  constexpr int kFaviconTopMargin = 5;\n'
     '  constexpr int kFaviconRightMargin = 4;\n'
     '  constexpr int kOriginTopMargin = 5;\n'
     '  constexpr int kOriginHeight = 24;\n'
     '  constexpr int kOriginRightMargin = 80;\n'
     '  constexpr int kProgressBarHeight = 26;\n'
     '  constexpr int kCenterControlMargin = 16;\n'
     '  constexpr int kBottomControlsHorizontalMargin = 12;\n'
     '  constexpr int kBottomControlsVerticalMargin = 4;\n'
     '  constexpr int kTimestampHorizontalMargin = 16;\n'
     '  constexpr int kTimestampVerticalMargin = 10;\n'
     '  constexpr int kTimestampHeight = 16;\n'
     '\n',
     '\n'
     '  constexpr int kTopControlsHeight = 42;\n'
     '  constexpr int kBottomControlsHeight = 50;\n'
     '  constexpr int kTopScrimHeight = 72;\n'
     '  constexpr int kBottomScrimHeight = 160;\n'
     '  constexpr int kFaviconLeftMargin = 42;  // Bluelium : 6 + 30 + 6\n'
     '  constexpr int kFaviconTopMargin = 9;\n'
     '  constexpr int kFaviconRightMargin = 4;\n'
     '  constexpr int kOriginTopMargin = 9;\n'
     '  constexpr int kOriginHeight = 24;\n'
     '  constexpr int kOriginRightMargin = 42;\n'
     '  constexpr int kCenterControlMargin = 16;\n'
     '  // Bluelium : barre du bas.\n'
     '  constexpr int kBarMargin = 6;\n'
     '  constexpr int kBarHeight = 38;\n'
     '  constexpr int kBarPadding = 4;\n'
     '  constexpr int kBarSpacing = 10;\n'
     '  constexpr int kProgressBarHeight = 26;\n'
     '  constexpr int kTimestampHeight = 18;\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '\n'
     '  minimize_button_->SetPosition(GetBounds().size());\n'
     '  back_to_tab_button_->SetPosition(GetBounds().size());\n',
     '\n'
     '  minimize_button_->SetSize(gfx::Size());  // Bluelium\n'
     '  back_to_tab_button_->SetPosition(GetBounds().size());\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '\n'
     '  play_pause_controls_view_->SetPosition(center_control_position);\n'
     '  replay_10_seconds_button_->SetPosition(center_left_control_position);\n'
     '  forward_10_seconds_button_->SetPosition(center_right_control_position);\n'
     '\n'
     '  // The previous and next track buttons are placed on the top left/right\n'
     '  // edges of the bottom controls area.\n'
     '  previous_track_controls_view_->SetPosition(\n'
     '      {bottom_controls_bounds.x() + kBottomControlsHorizontalMargin,\n'
     '       bottom_controls_bounds.y() + kBottomControlsVerticalMargin});\n'
     '  next_track_controls_view_->SetPosition(\n'
     '      {bottom_controls_bounds.x() + bottom_controls_bounds.width() -\n'
     '           (kBottomControlsHorizontalMargin + kActionButtonSize.width()),\n'
     '       bottom_controls_bounds.y() + kBottomControlsVerticalMargin});\n'
     '\n'
     '  // The previous and next track buttons are always both visible if at least\n'
     '  // one of them is visible.\n'
     '  const bool should_enable_prev =\n',
     '\n'
     '  // Bluelium : lecture, pistes si le site en propose, progression, temps, son.\n'
     '  const gfx::Rect bar(kBarMargin, bounds.height() - kBarMargin - kBarHeight,\n'
     '                      bounds.width() - 2 * kBarMargin, kBarHeight);\n'
     '  controls_bar_view_->SetBoundsRect(bar);\n'
     '  const int button_y = bar.y() + (kBarHeight - kActionButtonSize.height()) / 2;\n'
     '  int left = bar.x() + kBarPadding;\n'
     '  int right = bar.right() - kBarPadding;\n'
     '\n'
     '  const bool should_enable_prev =\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '\n'
     '  // The progress bars should take up all the space that is left after the\n'
     '  // previous and next buttons. Here we calculate how much horizontal space\n'
     '  // one of those buttons takes up and use that to calculate the width and x\n'
     '  // position of the progress view.\n'
     '  constexpr int kPreviousNextTrackWidthPlusHorizontalMargins =\n'
     '      kBottomControlsHorizontalMargin + kActionButtonSize.width();\n'
     '  const int used_horizontal_space_left_of_progress_bar =\n'
     '      should_show_prev_next ? kPreviousNextTrackWidthPlusHorizontalMargins\n'
     '                            : kBottomControlsHorizontalMargin;\n'
     '  progress_view_->SetPosition(\n'
     '      {bottom_controls_bounds.x() + used_horizontal_space_left_of_progress_bar,\n'
     '       bottom_controls_bounds.y() + kBottomControlsVerticalMargin});\n'
     '  progress_view_->SetSize(\n'
     '      {bounds.width() - (2 * used_horizontal_space_left_of_progress_bar),\n'
     '       kProgressBarHeight});\n'
     '\n'
     '  gfx::Point timestamp_position(\n'
     '      bottom_controls_bounds.x() + kTimestampHorizontalMargin,\n'
     '      bottom_controls_bounds.y() + bottom_controls_bounds.height() -\n'
     '          kTimestampVerticalMargin - kTimestampHeight);\n'
     '  const int max_timestamp_width =\n'
     '      bottom_controls_bounds.width() - (2 * kTimestampHorizontalMargin);\n'
     '  timestamp_->SetPosition(timestamp_position);\n'
     '  timestamp_->SetSize({max_timestamp_width, kTimestampHeight});\n'
     '  timestamp_->SetVisible(!is_live_);\n'
     '\n'
     '  live_status_->SetPosition(timestamp_position);\n'
     '  live_status_->SetMaximumWidthSingleLine(max_timestamp_width);\n'
     '  live_status_->SetSize(\n'
     '      {live_status_->GetPreferredSize({max_timestamp_width, kTimestampHeight})\n'
     '           .width(),\n'
     '       kTimestampHeight});\n'
     '  live_status_->SetVisible(is_live_);\n'
     '\n'
     '  gfx::Rect live_caption_button_bounds(\n'
     '      bottom_controls_bounds.right() - kBottomControlsHorizontalMargin -\n'
     '          kActionButtonSize.width(),\n'
     '      bottom_controls_bounds.bottom() - kBottomControlsVerticalMargin -\n'
     '          kActionButtonSize.height(),\n'
     '      live_caption_button_->width(), live_caption_button_->height());\n'
     '\n'
     '  live_caption_button_->SetPosition(live_caption_button_bounds.origin());\n'
     '\n'
     '  if (toggle_mute_button_) {\n'
     '    toggle_mute_button_->SetPosition(\n'
     '        {live_caption_button_bounds.x() - kActionButtonSize.width() - 4,\n'
     '         live_caption_button_bounds.y()});\n'
     '  }\n'
     '\n',
     '\n'
     '  if (should_show_prev_next) {\n'
     '    previous_track_controls_view_->SetPosition({left, button_y});\n'
     '    left += kActionButtonSize.width();\n'
     '  }\n'
     '  play_pause_controls_view_->SetVisible(show_play_pause_button_);\n'
     '  if (show_play_pause_button_) {\n'
     '    play_pause_controls_view_->SetPosition({left, button_y});\n'
     '    left += kActionButtonSize.width();\n'
     '  }\n'
     '  if (should_show_prev_next) {\n'
     '    next_track_controls_view_->SetPosition({left, button_y});\n'
     '    left += kActionButtonSize.width();\n'
     '  }\n'
     '  left += kBarSpacing;\n'
     '\n'
     '  const gfx::Rect live_caption_button_bounds(\n'
     '      right - kActionButtonSize.width(), button_y, kActionButtonSize.width(),\n'
     '      kActionButtonSize.height());\n'
     '  live_caption_button_->SetPosition(live_caption_button_bounds.origin());\n'
     '  if (toggle_mute_button_) {\n'
     '    right -= kActionButtonSize.width();\n'
     '    toggle_mute_button_->SetPosition({right, button_y});\n'
     '  } else {\n'
     '    right -= 6;\n'
     '  }\n'
     '\n'
     '  // Le temps garde la même largeur du début à la fin de la vidéo.\n'
     '  const int time_y = bar.y() + (kBarHeight - kTimestampHeight) / 2;\n'
     '  int time_width = position_.duration() >= base::Hours(1) ? 52 : 36;\n'
     '  if (is_live_) {\n'
     '    time_width =\n'
     '        live_status_->GetPreferredSize({bar.width(), kTimestampHeight}).width();\n'
     '  }\n'
     '  right -= time_width;\n'
     '  timestamp_->SetBoundsRect({right, time_y, time_width, kTimestampHeight});\n'
     '  timestamp_->SetVisible(!is_live_);\n'
     '  live_status_->SetBoundsRect({right, time_y, time_width, kTimestampHeight});\n'
     '  live_status_->SetVisible(is_live_);\n'
     '  right -= kBarSpacing;\n'
     '\n'
     '  progress_view_->SetBoundsRect(\n'
     '      {left, bar.y() + (kBarHeight - kProgressBarHeight) / 2,\n'
     '       std::max(0, right - left), kProgressBarHeight});\n'
     '\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '\n'
     '  // The play/pause button and replay/forward 10 seconds buttons should not be\n'
     '  // visible while dragging the progress bar or for live media.\n'
     '  const bool is_dragging_progress_bar =\n'
     '      progress_view_drag_state_ ==\n'
     '      global_media_controls::DragState::kDragStarted;\n'
     '  play_pause_controls_view_->SetVisible(show_play_pause_button_ &&\n'
     '                                        !is_dragging_progress_bar);\n'
     '  replay_10_seconds_button_->SetVisible(!is_dragging_progress_bar && !is_live_);\n'
     '  forward_10_seconds_button_->SetVisible(!is_dragging_progress_bar &&\n'
     '                                         !is_live_);\n'
     '}\n',
     '\n'
     '  // Bluelium : les flèches du clavier avancent et reculent.\n'
     '  replay_10_seconds_button_->SetVisible(false);\n'
     '  forward_10_seconds_button_->SetVisible(false);\n'
     '}\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.cc',
     '  if (!is_live_) {\n'
     '    timestamp_->SetText(base::StrCat(\n'
     '        {global_media_controls::GetFormattedDuration(current_time), u" / ",\n'
     '         global_media_controls::GetFormattedDuration(duration)}));\n'
     '  }\n',
     '  if (!is_live_) {\n'
     '    // Bluelium : le temps écoulé seul, la barre dit le reste.\n'
     '    timestamp_->SetText(\n'
     '        global_media_controls::GetFormattedDuration(current_time));\n'
     '  }\n'),
  ('chrome/browser/ui/views/overlay/video_overlay_window_views.h',
     '  raw_ptr<views::View> vc_controls_container_view_ = nullptr;\n'
     '  raw_ptr<views::ImageView> favicon_view_ = nullptr;\n',
     '  raw_ptr<views::View> vc_controls_container_view_ = nullptr;\n'
     '  // Bluelium : fond de la barre du bas.\n'
     '  raw_ptr<views::View> controls_bar_view_ = nullptr;\n'
     '  raw_ptr<views::ImageView> favicon_view_ = nullptr;\n'),
]
