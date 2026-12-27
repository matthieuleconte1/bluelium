#!/usr/bin/env python3
"""Bluelium : build Windows (x64) à partir de helium-windows.

Même déroulé que macOS et Linux : étapes de Helium (téléchargement, élagage,
patchs, substitutions, traductions, version, ressources), PUIS la série
Bluelium (specs/SERIES, plateforme « win »), compilation, installateur.
Tourne sur Windows, dans un dépôt helium-windows (sous-modules compris) :
réutilise ses scripts (dossier scripts/ de helium-windows).

Usage (depuis n'importe où) :
  build-windows.py prepare  <helium-windows> <dépôt bluelium> <version>
      Sources + série Bluelium + gn gen. Écrit build/meta.env, build/series.log
      et les .patch régénérés dans build/patches-<version>/.
  build-windows.py compile  <helium-windows> [début du job (epoch) minutes]
      Compile. Sans échéance : jusqu'au bout. Avec : s'arrête à temps
      (RESERVE_MIN minutes avant la fin du job, défaut 60) et sort en 42
      (à reprendre au job suivant). 0 : compilation finie.
  build-windows.py refresh  <helium-windows> <dépôt bluelium> <version>
      À la reprise d'un état : réécrit les fichiers créés par la série
      (NEW_FILES des specs, avec les éditions qui les visent) qui ont changé
      depuis, et met meta.env à la version demandée. Les éditions des
      fichiers de Chromium ne sont pas rejouées, sauf retouches REPRISE d'une
      spec (chemin, ancien texte, nouveau texte), et fichiers propres à Helium
      cités dans FICHIERS_HELIUM, refaits depuis sa copie. Shimmer Tab est
      remplacé si downloads.ini en donne une autre version.
  build-windows.py package  <helium-windows> <dossier de sortie>
      Installateur non signé bluelium-<version>-windows-x64-installer.exe
      (+ .sha256), à partir du script NSIS de Helium renommé, et paquet de
      mise à jour WinSparkle bluelium-<version>-windows-x64-update.exe
      (mini_installer de Chromium).

Variables : JOBS (tâches de compilation), RESERVE_MIN.
Sans symboles de débogage (symbol_level=0) : place disque des runners gratuits.
Non signé (SmartScreen). Mises à jour WinSparkle vérifiées par la clé EdDSA de
Bluelium (specs windows_update et sparkle_bluelium, scripts/publish-windows.sh).
"""
import configparser
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


def helium(root):
  root = Path(root).resolve()
  if not (root / 'build.py').is_file() or not (root / 'helium-chromium' / 'utils').is_dir():
    sys.exit(f'{root} : pas un dépôt helium-windows avec ses sous-modules')
  sys.path.insert(0, str(root))
  sys.path.insert(0, str(root / 'helium-chromium' / 'utils'))
  os.chdir(root)
  return root


def meta(root):
  values = {}
  for line in (root / 'build' / 'meta.env').read_text(encoding='utf-8').splitlines():
    key, _, value = line.partition('=')
    values[key] = value.strip('"')
  return values


