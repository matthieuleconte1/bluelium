# Traduction des pages, étape 1 : moteurs en ligne et animation

## Intention

Traduire une page web d'un clic, sur le principe de Vivaldi : le texte est
remplacé sur place, sans recharger la page. Chaque passage remplacé est
animé brièvement, pour qu'on voie ce qui a été traduit.

L'utilisateur choisit son moteur de traduction :

- **Étape 1 (ce document)** : deux moteurs en ligne, DeepL et
  LibreTranslate, plus l'animation et le réglage.
- **Étape 2 (plus tard, projet à part)** : un moteur sur l'appareil,
  Bergamot (Mozilla), pour que le texte ne quitte pas l'ordinateur.

Plateformes : Linux, macOS, Windows. Tout est en C++ et JS communs, sans
code propre à une plateforme.

## Ce qui existe déjà (Helium, à ne pas refaire)

Helium a ajouté une traduction complète sans moteur, dans les patches de
`helium-chromium/patches/helium/core/translate/` et dans
`patches/helium/ui/translate-ui.patch` :

- `components/translate/core/browser/translation_provider.h` : l'interface
  `TranslationProvider`.
  - `RegisterTranslationProvider()` est à appeler avant la création des
    profils. `GetTranslationProvider()` renvoie le premier moteur disponible.
  - `PlainTextTranslationSession` sert aux moteurs qui traduisent des
    chaînes simples.
  - `TranslationBatchLimits` fixe la taille des lots.
  - `IsOnDevice()` dit si le texte reste sur la machine.
- `components/translate/core/browser/resources/helium_translate.js`
  découpe la page en segments, les envoie par lots et remplace le texte :
  `segment.set(value)`, donc `node.nodeValue = value` ou `setAttribute`.
  Il sait aussi remettre l'original (`restoreOriginal`) et suit les
  modifications de la page.
- Le menu contextuel « Traduire », l'entrée du menu de l'appli, le bouton
  de la barre d'outils (`browser_actions.cc`), la bulle de traduction et la
  page de réglages « Langues › Traduction ».
- Tout est désactivé par la fonctionnalité `kHeliumTranslate`
  (`translate_features.cc`), et aucun moteur n'est enregistré.
- La proposition automatique de traduire (`kOfferTranslateEnabled`) n'est
  activée par défaut que pour un moteur sur l'appareil. On garde ce
  comportement : avec un moteur en ligne, la traduction se lance à la main
  (bouton, menu), sauf si l'utilisateur active lui-même la proposition.

## Objectifs

1. Un réglage « Moteur de traduction » dans Réglages › Langues ›
   Traduction :
   - **Aucun** : par défaut, la traduction est indisponible, comme
     aujourd'hui ;
   - **DeepL** : champ « Clé d'API » ;
   - **LibreTranslate** : champs « Adresse du serveur » et « Clé d'API
     (facultative) ».

   Une phrase sous le choix dit que le texte des pages traduites est envoyé
   à ce service.
2. Un `TranslationProvider` Bluelium, enregistré au démarrage :
   - il lit le moteur choisi dans les préférences globales (`local_state`),
     car le moteur est global et `StartSession(url)` ne reçoit pas de
     profil ;
   - `IsAvailable()` est vrai seulement si le moteur choisi est configuré
     (clé ou adresse présente) ;
   - `IsOnDevice()` renvoie `false` ;
   - les sessions dérivent de `PlainTextTranslationSession` et font leurs
     requêtes HTTP avec `network::SimpleURLLoader` depuis le processus
     navigateur.
3. `kHeliumTranslate` activé par défaut. Sans moteur configuré, rien ne
   change pour l'utilisateur : le menu et le bouton restent cachés, comme
   le fait déjà Helium.
