# Audit géométrique et finition des contours Bluelium

Date : 30 novembre 2026 — Branche : `polish-bordures` (issue de `polish-interface`).  
Base de référence : Helium / Chromium `158.0.8127.88`, direction artistique validée (`Instrument Sans`, accent bleu « Électrique », sobriété).  
Périmètre : rayons de coins, concentricité, grille d’espacements 4 px, cibles cliquables, alignements optiques, hairlines/bordures, ombres et continuité de courbure (squircles).  
Hors périmètre (laissés à l’autre agent sur `polish-interface`) : couleur du chevron du geste retour (`motion_spec.py`), fond de l’onglet IA en mode Nuit, pastille du groupe d’extensions (`extensions_group_spec.py`) et couleurs PDF.js en mode Nuit.

---

## 1. Système géométrique Bluelium (échelle de référence)

### 1.1 Échelle de rayons de coins

Une échelle restreinte de six crans, complétée par la pilule (`full`), régit l’ensemble de l’interface native et WebUI :

| Jeton | Valeur | Rôle dans Bluelium |
|---|---:|---|
| `--bluelium-radius-xs` | **4 px** | Micro-badges (cible de vue divisée `20×20`), cellules internes concentriques (sélecteur horaire dans un conteneur `12 px` à marge `8 px`), petits indicateurs. |
| `--bluelium-radius-sm` | **6 px** | Éléments internes concentriques dans un conteneur `8–10 px` (segment actif d’onglet divisé `8 − 2 = 6`, badges/puces internes de la barre d’adresse `10 − 4 = 6`). |
| `--bluelium-radius-md` | **8 px** | Contrôles de premier rang : onglets, boutons et champs PDF.js, puces horaires hors conteneur, segments actifs du panneau IA (`10 − 2 = 8`), zone du jeu hors ligne. |
| *(transition)* | **10 px** | Conteneurs compacts de hauteur 30–32 px ou page web en retrait : barre d’adresse (`h = 30`), groupe segmenté du panneau IA (`R_out = 10` → `R_in = 8`), page web (`GetGenericFrameRadius = 10`, concentrique dans une fenêtre Linux `16 px` à marge `6 px`). |
| `--bluelium-radius-lg` | **12 px** | Cartes WebUI (`--cr-card-border-radius`), menus, popovers, dialogues (`kMenuRadius`, `kDialogRadius`, PDF.js `.menuContainer` / `.doorHanger` / `dialog`), sélecteur horaire `#glyphePicker`, carte d’import Helium. |
| `--bluelium-radius-xl` | **16 px** | Enveloppe de fenêtre Linux (`R_page 10 + retrait 6 = 16`), omnibox déployée (`kOmniboxExpandedRadius`). |
| *(capsule / rond)* | **22–24 px / `999px`** | Pastille circulaire du geste retour (`r = 22`, diamètre `44 px`), capsule HUD « Maintenir ⌘Q » (`h = 48`, `r = 24`), boutons ronds de barre d’outils (`30×30`, `r = 15`), pastilles de profils (`999px`). |

**Règle de concentricité :** tout élément arrondi imbriqué dans un conteneur arrondi respecte :

$$R_{\text{intérieur}} = \max\!\bigl(4\,\text{px},\; R_{\text{extérieur}} - \text{marge}\bigr)$$

Lorsque $R_{\text{intérieur}} = R_{\text{extérieur}}$, les centres des deux arcs ne coïncident plus : l’écart en diagonale à 45° gonfle de $\Delta = (\sqrt{2}-1)\cdot m \approx 0{,}414\cdot m$, produisant l’effet de « coin pincé ».

### 1.2 Grille d’espacements, cibles cliquables et calibrage optique

- **Grille stricte de 4 px** : `4 / 8 / 12 / 16 / 20 / 24 / 32 / 48 px` pour toutes les marges, paddings, gaps et hauteurs de conteneurs. Les pas de `2 px` sont réservés aux micro-insets internes nécessaires à la concentricité (`group_` du panneau IA, segment divisé) et à l’écart dense inter-boutons de la barre d’outils.
- **Cibles cliquables (desktop)** : **28 px minimum** sur tout bouton, puce ou cellule interactive (`28 px` pour les segments IA, touches du HUD ⌘Q, puces et cellules horaires, boutons PDF.js et pastilles d’onboarding ; `30 px` pour la barre d’outils ; `32 px` pour les onglets et boutons de fenêtre Linux).
- **Axes d’alignement** :
  - **Barre d’onglets (`h = 38 px`)** : axe horizontal optique unique à **`y = 20 px`** (pastilles `y = 4..36`, favicons, titres, séparateurs, bouton `+`, boutons de fenêtre Linux `32×32` à `y = 4..36`, feux tricolores macOS à `y = 20`).
  - **Barre d’outils (`h = 40 px`)** : rangée centrée de hauteur `30 px` (champ d’adresse, boutons ronds `30×30`, bouclier uBlock, bouton IA).
  - **Tailles optiques d’icônes** : `14 px` (micro-icône de vue divisée), `16 px` (favicons, icônes de panneaux/menus), `18 px` (barre d’outils, bouclier, bouton `+`), `24 px` (logos de cartes).
