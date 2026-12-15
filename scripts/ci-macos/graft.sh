#!/usr/bin/env bash
# shellcheck disable=SC1091 # meta.env : écrit par build-macos.sh
# CI macOS : build incrémental. Greffe l'arbre neuf (sources Helium + série
# Bluelium de ce build, préparé par build-macos.sh) sur l'état d'un build
# précédent de la même version de Helium, pour ne recompiler que ce qui a
# changé.
#
# Usage : graft.sh <dossier téléchargé de l'artefact macos-etat du build de base>
#
# rsync --checksum sans -t : un fichier au contenu identique garde la date de
# l'ancien arbre, celle que siso a notée dans son état (.siso_fs_state) ; un
# fichier changé prend la date du jour et sera recompilé, avec ce qui en
# dépend. out/ (objets, état de siso) vient de la base ; args.gn du neuf.
# Sans base utilisable (version de Helium différente, archive abîmée) : ne
# touche à rien, le build part de zéro comme avant.
set -euo pipefail
WORK=${BLUELIUM_MAC_WORK:?}
SRC=${1:?}
BASE=$WORK.base
NEW=$WORK/helium-macos
OUT=build/src/out/Default

. "$WORK/meta.env"
rm -rf "$BASE"
if ! BLUELIUM_MAC_WORK=$BASE "$(dirname "$0")/unpack.sh" "$SRC" >/dev/null; then
  echo "Base illisible : build complet." | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
  rm -rf "$BASE" "$SRC"; exit 0
fi
BASE_VERSION=$(. "$BASE/meta.env"; echo "$VERSION")
BASE_TAG=$(. "$BASE/meta.env"; echo "$HELIUM_TAG")
if [ "$BASE_TAG" != "$HELIUM_TAG" ] || [ ! -f "$BASE/helium-macos/$OUT/.siso_fs_state" ]; then
  echo "Base $BASE_VERSION (Helium $BASE_TAG) inutilisable pour Helium $HELIUM_TAG : build complet." \
    | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
  rm -rf "$BASE"; exit 0
fi

# rsync de Homebrew : celui de macOS (openrsync) n'a pas toutes les options.
RSYNC=${RSYNC:-$(brew --prefix rsync 2>/dev/null)/bin/rsync}
[ -x "$RSYNC" ] || { brew install rsync >/dev/null; RSYNC=$(brew --prefix rsync)/bin/rsync; }
echo "=== greffe de $VERSION sur l'état de $BASE_VERSION"
# Même version de Helium : les chaînes d'outils et le profil PGO vérifiés par
# empreinte ne changent pas ; éviter de les toucher préserve l'état de siso.
"$RSYNC" -rlc --delete --itemize-changes --stats \
  --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' \
  --exclude="/$OUT/" --exclude=/build/download_cache/ \
  --exclude=/build/src/third_party/llvm-build/ \
  --exclude=/build/src/third_party/rust-toolchain/ \
  --exclude=/build/src/third_party/siso/ \
  --exclude=/build/src/chrome/build/pgo_profiles/ \
  "$NEW/" "$BASE/helium-macos/" \
  | awk '/^Number of (regular )?files|transferred|deleted/ { print; next }
         /^[<>c*]/ && n < 80 { print; n++ }' || true
cmp -s "$NEW/$OUT/args.gn" "$BASE/helium-macos/$OUT/args.gn" \
  || cp "$NEW/$OUT/args.gn" "$BASE/helium-macos/$OUT/args.gn"

rm -rf "$NEW"
mv "$BASE/helium-macos" "$NEW"
rm -rf "$BASE"
echo "Build incrémental : $VERSION sur l'état de $BASE_VERSION (seuls les fichiers changés sont recompilés)." \
  | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