4. **Animation** des passages traduits, dans `helium_translate.js`, au
   moment où une traduction est posée (`segment.set` à la réception, pas à
   la restauration de l'original) :
   - l'élément parent du texte se révèle de gauche à droite en sortant du
     flou (balayage : masque en dégradé animé et flou 5 px → 0, 820 ms), avec
     un halo dans la teinte d'accent de la page, sinon le bleu Bluelium ; un
     élément plus haut que deux écrans n'a qu'un fondu (variante choisie sur
     prototype le 19 décembre 2026) ;
   - un élément n'est animé qu'une fois par traduction, même s'il reçoit
     plusieurs segments ;
   - l'animation passe par l'API Web Animations (`element.animate`), sans
     modifier le CSS ni les classes de la page ;
   - aucune animation si `prefers-reduced-motion: reduce` ;
   - aucune animation quand on remet l'original.
5. Les erreurs remontent par les `TranslateErrors` existants, dans la bulle
   de Helium : clé refusée, quota dépassé, serveur injoignable.

## Non-objectifs

- Moteur sur l'appareil (étape 2).
- Traduction du texte sélectionné.
- Autres services (Google, Kagi…). L'interface permettra de les ajouter.
- Synchronisation des clés.

## Anti-objectifs (échec même si « ça marche »)

- Envoyer du texte à un service sans que l'utilisateur l'ait choisi et
  configuré.
- Une animation qui gêne la lecture : longue, en boucle, qui fait bouger la
  mise en page, ou qui se répète à chaque mutation de la page.
- Casser la page : modifier son CSS, ses classes ou la structure de son DOM
  pour l'animation.
- Casser les mises à jour de Helium : tout passe par des specs Bluelium
  (`specs/*.py` + `specs/SERIES`). On ne modifie pas les patches de Helium.

## Contraintes

- La série Bluelium est appliquée par `tools/apply_spec.py` selon
  `specs/SERIES`, sur l'arbre Helium patché. Les EDITS ancrent sur du code
  existant (patché par Helium), donc ils doivent viser la version de Helium
  de `main`. Rebasé sur Helium 0.23.1.1 (Chromium 159) le 10 décembre 2026.
- Nouveaux fichiers C++ dans `NEW_FILES`, et ajout au `BUILD.gn` voisin par
  EDIT.
- Chaînes d'interface en français, avec l'anglais par défaut comme le
  reste de Bluelium (voir les specs existantes pour le modèle).
- DeepL :
  - `POST https://api-free.deepl.com/v2/translate` si la clé finit par
    `:fx`, sinon `https://api.deepl.com/v2/translate` ;
  - en-tête `Authorization: DeepL-Auth-Key <clé>` ;
  - JSON `{"text": [...], "target_lang": "FR", "source_lang"?: ...}`,
    sans `source_lang` si `auto`.
  - Correspondance des codes de langue de Chromium vers ceux de DeepL :
    EN-US/EN-GB, PT-PT/PT-BR, ZH, etc.
- LibreTranslate :
  - `POST <adresse>/translate` ;
  - JSON `{"q": [...], "source": "auto"|code, "target": code,
    "format": "text", "api_key"?: ...}`.
- Limites de lot raisonnables par moteur : DeepL au plus 50 textes et
  environ 100 Ko par requête.

## Approches considérées

- **A, en deux temps (retenue par Matthieu)** : moteurs en ligne, réglage
  et animation d'abord, puis Bergamot en projet séparé. On a vite quelque
  chose d'utilisable, et l'animation est commune à tous les moteurs.
- B, tout d'un coup avec Bergamot : rien n'est utilisable avant longtemps,
  et Bergamot porte presque tout le risque.
- C, attendre un moteur de Helium : on ne sait pas quand ni lequel.
  Helium en a un seulement pour la sélection sur Mac.

Le choix du moteur appartient à l'utilisateur : décision de Matthieu.

## Choix laissés au constructeur (à signaler dans le compte rendu)

- Découpage en specs : une pour le moteur et le réglage, une pour
  l'animation, c'est conseillé.
- Nom exact des préférences : `bluelium.translate.*` conseillé.
- Teinte exacte et courbe de l'animation, dans les limites ci-dessus.

## Validation

- Chaque spec s'applique proprement sur l'arbre Helium 0.22.6.1 :
  `tools/apply-series.py`, ou `PATCH_ONLY=1` sur la machine de build.
- Build Linux en pré-version : `PRERELEASE=1`, voir le README. Tester sur
  quelques pages (Wikipédia en anglais, un site d'actualité) avec DeepL et
  LibreTranslate :
  - la traduction ;
  - l'animation ;
  - le retour à l'original ;
  - les erreurs (mauvaise clé, serveur coupé).
- La page de patch note ne décrira que ce qui a été vu marcher.
