#!/usr/bin/env bash
# Bluelium — compile Bluelium Lecteur (macos/lecteur), la fenêtre WebKit des
# sites de streaming, et la range dans Bluelium.app/Contents/Helpers.
# Appelé par package-macos.sh avant la signature.
#
# Usage : scripts/build-lecteur.sh <Bluelium.app> [arm64|x86_64]
# Sans Bluelium.app existante (test) : crée seulement le lecteur à côté,
# dans le dossier donné, avec BLUELIUM_LECTEUR_SEUL=1.
set -euo pipefail

APP=${1:?Usage : $0 <Bluelium.app> [arch]}
ARCH=${2:-arm64}
B=$(cd "$(dirname "$0")/.." && pwd)
SRC=$B/macos/lecteur

if [ "${BLUELIUM_LECTEUR_SEUL:-0}" = 1 ]; then
  OUT="$APP/Bluelium Lecteur.app"
  BUNDLE_ID=com.bluelium.lecteur
  BLUELIUM_ID=
  VERSION=0
  ICON=
else
  PLIST=$APP/Contents/Info.plist
  [ -f "$PLIST" ] || { echo "Introuvable : $PLIST" >&2; exit 1; }
  OUT="$APP/Contents/Helpers/Bluelium Lecteur.app"
  BLUELIUM_ID=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$PLIST")
  BUNDLE_ID="$BLUELIUM_ID.lecteur"
  VERSION=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$PLIST")
  ICON="$APP/Contents/Resources/$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIconFile' "$PLIST")"
  case "$ICON" in *.icns) ;; *) ICON="$ICON.icns" ;; esac
fi

rm -rf "$OUT"
mkdir -p "$OUT/Contents/MacOS" "$OUT/Contents/Resources"
xcrun swiftc -O -swift-version 5 \
  -target "$ARCH-apple-macos13.0" \
  -framework AppKit -framework WebKit \
  -o "$OUT/Contents/MacOS/Bluelium Lecteur" \
  "$SRC"/*.swift
sed -e "s|@BUNDLE_ID@|$BUNDLE_ID|" -e "s|@BLUELIUM_ID@|$BLUELIUM_ID|" -e "s|@VERSION@|$VERSION|g" \
  "$SRC/Info.plist" > "$OUT/Contents/Info.plist"
printf 'APPL????' > "$OUT/Contents/PkgInfo"
if [ -n "$ICON" ] && [ -f "$ICON" ]; then
  cp "$ICON" "$OUT/Contents/Resources/app.icns"
fi
echo "Lecteur : $OUT"