- **Bordures et traits** : `1 px` physique en HiDPI (`0.5px` CSS sous `@media (min-resolution: 2dppx)` ; `UndoDeviceScaleFactor()` en Skia) ; bordures `inset` quand un contenu est rogné par un rayon ; aucune double bordure à la jonction de deux surfaces.
- **Ombres (3 niveaux)** :
  1. *Repos / barre* : pas d’ombre portée (hiérarchie par surface tonale ou hairline).
  2. *Cartes WebUI* : bordure intérieure subtile + ombre douce bicouche (`0 1px 2px` + `0 6px 16px -4px`).
  3. *Flottant (menus, popovers, dialogues PDF.js)* : bordure intérieure spéculaire en sombre (`inset 0 0 0 0.5px rgb(255 255 255 / 9%)`) + ombre noire bicouche (`0 2px 6px` + `0 12px 32px -4px`), sans halo gris sale.

---

## 2. Tableau complet des valeurs géométriques recensées

Légende statut : **Appliqué** (corrigé sur `polish-bordures`), **Proposé (C++)** (nécessite du nouveau code C++/Obj-C++ ou un patch Chromium vérifié), **Conservé** (déjà conforme ou hors périmètre).

| Composant & source | Propriété | Valeur actuelle | Valeur proposée | Statut | Raison |
|---|---|---:|---:|---|---|
| **Fenêtre Linux** (`window_corners_spec.py:30`) | Rayon des 4 coins | `10 px` (`GetSystemWindowRadius`) | **`16 px`** (`R_page 10 + 6`) | Proposé (C++) | Concentricité avec la page en retrait de `6 px` (sinon diagonale gonflée à `8,49 px`, +41 %). |
| **Page web** (`prism_ui_spec.py:812`) | `GetGenericFrameRadius()` | `10 px` | `10 px` | Conservé | Cohérent avec fenêtre `16 px` et retrait `6 px` (`16 − 6 = 10`). |
| **Retrait page / vue divisée** (`layout_spacing_spec.py:111`) | `kSplitViewContentInset` | `5 px` (+ `1 px` bordure = `6 px`) | `5 px` (`6 px` effectifs) | Conservé | Symétrique avec `side_panel.cc` (`kContentMargin = 5`, `kResizeAreaMargin = 5`). |
| **Panneau latéral** (`chrome_layout_provider.cc:332`) | `kSidePanelContentRadius` | `8 px` (`kSmall`) | **`10 px`** | Proposé (C++) | Même rang que la page web (`10 px`) posée juste à côté ; élimine la rupture visuelle entre les deux coins adjacents. |
| **Panneau latéral** (`reference_finishing_spec.py:3`, `toolbar_final_layout_spec.py:51`) | `kContentMargin`, `kResizeAreaMargin`, `kOverlapFromToolbar` | `5`, `5`, `0` (`y = 1`) | `5`, `5`, `0` | Conservé | Aligne l’origine haute et les marges du panneau latéral avec la page web. |
| **Onglet horizontal** (`layout_spacing_spec.py:144-149`, `motion_spec.py:364`) | Hauteur peinte, position `y`, rayon | `h = 32`, `y = 4..36`, `r = 8 px` | `h = 32`, `y = 4..36`, `r = 8 px` | Conservé | Multiple de 4, centre optique `y = 20`, rayon `--bluelium-radius-md`. |
| **Onglet : favicons & croix** (`layout_spacing_spec.py:74`) | Inset haut contenu | `3 px` (centre `y = 19`) | **`4 px`** (centre `y = 20`) | **Appliqué** | Aligne favicons et croix de fermeture sur l’axe `y = 20` de la pastille `y = 4..36`. |
| **Onglet : titre** (`layout_spacing_spec.py:78-79`) | `title_bounds` `y` / `height` | `+ 3` / `- 3` (centre `y = 19`) | **`+ 4`** / **`- 4`** (centre `y = 20`) | **Appliqué** | Aligne la ligne de base du titre avec le favicon, le séparateur et le bouton `+`. |
| **Onglet : espacements** (`layout_spacing_spec.py:10,12`, `prism_ui_spec.py:814,816,824`) | Largeur, padding H, pré-titre, séparateur | `240`, `10`, `8`, `h = 14`, marge `3` | `240`, `10`, `8`, `h = 14`, marge `3` | Conservé | Équilibre vérifié sur la planche Onglet IA (écart 7 px entre onglets). |
| **Boutons de fenêtre Linux** (`layout_spacing_spec.py:88,92,99,103`) | Taille, position `y`, gap, marge droite | `30×30`, `y = 3..33` (centre `18`), gap `2`, droite `8` | **`32×32`, `y = 4..36` (centre `20`), gap `4`, droite `8`** | **Appliqué** | Aligne bords haut/bas et axe `y = 20` sur les onglets de `32 px` ; grille de 4 px stricte. |
| **Feux tricolores macOS** (`macos_traffic_lights_spec.py:16,21,24`) | Hauteur titre, bounds feux | `40 px`, `y = 13..27` / `14..26` (centre `20`) | Identique | Conservé | Déjà centré sur l’axe `y = 20`. |
| **Bouton « + » nouvel onglet** (`newtab_button_spec.py:32`, `layout_spacing_spec.py:118,121`) | Taille d’icône, centrage | `18 px`, centré `y = 20` | `18 px`, centré `y = 20` | Conservé | Même calibre optique que la barre d’outils (`18 px`), centré sans marges. |
| **Onglet divisé : segment actif** (`split_tab_spec.py:104-124`) | `kInset`, `kIconGap`, rayon | `3.0f`, `3.0f`, `6.0f` | **`2.0f`**, **`4.0f`**, `6.0f` | **Appliqué** | Concentricité exacte `8 − 2 = 6 px` ; hauteur du segment `28 px` (grille 4 px) ; gap `4 px`. |
| **Onglet divisé : cible de survol** (`split_tab_hover_spec.py:251-278, 382-409`) | Rayon pilule (après `Inset(1)`), badge, marge D, rayon badge | `r = 8.0f`, badge `18×18`, marge `6.0f`, `r_badge = 5.0f` | **`r = 7.0f`**, badge **`20×20`**, marge **`5.0f`**, **`r_badge = 4.0f`** | **Appliqué** | Concentricité exacte `8 − 1 = 7 px` ; marges symétriques `5/5/5` dans les `30 px` intérieurs ; rayon badge `4 px` sur l’échelle. |
| **Barre d’outils : boutons** (`prism_ui_spec.py:828-844`, `reference_finishing_spec.py:3`) | Hauteur, icône, inset, gap, rayon | `30 px`, `18 px`, `Insets(6)`, `2 px`, `r = 15` (cercle) | Identique | Conservé | `18 + 2×6 = 30`, cibles >= 28 px, icônes optiquement homogènes. |
| **Bouclier uBlock** (`toolbar_declutter_spec.py:104-107`, `blocker_toolbar_spec.py:3`) | Min size, icône, gap, insets, rayon | `30×30`, `18 px`, `4 px`, `TLBR(0,7,0,9)` / `VH(0,6)`, `r = 15` | Identique | Conservé | Compensation optique `7 / 9` justifiée par le blanc interne du glyphe bouclier vs le bord net des chiffres. |
| **Pastille groupe d’extensions** (`extensions_group_spec.py:60-61, 115-119`) | Padding H, rayon, contour OLED/Nuit | `3 px`, `10.0f`, `stroke = 1.0f` DIP | *Proposé (après l’autre agent)* : `4 px`, `10.0f`, hairline `1 px` physique | Proposé (C++) | Sujet laissé à l’autre agent ; hairline HiDPI + grille 4 px à appliquer ensuite. |
| **Barre d’adresse (omnibox)** (`prism_ui_spec.py:826, 857`) | Hauteur, rayon | `30 px`, `10 px` | `30 px`, `10 px` | Conservé | Cohérent avec la barre d’outils de `30 px`. |
| **Badges/chips dans l’omnibox** (`layout_constants.cc:53,57`) | `kLocationBarChildInteriorPadding`, `kLocationBarChildCornerRadius` | `3 px`, **`12 px`** | `3 px`, **`6 px`** (ou `7 px`) | Proposé (C++) | Anti-concentrique dans Chromium 158 : un badge de rayon `12 px` déborde optiquement dans une barre de rayon `10 px` (`10 − 3 = 7 → 6 px`). |
| **Omnibox déployée** (`chrome_layout_provider.cc:342`) | `kOmniboxExpandedRadius` | `16 px` (`kMedium`) | `16 px` | Conservé | Déjà sur le cran `--bluelium-radius-xl`. |
| **Mode « Trait fin » OLED/Nuit** (`dark_outline_spec.py:53,84,119,157`) | Épaisseur des traits (onglet, séparateur, ligne toolbar, anneau IA) | `scale` (1 px phys.) sur onglet/séparateur ; `1.f` DIP sur toolbar & anneau IA | **`scale` (1 px physique) partout**, anneau IA en retrait d’½ px physique | Proposé (C++) | Unifie l’épaisseur des hairlines et pointillés en HiDPI (Retina / Wayland 200 %). |
| **Panneau IA : en-tête** (`assistant_spec.py:444, 593`) | Hauteur, marges, gap | `48 px`, `TLBR(7, 10, 7, 9)`, gap `4` | `48 px`, **`TLBR(8, 12, 8, 8)`**, gap `4` | **Appliqué** | Grille 4 px stricte ; centrage vertical exact `(48 − 32)/2 = 8` ; marge droite `8 + 7 = 15 px` compensant le bouton `×` `30×30`. |
| **Panneau IA : groupe segmenté** (`assistant_spec.py:450-464, 506, 626, 663`) | Inset groupe, rayon groupe, rayon segment actif, hauteur bouton | `Insets(3)`, `r_out = 10`, `r_in = 8`, `min_h = 28` | **`Insets(2)`**, `r_out = 10`, `r_in = 8`, `min_h = 28` | **Appliqué** | Concentricité mathématique exacte `10 − 2 = 8 px` ; hauteur totale `32 px` alignée sur les onglets. |
| **Panneau IA : icônes d’en-tête** (`assistant_spec.py:474`, `assistant_extensions_spec.py:89`) | Taille icônes `extension_` et `close` | `16 px` dans `30×30` | **`18 px`** dans `30×30` | Proposé (C++) | Aligne la taille optique des icônes d’action sur la barre d’outils (`18 px` dans `30×30`). |
| **Menus & bulles Chromium** (`layout_provider.cc:212-215`, `menu_config.cc:90-93`, `bubble_border.cc:756`) | Rayon, `item_vertical_margin`, `separator_height`, bordure | `r = 12 px`, `margin = 6`, `sep = 17`, `stroke = 1.2f` | `r = 12 px`, `margin = 4` ou `8`, `sep = 16`, hairline `1.0f` / `0.5` phys., ombre sombre propre | Proposé (C++) | Aligne menus natifs sur la grille 4 px et retire l’épaisseur fractionnaire `1.2f` + halo gris sombre. |
| **Pages internes WebUI** (`webui_prism_spec.py:63, 124`) | Jetons de rayon, `--cr-card-shadow`, `corner-shape` | `12px` seul, ombre Chromium par défaut, arcs circulaires | **Jetons `4/6/8/12/16px`, ombre bicouche `light-dark()` + bordure `inset` HiDPI `0.5px`, `superellipse(1.6)`** | **Appliqué** | Unifie les cartes Réglages/Extensions/Historique/Favoris avec zéro halo gris en sombre et courbes continues. |
| **Nuit auto : sélecteur horaire** (`night_schedule_ui_spec.py:254-335`) | Hauteur `.glyphe-time`/`.glyphe-cell`, padding `#glyphePicker`, rayon cellule, hairlines, `corner-shape` | `~25,6 px` (< 28 !), `padding: 12px`, `r_cell = 8px`, `gap: 2px`, `border: 1px` | **`min-height: 28px`, `tabular-nums`, `padding: 8px`, `r_cell = 4px` (`12−8`), `gap: 4px`, hairline `0.5px` 2×, `superellipse(1.6)`** | **Appliqué** | Cibles >= 28 px, concentricité exacte `12 − 8 = 4 px`, alignement tabulaire des heures, hairlines et courbes continues. |
| **Vignettes des thèmes** (`theme_tiles_spec.py:34`) | Position horizontale du point d’accent | `cx = 8.5`, `r = 3` (bord gauche `5.5`) | **`cx = 8`**, `r = 3` (bord gauche `5.0`) | **Appliqué** | Aligne exactement le bord gauche du point d’accent sur le champ d’adresse (`x = 5`). |
| **Carte d’import Helium** (`HeliumImportCard.svelte:188-280`) | Taille logo, `h4` `line-height`, padding profils, gap `.done`, hairline HiDPI, `corner-shape` | Logo `28 px`, padding `6px 12px`, gap `6px`, `1px` inset | **Logo `24 px` / `line-height: 24px`, `min-height: 28px` + `padding: 4px 12px`, `gap: 8px`, `0.5px` inset 2×, `superellipse(1.6)`** | **Appliqué** | Alignement optique exact du logo sur le titre, grille 4 px stricte, pilules gardées `round` (`999px`). |
| **Lecteur PDF.js** (`specs/pdfjs/bluelium.css:57-91`) | Cibles boutons, padding menus, ombres, hairlines, `corner-shape` | Pas de `min-height`, ombre unique `0 8px 28px 14%`, `border: 1px` | **`min-height: 28px`, `.menuContainer { padding: 4px }` (`12−4=8`), ombre bicouche `light-dark()` + `inset`, `0.5px` 2×, `superellipse(1.6)`** | **Appliqué** | Concentricité `12 − 4 = 8 px`, cibles >= 28 px, profondeur nette en clair et en sombre, sans toucher aux couleurs Nuit. |
| **Page hors ligne / Paquet perdu** (`offline_game_spec.py:47-53`) | Conteneur jeu (`border-radius`, courbe) | `8px`, `height: 150px`, arc circulaire | `8px` + **`superellipse(1.6)`** | **Appliqué** | Cohérence de courbure avec le reste des pages internes. |
| **Shimmer Tab** (`third_party/shimmer/` — bundle `downloads.ini`) | Courbes des cartes / champs | Bundle précompilé (arcs circulaires) | Injection feuille légère `superellipse(1.6)` + hairline `0.5px` | Proposé (C++/HTML) | Le CSS Shimmer est hors dépôt (`downloads.ini`) ; à injecter proprement via `shimmer_native_spec.py`. |
| **HUD « Maintenir ⌘Q » macOS** (`quit_hud_spec.py:10`) | Hauteur capsule, padding, touche, rayon touche, gap, leading label | `52`, `22`, `26`, `r = 7`, `spacing = 5`, `leading = 7` | **`48`** (`r = 24`), **`20`**, **`28`**, **`r = 8`**, **`spacing = 4`**, **`leading = 8`** | **Appliqué** | Grille 4 px intégrale, touches >= 28 px, capsule plus fine (`48 px`). `kCACornerCurveContinuous` proposé en Obj-C++. |
| **Geste retour/suivant** (`motion_spec.py:627-649, 974-979`) | Diamètre pastille, ombre, anneau | `44 px` (`r = 22`), ombre unique `(0, 2, blur 8, 30 %)` | `44 px` conservé ; ombre bicouche contact + ambiante | Proposé (C++/Obj-C++) | Évite tout conflit avec `motion_spec.py` (chevron réservé à l’autre agent). |