def prepare(root, repo, version):
  repo = Path(repo).resolve()  # avant helium(), qui change de dossier
  root = helium(root)
  from scripts import BUILD_DIR, DOWNLOAD_CACHE, OUT_DIR, SOURCE_TREE, gn, remoteexec, source
  from scripts.toolchain import make_tmp_paths
  from _common import USE_REGISTRY, ExtractorEnum

  # Sources en plus de Bluelium (Shimmer Tab, PDF.js) : tout sauf l'archive
  # Chromium Linux, que helium-windows remplace par la sienne.
  ours = configparser.RawConfigParser()
  ours.read(repo / 'downloads.ini', encoding='utf-8')
  extra = configparser.RawConfigParser()
  for section in ours.sections():
    if not section.startswith('chromium-'):
      extra[section] = ours[section]
  buf = io.StringIO()
  extra.write(buf)
  downloads = root / 'downloads.ini'
  text = downloads.read_text(encoding='utf-8')
  if '[shimmer-tab]' not in text:
    downloads.write_text(text.rstrip('\n') + '\n\n' + buf.getvalue(), encoding='utf-8',
                         newline='\n')

  # Étapes de Helium, comme build.py prepare_source (archive x64 préparée).
  SOURCE_TREE.mkdir(parents=True, exist_ok=True)
  (BUILD_DIR / 'download_cache').mkdir(parents=True, exist_ok=True)
  make_tmp_paths()
  source.fetch(True, False, {ExtractorEnum.SEVENZIP: USE_REGISTRY,
                             ExtractorEnum.WINRAR: USE_REGISTRY})
  # Archives déjà extraites : place libre pour la compilation (runners
  # GitHub gratuits, disque limité).
  shutil.rmtree(DOWNLOAD_CACHE, ignore_errors=True)
  source.prune()
  source.apply_patches()
  source.substitute()
  source.set_version()
  set_platform_number(SOURCE_TREE, repo, version)
  source.copy_resources()

  # Série Bluelium sur l'arbre final.
  out = BUILD_DIR / f'patches-{version}'
  env = dict(os.environ, PYTHONUTF8='1',
             PATCH_BIN=str(SOURCE_TREE / 'third_party/git/usr/bin/patch.exe'))
  result = subprocess.run(
      [sys.executable, str(repo / 'tools' / 'apply-series.py'), str(SOURCE_TREE), str(repo),
       str(out), 'win'], env=env, capture_output=True, text=True, encoding='utf-8')
  log = result.stdout + result.stderr
  (BUILD_DIR / 'series.log').write_text(log, encoding='utf-8')
  print(log)
  if result.returncode != 0:
    failed = next((l for l in log.splitlines() if 'ÉCHEC' in l), '?')
    sys.exit(f'ÉCHEC : un patch Bluelium ne s\'applique pas sur Helium Windows : {failed[:160]}')

  remoteexec.configure()
  # WinSparkle (specs windows_update et sparkle_bluelium) : clé EdDSA de
  # Bluelium. Helium exige aussi une organisation Authenticode ; l'installateur
  # Bluelium n'est pas signé, la valeur ne correspond donc à rien et seule
  # l'EdDSA compte (spec windows_update).
  os.environ['WINSPARKLE_ED_KEY'] = (
      repo / 'autobuild' / 'sparkle-public-key').read_text(encoding='utf-8').strip()
  os.environ['WINSPARKLE_AUTHENTICODE_ORG'] = 'Bluelium'
  gn.write_args(False, False)
  # Sans symboles de débogage : les PDB de symbol_level=1 ne tiennent pas sur
  # le disque d'un runner gratuit (Helium compile sur de gros runners Depot).
  args_gn = OUT_DIR / 'args.gn'
  text = args_gn.read_text(encoding='utf-8')
  if 'symbol_level=1\n' not in text:
    sys.exit('ÉCHEC : args.gn de Helium sans symbol_level=1, à revoir')
  if 'enable_winsparkle=true\n' not in text:
    sys.exit('ÉCHEC : args.gn sans enable_winsparkle=true (WinSparkle de Helium a changé ?)')
  text = text.replace('\nsymbol_level=1\n', '\nsymbol_level=0\n')
  args_gn.write_text(set_update_version(text, update_version(repo, version)), encoding='utf-8')
  gn.gen()

  write_meta(BUILD_DIR, repo, version)
  print(f'=== préparé : Bluelium {version} (Windows x64), compilation à lancer')


def date_serie(repo):
  """Date (UTC, AAAAMMJJ.hhmm) du commit de la série."""
  serie = subprocess.run([sys.executable, str(repo / 'tools' / 'couleur.py'), str(repo),
                          '--serie'], capture_output=True, text=True, check=True).stdout.strip()
  date = subprocess.run(['git', '-C', str(repo), 'log', '-1', '--format=%cd',
                         '--date=format-local:%Y%m%d.%H%M', serie],
                        capture_output=True, text=True, check=True,
                        env=dict(os.environ, TZ='UTC')).stdout.strip()
  if not re.fullmatch(r'\d{8}\.\d{4}', date):
    sys.exit(f'ÉCHEC : date de la série {serie} illisible : {date!r}')
  return date


