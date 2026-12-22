# Traduction des pages, étape 2 : sur l'appareil (Bergamot)

Suite de `2026-12-04-traduction-design.md`. Spec : `specs/translate_bergamot_spec.py`,
sources dans `specs/bergamot/`.

## Intention

Traduire les pages sans service en ligne ni clé d'API, en attendant le moteur
de Helium. Le texte reste sur la machine, donc Helium peut proposer la
traduction d'office (`IsOnDevice()`), comme Chrome avec Google Traduction.

## Choix

- **Moteur : Bergamot, celui de Firefox.** Modèles de traduction légers (~40 Mo
  par sens de langue, int8), environ 20 ms par phrase sur un seul cœur, sans GPU.
  Le moteur WebAssembly et les modèles sont ceux que Mozilla publie pour
  Firefox (Remote Settings, CDN). 114 paires : vers et depuis l'anglais pour
  environ 60 langues. Pour les autres paires, la traduction passe par l'anglais.
- **Où il tourne : une page cachée `chrome://bluelium-traduction/`** dans une
  WebContents sans fenêtre, créée à la première traduction et fermée après
  3 minutes sans demande. Elle rend ainsi la mémoire (~150 Mo par modèle).
  Le moteur WebAssembly est exécuté par V8 dans le processus de rendu de la
  page, isolé du navigateur.
- **Ce qui est embarqué :** la colle JS de Firefox (`bergamot-translator.js`,
  MPL-2.0, sans modification), plus `moteur.js` et `index.html` (Bluelium).
- **Ce qui est téléchargé à la demande :** le moteur (`bergamot-translator` 3.0,
  4,9 Mo, empreinte figée dans le code car la colle JS doit correspondre) et les
  modèles de la paire. Chaque fichier est vérifié par SHA-256 avant usage, puis
  rangé sous son empreinte dans `<données utilisateur>/Bluelium Traduction/`.
  Le catalogue des modèles y est gardé, pour traduire hors ligne avec les
  modèles déjà présents.
- **Modèles retenus :** pour chaque paire, la version stable la plus récente
  (majeure 1 ou 2, sans préversion), hors modèles réservés à Nightly ou à
  Android.
- **Découpage :** Helium envoie chaque segment en morceaux (texte, lien, gras…).
  Un segment part en un seul texte HTML, avec chaque morceau dans un
  `<span id>`, et Bergamot garde la place des balises. La phrase est donc
  traduite avec son contexte, puis répartie dans ses morceaux. Les morceaux à
  ne pas traduire passent en `<code>`.
- **Réglage :** nouvelle option « Sur l'appareil » dans Réglages › Langues ›
  Traduction, choisie par défaut. DeepL et LibreTranslate restent proposés.

## Vérifié hors navigateur (Node, même moteur et même `moteur.js`)

- anglais vers français, français vers anglais, anglais vers japonais
  (vocabulaires source et cible séparés), allemand vers français par l'anglais ;
- découpage en morceaux, morceau non traduit, entités HTML ;
- pont page ↔ navigateur simulé : `pret`, `traduit`, erreur de fichier manquant.

## Non vérifié

Rien n'est compilé : le C++, la WebUI, les ressources GRIT et le réglage n'ont
pas tourné dans un vrai Bluelium. Points à surveiller au premier build :
- la page cachée et `IncrementCapturerCount` (pas de mise en veille) ;
- la CSP `'wasm-unsafe-eval'` de la page ;
- la vitesse dans un processus de rendu en arrière-plan (macOS lui donne une
  priorité basse) ;
- l'identifiant de ressources 11000 dans `resource_ids.spec`.