---

## 3. Corrections appliquées sur `polish-bordures`

Les modifications suivantes sont exclusivement des règles CSS ou des ajustements de constantes numériques déjà existantes dans les specs (aucune ligne ajoutée de code C++ non compilé, aucun motif `ancien` modifié, zéro empiétement sur les 4 sujets réservés à l’autre agent) :

1. **WebUI (`specs/webui_prism_spec.py`)** : déclaration des jetons `--bluelium-radius-{xs,sm,md,lg,xl}` sur `html:root`, remplacement de `--cr-card-shadow` par une ombre bicouche `light-dark()` dotée d’une bordure intérieure (`inset 1px`, puis `0.5px` sur écrans `≥ 2dppx`), et activation progressive de `corner-shape: superellipse(1.6)` sur `dialog, .card, cr-card` et `#card` (`extensions/item.css`).
2. **Lecteur PDF.js (`specs/pdfjs/bluelium.css`)** : cibles `min-height: 28px` / `min-width: 28px`, `.menuContainer, .doorHanger { padding: 4px; }` assurant la concentricité `12 − 4 = 8 px`, ombre bicouche dynamique `light-dark()` avec liseré `inset` (sans halo gris en sombre), hairlines `0.5px` sous `@media (min-resolution: 2dppx)` et `corner-shape: superellipse(1.6)`. *(Variables de couleur `--bluelium-*` intactes.)*
3. **Sélecteur horaire Nuit automatique (`specs/night_schedule_ui_spec.py`)** : `min-height: 28px`, centrage flex + `line-height: 1` + `tabular-nums` sur `.glyphe-time` et `.glyphe-cell`, concentricité exacte dans `#glyphePicker` (`padding: 8px`, `r_out = 12px`, `r_cell = 4px`), `gap: 4px` sur `.glyphe-text`, hairlines `0.5px` en 2× et `corner-shape: superellipse(1.6)`.
4. **Carte d’import Helium (`specs/reference/bluelium/onboarding/HeliumImportCard.svelte`)** : logo ramené à `24×24` face à `h4 { line-height: 24px }` pour un centrage optique exact, pastilles de profils à `min-height: 28px; padding: 4px 12px` (grille 4 px, `corner-shape` laissé `round` sur les pilules `999px`), `.done { gap: 8px }`, liseré `inset` `0.5px` en 2× et `corner-shape: superellipse(1.6)` sur la carte.
5. **Page hors ligne (`specs/offline_game_spec.py`)** : ajout de `corner-shape: superellipse(1.6)` sur `.offline .bluelium-packet`.
6. **Vignettes de thèmes (`specs/theme_tiles_spec.py`)** : recentrage du point d’accent (`cx="8.5"` → `cx="8"`) pour aligner son bord gauche (`x = 5`) sur celui de la barre d’adresse.
7. **Alignement barre d’onglets & boutons de fenêtre Linux (`specs/layout_spacing_spec.py`)** : passage des insets hauts des contenus d’onglets et titres de `+3` à `+4` (`y = 4..36`, centre exact `y = 20`), et alignement des boutons de fenêtre Linux en `32×32` à `y = 4..36` avec `gap = 4` (même axe `y = 20` et mêmes bords haut/bas que les onglets).
8. **Concentricité et grille du panneau IA (`specs/assistant_spec.py`)** : en-tête `TLBR(7, 10, 7, 9)` → `TLBR(8, 12, 8, 8)` et groupe segmenté `Insets(3)` → `Insets(2)` : concentricité exacte `10 − 2 = 8 px`, hauteur du groupe `32 px`, centrage vertical `(48 − 32)/2 = 8 px`.
9. **Concentricité de l’onglet divisé (`specs/split_tab_spec.py`, `specs/split_tab_hover_spec.py`)** : `kInset` `3.0f → 2.0f` (`8 − 2 = 6 px`, hauteur `28 px`) et `kIconGap` `3.0f → 4.0f` ; cible de survol (bande horizontale + `TabView`) : rayon après `pill.Inset(1.0f)` corrigé de `8.0f` à `7.0f`, badge `20×20`, marge droite `5.0f` (symétrique 5/5/5) et rayon du badge `4.0f`.
10. **Grille 4 px du HUD ⌘Q macOS (`specs/quit_hud_spec.py`)** : constantes normalisées `52 → 48` (rayon capsule `24`), `22 → 20`, `26 → 28` (touches >= 28 px), `cornerRadius 7 → 8`, `leading 7 → 8`, `spacing 5 → 4`.

