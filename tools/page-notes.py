#!/usr/bin/env python3
"""Bluelium : page de notes de version d'une version, ou rien.

Usage : page-notes.py <version> [dépôt] [--ref <ref git>]

Affiche le chemin (docs/patch-notes/…) de la page à utiliser pour <version>
(« <version Helium>-<couleur> ») et sort en 0, ou sort en 1 sans rien afficher.

- docs/patch-notes/<version>.html si elle existe ;
- sinon, mise à jour Helium seule : même série, donc même couleur (voir la
  ligne « Bluelium-Serie: » dans tools/couleur.py). La page de la série est
  celle de la version précédente de même couleur, la plus récente. La release
  reprend cette page et ajoute ses changements Helium (docs/helium/<version>.md).

--ref lit la liste dans un commit (ex. origin/main) au lieu du disque.
"""
import subprocess
import sys
from pathlib import Path

DIR = 'docs/patch-notes'


def cle(nom):
  helium = nom.split('-', 1)[0]
  return tuple(int(p) if p.isdigit() else 0 for p in helium.split('.'))


def pages(repo, ref):
  if ref:
    out = subprocess.run(['git', '-C', str(repo), 'ls-tree', '--name-only', f'{ref}:{DIR}'],
                         capture_output=True, text=True, check=False).stdout.split()
    return [n for n in out if n.endswith('.html')]
  d = repo / DIR
  return [p.name for p in d.glob('*.html')] if d.is_dir() else []


def page_pour(version, repo, ref=None):
  noms = pages(repo, ref)
  if f'{version}.html' in noms:
    return f'{DIR}/{version}.html'
  if '-' not in version:
    return None
  couleur = version.split('-', 1)[1]
  memes = [n for n in noms if n != 'modele.html' and n.split('-', 1)[-1] == f'{couleur}.html']
  if not memes:
    return None
  return f'{DIR}/{max(memes, key=cle)}'


def main():
  args = sys.argv[1:]
  ref = None
  if '--ref' in args:
    i = args.index('--ref')
    ref = args[i + 1]
    del args[i:i + 2]
  if not args:
    sys.exit('Usage : page-notes.py <version> [dépôt] [--ref <ref>]')
  repo = Path(args[1]) if len(args) > 1 else Path(__file__).resolve().parent.parent
  page = page_pour(args[0], repo, ref)
  if not page:
    sys.exit(1)
  print(page)


if __name__ == '__main__':
  main()