def numero_plateforme(platform, date):
  """Quatrième nombre de la version compilée : <plateforme Helium> x 10000 +
  tranches de 6 h depuis le 2026-12-01. L'installateur de Chromium range
  chaque version dans un dossier à son numéro : avec le même numéro, une
  nouvelle série sur la même version de Helium doit écraser les fichiers du
  navigateur ouvert, et la mise à jour intégrée échoue (« the installer
  callback reported a failure »). Un nombre de version Windows tient sur
  16 bits."""
  import datetime
  jour = datetime.datetime.strptime(date, '%Y%m%d.%H%M')
  tranche = int((jour - datetime.datetime(2026, 12, 1)).total_seconds() // (6 * 3600))
  numero = platform * 10000 + tranche
  if not 0 <= tranche < 10000 or numero > 65535:
    sys.exit(f'ÉCHEC : numéro de version Windows hors limites ({platform}, {date})')
  return numero


def set_platform_number(source_tree, repo, version):
  path = source_tree / 'chrome' / 'VERSION'
  text = path.read_text(encoding='utf-8')
  numero = numero_plateforme(int(version.split('-', 1)[0].split('.')[3]), date_serie(repo))
  new_text, n = re.subn(r'^HELIUM_PLATFORM=\d+$', f'HELIUM_PLATFORM={numero}', text, flags=re.M)
  if n != 1:
    sys.exit('ÉCHEC : chrome/VERSION sans HELIUM_PLATFORM')
  if new_text != text:
    path.write_text(new_text, encoding='utf-8', newline='\n')
  print(f'chrome/VERSION : HELIUM_PLATFORM={numero}')


def update_version(repo, version):
  """Version comparée par WinSparkle : <Helium>.<AAAAMMJJ>.<hhmm> (UTC) de la
  date du commit de la série. Même couleur, même numéro ; nouvelle couleur,
  numéro plus grand. Deux segments : WinSparkle compare avec atoi (32 bits)."""
  date = date_serie(repo)
  return f'{version.split("-", 1)[0]}.{date}'


def set_update_version(args_text, value):
  lines = [l for l in args_text.splitlines() if not l.startswith('bluelium_update_version=')]
  return '\n'.join(lines + [f'bluelium_update_version="{value}"']) + '\n'


def write_meta(build_dir, repo, version):
  couleur = [sys.executable, str(repo / 'tools' / 'couleur.py'), str(repo)]
  serie = subprocess.run(couleur + ['--serie'], capture_output=True, text=True,
                         check=True).stdout.strip()
  nom = subprocess.run(couleur + ['--nom'], capture_output=True, text=True,
                       encoding='utf-8', check=True).stdout.strip()
  (build_dir / 'meta.env').write_text(
      f'VERSION={version}\nHELIUM_TAG={version.split("-", 1)[0]}\nSERIE={serie}\n'
      f'NOM="{nom}"\nARCH=x64\n', encoding='utf-8', newline='\n')


def refresh_shimmer(source_tree, repo):
  """Remplace third_party/shimmer si sa version n'est plus celle du dépôt."""
  import urllib.request
  import zipfile
  downloads = configparser.ConfigParser()
  downloads.read(repo / 'downloads.ini', encoding='utf-8')
  wanted = downloads['shimmer-tab']
  folder = source_tree / 'third_party' / 'shimmer'
  readme = (folder / 'README.chromium').read_text(encoding='utf-8')
  if f'Version: {wanted["version"]}\n' in readme:
    return 0
  with urllib.request.urlopen(wanted['url'], timeout=120) as response:
    data = response.read()
  if hashlib.sha256(data).hexdigest() != wanted['sha256']:
    sys.exit(f'ÉCHEC : somme de contrôle de {wanted["url"]}')
  # Fichiers de compilation ajoutés par shimmer-tab-component.patch.
  kept = {name: (folder / name).read_text(encoding='utf-8')
          for name in ('BUILD.gn', 'generate_file_list.py')}
  kept['README.chromium'] = re.sub(r'^Version: .*$', f'Version: {wanted["version"]}',
                                   readme, flags=re.M)
  shutil.rmtree(folder)
  with zipfile.ZipFile(io.BytesIO(data)) as archive:
    archive.extractall(folder)
  for name, content in kept.items():
    (folder / name).write_text(content, encoding='utf-8', newline='\n')
  print(f'remplacé : third_party/shimmer ({wanted["version"]})')
  return 1


def refresh(root, repo, version):
  """Remet à jour, dans un arbre déjà préparé, les fichiers neufs de la série."""
  import runpy
  repo = Path(repo).resolve()
  root = helium(root)
  from scripts import BUILD_DIR, SOURCE_TREE
  specs = []
  for line in (repo / 'specs' / 'SERIES').read_text(encoding='utf-8').splitlines():
    line = line.split('#', 1)[0].strip()
    if line:
      _, spec, *rest = line.split()
      if spec != '-' and (not rest or 'win' in rest[0].split(',')):
        specs.append(runpy.run_path(str(repo / 'specs' / spec)))
  # Contenu attendu des fichiers neufs, éditions des specs suivantes
  # comprises (même ordre et mêmes règles que apply_spec.py : une spec
  # applique ses éditions, puis écrit ses fichiers neufs).
  expected = {}
  for s in specs:
    for path in s.get('FICHIERS_HELIUM', []):
      expected[path] = (root / 'helium-chromium' / 'chromium' / path).read_text(
          encoding='utf-8')
  for s in specs:
    for e in s.get('EDITS', []):
      path, old, new = e[0], e[1], e[2]
      upstream = e[3] if len(e) > 3 else None
      text = expected.get(path)
      if text is None or new in text or (upstream and upstream in text and old not in text):
        continue
      if text.count(old) != 1:
        sys.exit(f'ÉCHEC : motif introuvable dans {path} (fichier neuf de la série)')
      expected[path] = text.replace(old, new, 1)
    expected.update(s.get('NEW_FILES', {}))
  changed = refresh_shimmer(SOURCE_TREE, repo)
  for path, content in expected.items():
    target = SOURCE_TREE / path
    if target.is_file() and target.read_text(encoding='utf-8') == content:
      continue
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding='utf-8', newline='\n')
    changed += 1
    print(f'réécrit : {path}')
  # Retouches d'éditions déjà appliquées à des fichiers de Chromium.
  for s in specs:
    for path, old, new in s.get('REPRISE', []):
      target = SOURCE_TREE / path
      text = target.read_text(encoding='utf-8')
      # `old` peut rester dans `new` (ajout) : ne pas l'ajouter deux fois.
      if old in text and not (old in new and new in text):
        target.write_text(text.replace(old, new), encoding='utf-8', newline='\n')
        changed += 1
        print(f'retouché : {path}')
  # Fichiers binaires (icônes) : la dernière spec qui les donne l'emporte.
  binaries = {}
  for s in specs:
    binaries.update(s.get('BINARY_FILES', {}))
  for path, data in binaries.items():
    target = SOURCE_TREE / path
    if target.is_file() and target.read_bytes() == data:
      continue
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    changed += 1
    print(f'réécrit : {path}')
  set_platform_number(SOURCE_TREE, repo, version)
  # Version WinSparkle de la série actuelle (GN régénère build.ninja seul).
  from scripts import OUT_DIR
  args_gn = OUT_DIR / 'args.gn'
  text = args_gn.read_text(encoding='utf-8')
  new_text = set_update_version(text, update_version(repo, version))
  if new_text != text:
    args_gn.write_text(new_text, encoding='utf-8')
    print('args.gn : bluelium_update_version mis à jour')
  write_meta(BUILD_DIR, repo, version)
  print(f'=== {changed} fichier(s) de la série mis à jour, version {version}')