**Vérifications exécutées :**
- Chargement sans erreur par `runpy.run_path` de chacune des 11 specs touchées ou impactées (`webui_prism_spec`, `pdfjs_spec`, `night_schedule_ui_spec`, `helium_import_ui_spec`, `offline_game_spec`, `theme_tiles_spec`, `layout_spacing_spec`, `assistant_spec`, `split_tab_spec`, `split_tab_hover_spec`, `quit_hud_spec`).
- Contrôle automatisé attestant une parité **100 % identique** des motifs `ancien` de toutes les specs avec `polish-interface` et le respect des invariants d’`apply_spec.py`.
- Simulation complète de la chaîne d’application `assistant_spec → assistant_tabs_contrast_spec → assistant_extensions_spec` et `split_tab_spec → split_tab_hover_spec` sans aucune casse d’ancre.

---

## 4. Propositions C++ et Objective-C++ (classées par impact visuel)

Tous les fichiers et symboles ci-dessous ont été vérifiés directement dans l’arbre Chromium `158.0.8127.88`.

### Priorité 1 — Impact visuel immédiat

1. **Concentricité fenêtre Linux ↔ page web (`16 px` / `10 px`)** — *Linux*
   - **Fichier :** `chrome/browser/ui/views/frame/browser_frame_view_linux.cc` (`specs/window_corners_spec.py:28-30`).
   - **Problème :** `GetRestoredCornerRadiusDip()` renvoie `GetSystemWindowRadius()` (`10 px`), identique au rayon de la page (`GetGenericFrameRadius() = 10 px`), alors que la page est en retrait de `6 px` (`1 px` bordure + `kSplitViewContentInset = 5`). Dans les coins, le cadre s’épaissit optiquement de 41 % (`8,49 px` en diagonale contre `6 px` sur les bords).
   - **Proposition :** retourner `GetSystemWindowRadius() + 6` (soit `16.0f` DIP) dans `BrowserFrameViewLinux::GetRestoredCornerRadiusDip()`. Les centres des deux arcs coïncident exactement : bande uniforme de `6,00 px` sur tout le périmètre, y compris aux 4 coins.

