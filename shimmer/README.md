# Shimmer Tab dans Bluelium

Le nouvel onglet de Bluelium est [Shimmer Tab](https://github.com/dmitthedazed/shimmer-tab)
de Dmytrii Savin (GPL-3.0), construit depuis sa source avec les changements de Bluelium.

- `bluelium.patch` : les changements, sur l'étiquette `v2.0.0` (commit `e29e855`).
  Le pont avec le navigateur est dans `src/bluelium.svelte.ts`.
- `build.sh` : clone l'étiquette, applique le patch, construit et écrit l'archive.
  La même source donne la même archive, au bit près.

La partie C++ (couleurs, favoris, icônes, recherche, onglets fermés) reste dans
`specs/shimmer_*_spec.py`.

## Changer quelque chose

1. Cloner Shimmer à la même étiquette, `git apply bluelium.patch`, modifier.
2. `git add -N . && git diff --binary > bluelium.patch`.
3. Augmenter `REVISION` dans `build.sh`, le lancer.
4. Déposer l'archive dans la version GitHub `shimmer-tab-<version>` de ce dépôt,
   sans la marquer « latest » (elle remplacerait la version du navigateur).
5. Mettre `version` et `sha256` à jour dans `downloads.ini`.

## Nouvelle version de Shimmer

Changer `VERSION` et `COMMIT` dans `build.sh`, reporter le patch
(`git apply --3way`), remettre `REVISION` à 1. Vérifier aussi les textes ajoutés
à `src/locales/en.json` : `fr.json` est traduit en entier ici.
