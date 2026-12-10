# Bluelium Lecteur (macOS)

Netflix, Disney+, Prime Video et les autres services vidéo exigent, sous
macOS, un Widevine signé VMP. Cette signature n'est accordée qu'aux éditeurs
sous licence (Google ou castLabs) : un compte castLabs EVS gratuit la refuse
pour Bluelium (« Binary signature denied », essayé le 10 décembre 2026).

Bluelium confie donc ces sites à **Bluelium Lecteur**, une petite app WebKit
rangée dans `Bluelium.app/Contents/Helpers/`. WebKit lit avec FairPlay, le
DRM fourni par macOS, sans licence ni signature (vérifié : `com.apple.fps`
disponible dans une app tierce non signée, `com.widevine.alpha` non).

## Fonctionnement

- `specs/streaming_lecteur_spec.py` : un throttle de navigation annule toute
  navigation de premier plan vers un site de la liste et passe l'adresse au
  lecteur. Un onglet ouvert pour ce seul lien est refermé.
- Restent dans Bluelium : navigation privée, rechargements, restauration de
  session, et tout si le lecteur manque (build de développement).
- `macos/lecteur/main.swift` : fenêtres à onglets natifs, session WebKit
  propre, agent utilisateur de Safari, plein écran.
- `macos/lecteur/Apps.swift` : les apps de service (ci-dessous).
- `scripts/build-lecteur.sh`, appelé par `package-macos.sh` avant la
  signature, compile le lecteur avec `swiftc` (pas besoin de l'arbre
  Chromium).

## Apps de service

Sur un site de la liste, le bouton « Créer l'app » du lecteur crée
`~/Applications/<Service>.app` (Netflix.app, Disney+.app…) : nom et icône du
service dans le Dock et le Launchpad, fenêtre au seul site, barre fine.

- C'est une copie du lecteur avec son propre identifiant
  (`…lecteur.netflix`), signée ad hoc. Les clés `BlueliumServiceURL` et
  `BlueliumServiceDomains` de son Info.plist en font une app de service.
- La connexion est reprise : les cookies du service passent du lecteur à
  l'app à sa création (fichier lisible par l'utilisateur seul, effacé dès
  l'import).
- Icône : la plus grande déclarée par le site (manifeste, apple-touch-icon),
  posée sur un carré arrondi. Netflix n'en publie qu'une de 64 px : elle
  est centrée plutôt qu'agrandie.
- Ensuite, Bluelium envoie toujours ces adresses au lecteur, qui les passe
  à l'app du service sans afficher de fenêtre ; sans app, il les ouvre
  lui-même.
- Un lien vers un autre site cliqué dans l'app s'ouvre dans Bluelium (les
  redirections, comme la connexion Amazon, restent dans l'app).
- Mises à jour : à chaque lancement, le lecteur compare l'empreinte de son
  exécutable à celle notée dans chaque app et les remet à jour au besoin.
- Supprimer une app : la mettre à la corbeille.

Sites : netflix.com, disneyplus.com, primevideo.com, amazon.*/gp/video,
hbomax.com, max.com, tv.apple.com, canalplus.com, paramountplus.com.
Spotify et Deezer n'en ont pas besoin (Widevine sans VMP leur suffit).

Désactiver : `--disable-features=BlueliumLecteur`.

## Tester le lecteur seul

```sh
BLUELIUM_LECTEUR_SEUL=1 scripts/build-lecteur.sh /tmp/lecteur
open -a "/tmp/lecteur/Bluelium Lecteur.app" https://www.netflix.com/
```

Linux n'est pas concerné : la VMP n'y est pas vérifiée, Widevine suffit.