2. **Rayon du panneau latéral aligné sur la page web (`8 → 10 px`)** — *macOS, Linux*
   - **Fichier :** `chrome/browser/ui/views/chrome_layout_provider.cc:358-369` (vérifié en Chromium 158 : `kSidePanelContentRadius` est mappé sur `ShapeSysTokens::kSmall = 8`).
   - **Problème :** la page web (`10 px`) et le panneau latéral (onglet IA ou Personnaliser, `8 px`) sont deux surfaces sœurs séparées par `5 px`, avec des courbures d’angles différentes.
   - **Proposition :** dans `ChromeLayoutProvider::GetCornerRadiusMetric(views::ShapeContextToken, const gfx::Size&)`, traiter `case kSidePanelContentRadius: return 10;` (ou appeler `GetGenericFrameRadius()`).

3. **Concentricité des badges internes de la barre d’adresse (`12 → 6 px`)** — *macOS, Linux*
   - **Fichier :** `chrome/browser/ui/layout_constants.cc:56-57` (vérifié en Chromium 158 : `case LayoutConstant::kLocationBarChildCornerRadius: return 12;`).
   - **Problème :** Bluelium a ramené la barre d’adresse à `r = 10 px` (`prism_ui_spec.py:857`), mais les puces internes (infos site, permissions, lecteur, zoom) ont conservé `r = 12 px` avec un inset de `3 px` (`kLocationBarChildInteriorPadding = 3`). Un rayon intérieur supérieur au rayon extérieur brise la silhouette de l’omnibox.
   - **Proposition :** passer `kLocationBarChildCornerRadius` à **`6`** (`10 − 3 = 7`, arrondi au cran `6 px` de l’échelle) dans `layout_spacing_spec.py`.

