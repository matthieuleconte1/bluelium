#!/usr/bin/env python3
"""Bluelium : génère le corps Markdown d'une release GitHub à partir de sa page
de notes de version (docs/patch-notes/<version>.html).

Mise à jour Helium seule (même série, même couleur) : pas de nouvelle page.
La page de la série est reprise (tools/page-notes.py) et les changements
notables de Helium, écrits dans docs/helium/<version>.md, viennent en tête.

Usage :
  tools/release-body.py <version> [dépôt] [--serie <sha>] [--nom <nom>] [--plateforme <texte>]

Conserve toujours « série <sha> (<nom>) » dans le pied de page, vérifié par
autobuild.sh, publish-macos.sh et publish-windows.sh pour détecter une collision
de couleur sur une même version Helium.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

PAGES_PREFIX = "https://matthieuleconte1.github.io/bluelium/patch-notes/"


def clean(fragment: str) -> str:
  text = re.sub(r"<[^>]+>", "", fragment)
  text = html.unescape(text)
  return re.sub(r"\s+", " ", text).strip()


def extract_page(page_path: Path) -> dict:
  raw = page_path.read_text(encoding="utf-8")
  info = {"base": "", "lede": "", "features": [], "also": []}

  m = re.search(r"<span>\s*(Basé sur [^<]+)</span>", raw)
  if m:
    info["base"] = clean(m.group(1))

  m = re.search(r'<p class="lede">([\s\S]*?)</p>', raw)
  if m:
    info["lede"] = clean(m.group(1))

  for sec in re.findall(
      r'<div class="feature-text">([\s\S]*?)</div>', raw
  ):
    lbl = re.search(r'<span class="label">([\s\S]*?)</span>', sec)
    h2 = re.search(r"<h2[^>]*>([\s\S]*?)</h2>", sec)
    ps = re.findall(r"<p(?![^>]*class=\"hint\")[^>]*>([\s\S]*?)</p>", sec)
    if h2:
      info["features"].append({
          "plat": clean(lbl.group(1)) if lbl else "",
          "title": clean(h2.group(1)),
          "desc": " ".join(clean(p) for p in ps[:2] if clean(p)),
      })

  m_also = re.search(r'<ul class="also-list">([\s\S]*?)</ul>', raw)
  if m_also:
    for li in re.findall(r"<li>([\s\S]*?)</li>", m_also.group(1)):
      plat = re.search(r'<span class="plat">([\s\S]*?)</span>', li)
      h3 = re.search(r"<h3>([\s\S]*?)</h3>", li)
      p = re.search(r"<p>([\s\S]*?)</p>", li)
      if h3:
        info["also"].append({
            "plat": clean(plat.group(1)) if plat else "",
            "title": clean(h3.group(1)),
            "desc": clean(p.group(1)) if p else "",
        })

  return info


def couleur_meta(repo: Path, flag: str) -> str:
  out = subprocess.run(
      [sys.executable, str(repo / "tools" / "couleur.py"), str(repo), flag],
      capture_output=True, text=True, check=False,
  )
  return out.stdout.strip() if out.returncode == 0 else ""


def main() -> None:
  args = sys.argv[1:]
  opts = {}
  pos = []
  i = 0
  while i < len(args):
    if args[i].startswith("--") and i + 1 < len(args):
      opts[args[i]] = args[i + 1]
      i += 2
    else:
      pos.append(args[i])
      i += 1

  if not pos:
    sys.exit("Usage : release-body.py <version> [dépôt] [--serie S] [--nom N] [--plateforme P]")

  version = pos[0]
  repo = Path(pos[1]) if len(pos) > 1 else Path(__file__).resolve().parent.parent
  serie = opts.get("--serie") or couleur_meta(repo, "--serie")
  nom = opts.get("--nom") or couleur_meta(repo, "--nom")
  plateforme = opts.get("--plateforme", "")
  helium_tag = version.split("-", 1)[0]

  sys.path.insert(0, str(repo / "tools"))
  page_notes = __import__("page-notes")
  rel = page_notes.page_pour(version, repo)
  page = repo / rel if rel else repo / "docs" / "patch-notes" / f"{version}.html"
  page_version = page.stem
  lines = []

  if page_version != version:
    # Mise à jour Helium seule : changements de Helium, puis rappel de la série.
    lines.append(f"Mise à jour de la base vers Helium {helium_tag}. Les fonctions Bluelium sont celles de la {page_version}.")
    lines.append("")
    notes = repo / "docs" / "helium" / f"{version}.md"
    if notes.is_file():
      lines.append(f"## Helium {helium_tag}")
      lines.append("")
      lines.append(notes.read_text(encoding="utf-8").strip())
      lines.append("")

  if page.is_file() and page_version != version:
    lines.append(
        f"📖 **[Nouveautés de la série ({page_version})]({PAGES_PREFIX}{page_version}.html)**"
    )
    lines.append("")
    base_txt = f"Basé sur Helium {helium_tag}"
  elif page.is_file():
    info = extract_page(page)
    if info["lede"]:
      lines.append(info["lede"])
      lines.append("")

    if info["features"]:
      lines.append("## Nouveautés")
      lines.append("")
      for f in info["features"]:
        plat = f" *({f['plat']})*" if f["plat"] else ""
        lines.append(f"- **{f['title']}**{plat} — {f['desc']}")
      lines.append("")

    if info["also"]:
      lines.append("## Également")
      lines.append("")
      for a in info["also"]:
        plat = f" *({a['plat']})*" if a["plat"] else ""
        lines.append(f"- **{a['title']}**{plat} : {a['desc']}")
      lines.append("")

    lines.append(
        f"📖 **[Voir la page interactive des nouveautés]({PAGES_PREFIX}{version}.html)**"
    )
    lines.append("")

    base_txt = info["base"] or f"Basé sur Helium {helium_tag}"
  else:
    base_txt = f"Basé sur Helium {helium_tag}"

  meta_parts = [base_txt]
  if serie and nom:
    meta_parts.append(f"série {serie} ({nom})")
  elif serie:
    meta_parts.append(f"série {serie}")
  if plateforme:
    meta_parts.append(plateforme)

  lines.append("---")
  lines.append(" · ".join(meta_parts))
  lines.append("")
  lines.append("Installation et mises à jour automatiques : voir le [README](https://github.com/matthieuleconte1/bluelium#readme).")

  print("\n".join(lines))


if __name__ == "__main__":
  main()
