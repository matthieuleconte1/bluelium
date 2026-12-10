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
- `macos/lecteur/Lecteur.swift` : fenêtres à onglets natifs, session WebKit
  propre au lecteur (il faut se connecter une fois à chaque service), agent
  utilisateur de Safari, plein écran, bouton « Ouvrir dans Bluelium ».
- `scripts/build-lecteur.sh`, appelé par `package-macos.sh` avant la
  signature, compile le lecteur avec `swiftc` (pas besoin de l'arbre
  Chromium).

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