4. **Hairline 1 px physique unifié en mode « Trait fin » (OLED / Nuit)** — *macOS, Linux*
   - **Fichiers :** `chrome/browser/ui/views/toolbar/toolbar_view.cc` et `chrome/browser/ui/views/toolbar/pinned_action_toolbar_button.cc` (`specs/dark_outline_spec.py:113-162`).
   - **Problème :** `HorizontalTabStyleViews::PaintSeparators` annule déjà le facteur d’échelle (`UndoDeviceScaleFactor()`), mais `ToolbarView::OnPaint` trace en `1.f` DIP (`{1.f, 1.f}`) et `PinnedActionToolbarButton::OnPaintBackground` trace un cercle `1.f` DIP (2 px physiques en Retina/200 %) au bord exact.
   - **Proposition :** envelopper les deux tracés dans `gfx::ScopedCanvas` + `const float scale = canvas->UndoDeviceScaleFactor();`, passer `setStrokeWidth(scale)` (ou `1.0f` physique pour un hairline véritable) et `intervals = {scale, scale}`, et rentrer le rayon de l’anneau IA d’un demi-pixel physique pour éviter tout rognage antialiasé.

5. **Courbes continues natives macOS (`kCACornerCurveContinuous`) sur le HUD ⌘Q** — *macOS*
   - **Fichier :** `chrome/browser/ui/cocoa/confirm_quit_panel_controller.mm` (`specs/quit_hud_spec.py:10`).
   - **Proposition :** ajouter `cap.layer.cornerCurve = kCACornerCurveContinuous;` dans `BlueliumKeyCap` (et `overlay.layer.cornerCurve = kCACornerCurveContinuous;` sur macOS < 26) pour obtenir la courbure squircle exacte de macOS sans aucun coût GPU.

### Priorité 2 — Impact visuel modéré

