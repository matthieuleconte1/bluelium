#!/usr/bin/env bash
# Construit Shimmer Tab avec les changements de Bluelium et écrit l'archive
# attendue par la section [shimmer-tab] de downloads.ini.
#
# Usage : shimmer/build.sh [dossier de sortie]   (git, python3, node 22 ou plus, npx)
set -euo pipefail

VERSION=2.0.0
COMMIT=e29e855
REVISION=1
PNPM=12.30.1

ici=$(cd "$(dirname "$0")" && pwd)
mkdir -p "${1:-.}"
sortie=$(cd "${1:-.}" && pwd)
travail=$(mktemp -d)
trap 'rm -rf "$travail"' EXIT

git clone -q --depth 1 --branch "v$VERSION" \
  https://github.com/dmitthedazed/shimmer-tab.git "$travail/src"
cd "$travail/src"
case $(git rev-parse HEAD) in
  "$COMMIT"*) ;;
  *) echo "v$VERSION ne correspond plus à $COMMIT" >&2; exit 1 ;;
esac
git apply "$ici/bluelium.patch"
cd helium-newtab
# Versions verrouillées, et aucun script d'installation des dépendances.
npx -y "pnpm@$PNPM" install --frozen-lockfile --ignore-scripts
./node_modules/.bin/vite build

zip="$sortie/shimmer-tab-$VERSION-bluelium.$REVISION.zip"
# Dates et ordre fixes : la même source donne la même archive.
python3 - "$zip" ../LICENSE <<'PY'
import sys
import zipfile
from pathlib import Path

dist = Path('dist')
files = {p.relative_to(dist).as_posix(): p for p in dist.rglob('*') if p.is_file()}
files['LICENSE'] = Path(sys.argv[2])
with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as archive:
  for name in sorted(files):
    info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
    info.external_attr = 0o644 << 16
    archive.writestr(info, files[name].read_bytes(), zipfile.ZIP_DEFLATED, 9)
PY
python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest(), sys.argv[1])' "$zip"
