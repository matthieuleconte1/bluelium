#!/usr/bin/env bash
# Bluelium — publie sur GitHub l'installateur Windows fait par
# scripts/build-windows.py package (job « publication » de build-windows.yml),
# et la mise à jour automatique (WinSparkle) qui va avec.
#
# Usage : scripts/publish-windows.sh <dossier du paquet>
#   BLUELIUM_VERSION     version (ex. 0.22.5.1-vert-celadon), obligatoire
#   SPARKLE_PRIVATE_KEY  clé privée EdDSA (voir scripts/windows-appcast.py)
#   BLUELIUM_SERIE       commit de la série (défaut : tools/couleur.py --serie)
#   BLUELIUM_NOM         nom de la couleur (défaut : tools/couleur.py --nom)
#   BLUELIUM_REPO        dépôt GitHub (défaut : matthieuleconte1/bluelium)
#   PRERELEASE=1         release Windows marquée « pré-version » (test)
#
# L'installateur et le paquet de mise à jour rejoignent la release
# v<version> si elle existe (même série), sinon la release v<version>-windows
# (jamais « latest », que lit la mise à jour Linux). L'appcast
# appcast-windows-x64.xml, qui pointe vers ce paquet, remplace ensuite celui
# de la release « appcast » : les Bluelium Windows installés le trouvent à
# leur prochaine vérification.
set -euo pipefail

DEST=${1:?Usage : $0 <dossier du paquet>}
VERSION=${BLUELIUM_VERSION:?définir BLUELIUM_VERSION}
REPO=${BLUELIUM_REPO:-matthieuleconte1/bluelium}
B=$(cd "$(dirname "$0")/.." && pwd)
SERIE=${BLUELIUM_SERIE:-$(python3 "$B/tools/couleur.py" "$B" --serie)}
NOM=${BLUELIUM_NOM:-$(python3 "$B/tools/couleur.py" "$B" --nom)}

EXE=$DEST/bluelium-$VERSION-windows-x64-installer.exe
UPDATE=$DEST/bluelium-$VERSION-windows-x64-update.exe
for f in "$EXE" "$EXE.sha256" "$UPDATE" "$UPDATE.sha256" "$DEST/meta.env"; do
  [ -f "$f" ] || { echo "Introuvable : $f" >&2; exit 1; }
done
(cd "$DEST" && sha256sum -c "$(basename "$EXE").sha256" "$(basename "$UPDATE").sha256")
UPDATE_VERSION=$(sed -n 's/^UPDATE_VERSION=//p' "$DEST/meta.env")
[ -n "$UPDATE_VERSION" ] || { echo "meta.env sans UPDATE_VERSION" >&2; exit 1; }
ASSETS=("$EXE" "$EXE.sha256" "$UPDATE" "$UPDATE.sha256")

if NOTES=$(gh release view "v$VERSION" --repo "$REPO" --json body -q .body 2>/dev/null); then
  case "$NOTES" in
    *"série $SERIE"*) ;;
    *) echo "v$VERSION existe avec une autre série que $SERIE : couleur déjà prise" >&2; exit 1 ;;
  esac
  TAG="v$VERSION"
  gh release upload "$TAG" "${ASSETS[@]}" --repo "$REPO" --clobber
  echo "Ajouté à la release $TAG"
elif gh release view "v$VERSION-windows" --repo "$REPO" >/dev/null 2>&1; then
  TAG="v$VERSION-windows"
  gh release upload "$TAG" "${ASSETS[@]}" --repo "$REPO" --clobber
  echo "Release $TAG mise à jour"
else
  TAG="v$VERSION-windows"
  gh release create "$TAG" "${ASSETS[@]}" --repo "$REPO" \
    --latest=false ${PRERELEASE:+--prerelease} --title "Bluelium $VERSION (Windows)" \
    --notes "Construit sur Helium Windows ${VERSION%%-*}, série $SERIE ($NOM). Windows x64, non signé : SmartScreen demande une confirmation au premier lancement.

Notes de version : docs/patch-notes/$VERSION.html

Installation : voir le README. Mise à jour automatique intégrée (vérifiée par la signature EdDSA de Bluelium)."
  echo "Release $TAG publiée"
fi

# Appcast WinSparkle, publié après le paquet qu'il annonce.
APPCAST=$DEST/appcast-windows-x64.xml
python3 "$B/scripts/windows-appcast.py" "$UPDATE" "$VERSION" "$UPDATE_VERSION" \
  "https://github.com/$REPO/releases/download/$TAG/$(basename "$UPDATE")" "$APPCAST"
if ! gh release view appcast --repo "$REPO" >/dev/null 2>&1; then
  gh release create appcast --repo "$REPO" --latest=false --prerelease \
    --title "Appcast (mises à jour intégrées)" \
    --notes "Flux de mises à jour lus par Bluelium (macOS : Sparkle, Windows : WinSparkle). Ne pas supprimer."
fi
gh release upload appcast "$APPCAST" --repo "$REPO" --clobber
echo "Appcast Windows publié : $UPDATE_VERSION"