6. **Ombres et bordures des menus/bulles natifs en mode sombre et OLED** — *macOS, Linux*
   - **Fichier :** `ui/views/bubble/bubble_border.cc:190-207, 753-763` (vérifié en Chromium 158 : `flags.setStrokeWidth(1.2);` sur la flèche/bordure, ombres via `kColorBubbleBorderShadowSmall` / `Large`).
   - **Proposition :** dans le mixer Prism/OLED (`ui/color/glyphe_prism.cc`), définir `ui::kColorBubbleBorder` sur un blanc translucide très discret (`SkColorSetA(SK_ColorWHITE, 0x1A)` en sombre/OLED) et `ui::kColorShadowBase` / `kColorBubbleBorderShadow*` en noir pur à opacité maîtrisée, afin de supprimer le halo gris sale autour des popups d’extensions et menus contextuels. Ramener `setStrokeWidth(1.2)` à `1.0f` (ou `1 px` physique) dans `bubble_border.cc`.

7. **Calibre optique des icônes d’en-tête du panneau IA (`16 → 18 px`)** — *macOS, Linux*
   - **Fichiers :** `glyphe_assistant.cc` (`specs/assistant_spec.py:474` et `specs/assistant_extensions_spec.py:89`).
   - **Proposition :** passer `vector_icons::kCloseIcon, 16` et `vector_icons::kChromeExtensionIcon, 16` à **`18`** dans leurs boutons `30×30`, pour correspondre exactement au ratio `18 / 30` des boutons de la barre d’outils juste au-dessus.

8. **Pastille du groupe d’extensions (après passage de l’autre agent)** — *macOS, Linux*
   - **Fichier :** `specs/extensions_group_spec.py:60, 115-119`.
   - **Proposition :** passer `kBlueliumGroupHorizontalPadding` de `3` à **`4`** (grille 4 px), et tracer le contour OLED/Nuit à 1 px physique via `UndoDeviceScaleFactor()` avec `stroke_rect.Inset(0.5f)` en pixels physiques pour une netteté identique au contour d’onglet actif.

### Priorité 3 — Finition fine

9. **Menus natifs sur grille 4 px** — *Linux, macOS*
   - **Fichier :** `ui/views/controls/menu/menu_config.cc:90-94` (vérifié en Chromium 158 : `item_vertical_margin = 6`, `separator_height = 17`).
   - **Proposition :** aligner `separator_height = 16` (au lieu de `17`) et `item_vertical_margin = 4` ou `8` selon la densité souhaitée ; le rayon externe du menu est déjà `12 px` (`kMenuRadius = kMediumSmall`).

10. **Courbes continues et hairlines dans Shimmer Tab** — *macOS, Linux*
    - **Fichier :** `third_party/shimmer/index.html` via `specs/shimmer_native_spec.py` (le CSS de Shimmer étant compilé dans le zip de `downloads.ini`).
    - **Proposition :** injecter une petite feuille `<style>` dédiée (ou ressource `bluelium-shimmer.css`) appliquant `@supports (corner-shape: superellipse(1.6))` aux tuiles, barres de recherche et cartes de réglages de Shimmer, sans toucher aux pilules `999px` ni aux icônes circulaires.

11. **Ombre bicouche sur la pastille du geste retour** — *Linux, macOS*
    - **Fichier :** `specs/motion_spec.py:631-634, 976-978` (après validation de la couleur du chevron par l’autre agent).
    - **Proposition :** remplacer l’ombre unique `(0, 2, blur 8, 30 %)` par deux couches (`(0, 1, blur 3, 18 %)` + `(0, 6, blur 18, 22 %)`), plus douce sur fond clair et moins écrasée sur fond sombre.

---

## 5. Le « poussé » : les détails subtils qui font la différence

### 5.1 Concentricité mathématique des coins imbriqués

Un œil entraîné repère immédiatement deux coins concentriques ratés, même à 1 px près :

- **Fenêtre Linux / Page** : avec `R_window = 10`, `R_page = 10`, marge `6 px`, la bande passe de `6,0 px` sur les bords droits à `8,5 px` dans la diagonale. Avec `R_window = 16` et `R_page = 10`, l’épaisseur vaut `6,00 px` sur tout l’arc.
- **Panneau IA** : `group_` (`r = 10`) avec `Insets(2)` et segments actifs (`r = 8`) donne `10 − 2 = 8` exactement, et cale la hauteur du contrôle segmenté sur `32 px` (celle des onglets).
- **Onglet divisé** : pastille (`r = 8`) avec `kInset = 2` → segment actif `r = 6` (`8 − 2 = 6`) ; cible de survol après `pill.Inset(1)` → `r = 7` (`8 − 1 = 7`), badge `20×20` à `5 px` des trois bords (`(30 − 20)/2 = 5`).
- **Sélecteur horaire Nuit auto** : `#glyphePicker` (`r = 12`, `padding = 8`) → cellules `.glyphe-cell` à `r = 4` (`12 − 8 = 4`).
- **Menus PDF.js** : `.menuContainer` (`r = 12`, `padding = 4`) → boutons internes à `r = 8` (`12 − 4 = 8`).

### 5.2 Hairlines physiques 1 px sur HiDPI

Sur un écran 2× (MacBook Retina, Linux Wayland 200 %), une bordure CSS `1px` ou un tracé Skia `1.0f` DIP mesure **2 pixels physiques**, ce qui alourdit sensiblement les séparateurs, cartes et popovers par rapport à macOS natif :