def compile_(root, start=None, minutes=None):
  helium(root)
  from scripts import gn, remoteexec
  # Retiré de helium-windows en 0.22.7 (nous ne compilons pas à distance).
  if hasattr(remoteexec, 'set_environment'):
    remoteexec.set_environment()
  timeout = None
  if start is not None:
    reserve = int(os.environ.get('RESERVE_MIN', '60'))
    timeout = int(minutes) * 60 - reserve * 60 - (int(time.time()) - int(start))
    if timeout <= 600:
      sys.exit(f'ÉCHEC : plus assez de temps dans ce job ({timeout} s)')
    print(f'Compilation pendant au plus {timeout // 60} min')
  jobs = os.environ.get('JOBS') or None
  # Sort en 42 si l'échéance tombe (scripts/toolchain.py de Helium).
  gn.autoninja(gn.RELEASE_TARGETS, jobs, timeout)
  print('=== compilation terminée')


def package(root, dest):
  dest = Path(dest).resolve()  # avant helium(), qui change de dossier
  root = helium(root)
  from scripts import OUT_DIR, SOURCE_TREE
  info = meta(root)
  version = info['VERSION']
  dest.mkdir(parents=True, exist_ok=True)

  # Script NSIS de Helium, au nom de Bluelium, installé dans
  # %LOCALAPPDATA%\Bluelium (ou Program Files\Bluelium), comme la spec
  # windows_identity.
  nsi = (root / 'installer' / 'helium.nsi').read_text(encoding='utf-8')
  for old, new in (
      ('!define PRODUCT_NAME "Helium"', '!define PRODUCT_NAME "Bluelium"'),
      ('!define PRODUCT_PUBLISHER "imput"', '!define PRODUCT_PUBLISHER "Bluelium"'),
      ('!define PRODUCT_GUID "{FB68A146-637A-48C2-A0C4-1565DE45FEBD}"',
       '!define PRODUCT_GUID "{6D8633B0-A1F1-4A06-8086-5C623F31B488}"'),
      ('\\${PRODUCT_COMPANY_PATH}\\${PRODUCT_NAME}\\', '\\${PRODUCT_NAME}\\'),
      ('VIAddVersionKey "LegalCopyright" "Copyright The Helium Authors"',
       'VIAddVersionKey "LegalCopyright" "Copyright The Helium Authors, Bluelium"'),
      ('$TEMP\\helium_install', '$TEMP\\bluelium_install')):
    if old not in nsi:
      sys.exit(f'ÉCHEC : installer/helium.nsi a changé, introuvable : {old}')
    nsi = nsi.replace(old, new)
  if 'PRODUCT_COMPANY_PATH}\\' in nsi:
    sys.exit('ÉCHEC : installer/helium.nsi : chemin avec la société restant')
  script = root / 'build' / 'bluelium.nsi'
  script.write_text(nsi, encoding='utf-8')

  # VIProductVersion veut quatre nombres : la version de Helium.
  numbers = re.match(r'\d+(\.\d+){3}', version)
  if not numbers:
    sys.exit(f'ÉCHEC : version {version} sans quatre nombres')
  name = f'bluelium-{version}-windows-x64-installer.exe'
  output = dest / name
  subprocess.run([
      str(SOURCE_TREE / 'third_party' / 'nsis' / 'makensis.exe'), '-NOCD',
      f'-DVERSION={numbers.group(0)}', '-DARCH=x64',
      f'-DSETUP_EXE={OUT_DIR / "setup.exe"}',
      f'-DHELIUM_7Z={OUT_DIR / "helium.packed.7z"}',
      f'-DICON_FILE={SOURCE_TREE / "chrome/app/theme/chromium/win/chromium.ico"}',
      f'-DOUTPUT_FILE={output}', f'-DLICENSE_FILE={root / "LICENSE"}',
      str(script)], check=True)
  # Mise à jour WinSparkle : le mini_installer de Chromium (il accepte
  # --do-not-launch-chrome, que passe WinSparkle), pas l'installateur NSIS.
  update = dest / f'bluelium-{version}-windows-x64-update.exe'
  update.write_bytes((OUT_DIR / 'mini_installer.exe').read_bytes())
  for f in (output, update):
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    (dest / f'{f.name}.sha256').write_text(f'{digest}  {f.name}\n', encoding='utf-8',
                                          newline='\n')
  # Version compilée (args.gn) : l'appcast doit annoncer exactement celle-ci.
  compiled = re.search(r'^bluelium_update_version="([^"]+)"$',
                       (OUT_DIR / 'args.gn').read_text(encoding='utf-8'), re.M)
  if not compiled:
    sys.exit('ÉCHEC : args.gn sans bluelium_update_version')
  (dest / 'meta.env').write_text(
      (root / 'build' / 'meta.env').read_text(encoding='utf-8')
      + f'UPDATE_VERSION={compiled.group(1)}\n', encoding='utf-8', newline='\n')
  print(f'=== paquet : {output}, mise à jour : {update} ({compiled.group(1)})')


if __name__ == '__main__':
  # Commande : (fonction, nombres d'arguments acceptés).
  commands = {'prepare': (prepare, (3,)), 'refresh': (refresh, (3,)),
              'compile': (compile_, (1, 3)),
              'package': (package, (2,))}
  command, *rest = sys.argv[1:] or ['']
  if command not in commands or len(rest) not in commands[command][1]:
    sys.exit(__doc__)
  commands[command][0](*rest)
