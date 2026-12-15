#!/usr/bin/env bash
# CI macOS : une étape de compilation, dans le temps qui reste au job.
# Usage : phase.sh <début du job (epoch)> <durée max du job, minutes>
# Écrit status=running (à reprendre au job suivant) ou status=finished dans
# $GITHUB_OUTPUT. Garde RESERVE_MIN minutes pour emballer et envoyer l'état.
set -uo pipefail
WORK=${BLUELIUM_MAC_WORK:?}
W=$WORK/helium-macos
START=${1:?}; MINUTES=${2:?}
RESERVE_MIN=${RESERVE_MIN:-75}
OUT=${GITHUB_OUTPUT:-/dev/null}

# shellcheck source=/dev/null
. "$WORK/meta.env"
if [ "$(uname -m)" != "${HOST_ARCH:-$(uname -m)}" ]; then
  echo "ÉCHEC : état préparé sur une machine ${HOST_ARCH}, ce job tourne sur $(uname -m)" >&2
  exit 1
fi

remaining=$(( MINUTES*60 - RESERVE_MIN*60 - $(date +%s) + START ))
if [ "$remaining" -le 600 ]; then
  echo "ÉCHEC : plus assez de temps dans ce job (${remaining} s)" >&2
  exit 1
fi
echo "Compilation de $VERSION pendant au plus $((remaining / 60)) min"
echo "status=running" >> "$OUT"

# Compilations en parallèle selon la mémoire : les runners « macos-latest »
# vont de 3 cœurs / 7 Go à 5 cœurs / 14 Go, et un fichier Blink prend
# jusqu'à ~2 Go. Trop de compilations sur 7 Go : la machine swappe et des
# compilateurs sont tués (exit=-1). JOBS (variable) l'emporte.
ncpu=$(sysctl -n hw.ncpu)
mem_gb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
if [ -n "${SISO_REAPI_ADDRESS:-}" ]; then
  JOBS=${JOBS:-}
  echo "Machine : $ncpu cœurs, $mem_gb Go ; exécution distante Siso ($SISO_REAPI_ADDRESS)${JOBS:+, -j $JOBS}"
else
  if [ -z "${JOBS:-}" ]; then
    JOBS=$(( (mem_gb - 2) / 2 ))
    [ "$JOBS" -ge 1 ] || JOBS=1
    [ "$JOBS" -le "$ncpu" ] || JOBS=$ncpu
  fi
  echo "Machine : $ncpu cœurs, $mem_gb Go ; $JOBS compilations en parallèle"
fi

TIMEOUT=$(command -v gtimeout || command -v timeout)
export _root_dir=$W
compile() {
  local left=$(( MINUTES*60 - RESERVE_MIN*60 - $(date +%s) + START ))
  "$TIMEOUT" -k 7m -s TERM "${left}s" \
    bash "$W/devutils/shared.sh" build ${1:+-j "$1"}
}
code=0
compile "$JOBS" || code=$?
# Un échec peut venir d'un compilateur tué faute de mémoire : une seconde
# tentative, avec moitié moins de compilations, s'il reste au moins 20 min.
if [ -n "$JOBS" ] && [ "$code" != 0 ] && [ "$code" != 124 ] \
   && [ $(( MINUTES*60 - RESERVE_MIN*60 - $(date +%s) + START )) -gt 1200 ]; then
  JOBS=$(( JOBS > 1 ? JOBS / 2 : 1 ))
  echo "=== échec (code $code) : nouvelle tentative avec $JOBS compilations en parallèle"
  code=0
  compile "$JOBS" || code=$?
fi
case $code in
  0)   echo "status=finished" >> "$OUT"; echo "=== compilation terminée" ;;
  124) echo "=== temps écoulé : la suite au job suivant" ;;
  # status=erreur : le bilan ne relance pas (une reprise referait la même erreur).
  *)   echo "status=erreur" >> "$OUT"
       echo "ÉCHEC : la compilation a échoué (code $code)" >&2; exit "$code" ;;
esac