- **En CSS (appliqué)** : `@media (min-resolution: 2dppx)` ramène les traits fins et bordures `inset` à **`0.5px`** (1 pixel physique net dans Blink) dans WebUI, PDF.js, Nuit automatique et la carte d’import Helium.
- **En Skia C++ (proposé)** : systématiser `gfx::ScopedCanvas` + `UndoDeviceScaleFactor()` dans `dark_outline_spec.py` (et `extensions_group_spec.py`) comme le fait déjà `HorizontalTabStyleViews::PaintSeparators`, afin que tous les traits et pointillés aient la même finesse de 1 px physique.

### 5.3 Alignement optique vs géométrique

- **Axe unique `y = 20` de la barre d’onglets (appliqué)** : les favicons, titres et boutons de fenêtre Linux sont désormais alignés au pixel près sur le centre des onglets (`y = 4..36`) et des feux macOS (`y = 20`), effaçant le décrochage de 1 à 2 px.
- **Marges optiquement compensées (appliqué / conservé)** :
  - en-tête du panneau IA `TLBR(8, 12, 8, 8)` : le bouton fermer `30×30` porte une icône `16 px` entourée de `7 px` d’air, ce qui place le glyphe `×` à `8 + 7 = 15 px` du bord droit contre `12 px` pour le groupe segmenté à gauche ;
  - bouclier uBlock `TLBR(0, 7, 0, 9)` : les 3 px d’air interne du glyphe bouclier compensent les 2 px supplémentaires à droite du compteur chiffré ;
  - carte d’import Helium : logo `24×24` aligné sur `h4 { line-height: 24px }` (centre `12 px` commun) ;
  - vignettes de thèmes : point d’accent à `cx = 8, r = 3` (bord gauche `5.0`, aligné au sous-pixel sur le champ `x = 5`) ;
  - sélecteur horaire : `font-variant-numeric: tabular-nums` et `line-height: 1` pour des colonnes de chiffres parfaitement droites et centrées verticalement.

### 5.4 Continuité des courbes (squircles) : CSS vs C++/Skia

- **En CSS (appliqué)** : Chromium `158.0.8127.88` embarque nativement `corner-shape` sans flag expérimental (`third_party/blink/renderer/core/css/css_properties.json5`). Dans `third_party/blink/renderer/core/style/superellipse.h`, l’exposant effectif vaut $n = 2^K$ :
  - `round` ($K = 1 \Rightarrow n = 2$) : arc circulaire classique (saut de courbure $G^1 \to G^2$ au raccord) ;
  - **`superellipse(1.6)`** ($n = 2^{1{,}6} \approx 3{,}03$) : courbe continue très proche de `CALayerCornerCurveContinuous` d’Apple, douce sur les petits rayons (`4–12 px`) sans donner l’aspect « coussin » d’un squircle pur ($K = 2 \Rightarrow n = 4$).
  - Appliqué en amélioration progressive (`@supports (corner-shape: superellipse(1.6))`) sur tous les rectangles arrondis CSS (cartes WebUI, PDF.js, Nuit auto, carte d’import Helium, jeu hors ligne), **en excluant volontairement les pilules (`999px`) et cercles (`50%`)** qui doivent rester circulaires (`round`).
- **En Objective-C++ / Cocoa (proposé)** : `CALayer.cornerCurve = kCACornerCurveContinuous` est natif, accéléré matériellement et applicable en une ligne dans `quit_hud_spec.py` (et déjà natif sur `NSGlassEffectView` sous macOS 26).
- **En C++ / Skia Views (limite assumée)** : `SkRRect` ne gère que des arcs elliptiques ($x^2/a^2 + y^2/b^2 = 1$), et la découpe GPU du compositeur (`ui::Layer::SetRoundedCornerRadius` + `SetIsFastRoundedCorner(true)`) ne supporte pas non plus les superellipses. Approximer chaque vue par un `SkPath` cubique custom casserait les chemins rapides `DrawRoundRect` et créerait une discordance de courbure entre les vues peintes et les calques découpés (fenêtre, page, panneau latéral). **Il ne faut donc pas simuler de squircles en Skia C++** : conserver `SkRRect` proprement concentrique côté Views/Skia, et réserver les courbes continues aux couches qui les gèrent nativement (Blink `corner-shape` et CoreAnimation `kCACornerCurveContinuous`).

### 5.5 Ombres propres en mode sombre et OLED

En mode sombre, une ombre portée grise ou trop diffuse crée un halo terne autour des cartes et popovers. Le modèle appliqué dans `webui_prism_spec.py` et `specs/pdfjs/bluelium.css` repose sur deux principes issus de macOS :

1. **Séparation par liseré spéculaire intérieur (`inset`)** : `inset 0 0 0 0.5px rgb(255 255 255 / 8–9%)` (en 2×), qui détache proprement la surface élevée du fond sombre sans créer de bordure épaisse ni de coupure sur les coins arrondis.
2. **Ombre bicouche noire pure** : une ombre de contact serrée (`0 2px 6px rgb(0 0 0 / 32%)`) pour ancrer la surface + une ombre ambiante ample (`0 12px 32px -4px rgb(0 0 0 / 48%)`) pour la profondeur, pilotées par `light-dark(...)` afin de basculer instantanément avec le thème du navigateur.
