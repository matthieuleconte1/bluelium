"""Bluelium : après une mise à jour, la page des nouveautés dans un nouvel onglet.

Au premier lancement d'une nouvelle version (version de Helium + couleur de la
série, par ex. 0.22.7.1-rouge-sanguine), Bluelium ajoute aux onglets de
démarrage la page du patch note de cette version, publiée depuis
docs/patch-notes/ du dépôt (GitHub Pages). Première installation : rien (la
page d'accueil Helium s'en charge), la version est seulement mémorisée.
Navigation privée, invité, relance après plantage ou URL passée en ligne de
commande : rien non plus.

La couleur est calculée à l'application de la série (tools/couleur.py, comme
les builds). Sans historique git (copie sans .git), elle est vide et la
fonction est désactivée pour ce build.
"""
import subprocess
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent


def _couleur():
  try:
    out = subprocess.run([sys.executable, str(_REPO / 'tools' / 'couleur.py'),
                          str(_REPO)], capture_output=True, text=True,
                         timeout=60)
  except (OSError, subprocess.SubprocessError):
    return ''
  name = out.stdout.strip()
  return name if out.returncode == 0 and name.replace('-', '').isalpha() else ''


NOTES_H = 'chrome/browser/ui/startup/bluelium_whats_new.h'

NEW_FILES = {
    NOTES_H: '''// Bluelium : page des nouveautés après une mise à jour.
#ifndef CHROME_BROWSER_UI_STARTUP_BLUELIUM_WHATS_NEW_H_
#define CHROME_BROWSER_UI_STARTUP_BLUELIUM_WHATS_NEW_H_

namespace bluelium {

// Couleur de la série, écrite par specs/whats_new_spec.py ; vide : désactivé.
inline constexpr char kSerieColour[] = "%s";

inline constexpr char kPatchNotesUrlPrefix[] =
    "https://matthieuleconte1.github.io/bluelium/patch-notes/";

}  // namespace bluelium

#endif  // CHROME_BROWSER_UI_STARTUP_BLUELIUM_WHATS_NEW_H_
''' % _couleur(),
}

IMPL = 'chrome/browser/ui/startup/startup_browser_creator_impl.cc'

EDITS = [
    ('chrome/common/pref_names.h',
     'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n',
     'inline constexpr char kGlypheFollowPageColor[] = "glyphe.follow_page_color";\n'
     '// Bluelium : dernière version dont les nouveautés ont été proposées.\n'
     'inline constexpr char kBlueliumNotesVersion[] = "bluelium.notes_version";\n'),
    ('chrome/browser/ui/prefs/prefs_tab_helper.cc',
     '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n',
     '  registry->RegisterBooleanPref(prefs::kGlypheFollowPageColor, false);\n'
     '  registry->RegisterStringPref(prefs::kBlueliumNotesVersion, "");\n'),
    (IMPL,
     '#include "chrome/common/pref_names.h"\n',
     '#include "chrome/common/pref_names.h"\n'
     '#include "base/version_info/version_info.h"\n'
     '#include "chrome/browser/ui/startup/bluelium_whats_new.h"\n'),
    (IMPL,
     '  // Maybe add any tabs which the user has previously pinned.\n'
     '  AppendTabs(pinned_tabs, &tabs);\n',
     '  // Bluelium : nouvelle version, sa page de nouveautés en plus. Couleur\n'
     '  // lue dans une std::string : pas de condition constante\n'
     '  // (-Wunreachable-code) quand elle est vide.\n'
     '  const std::string bluelium_colour(bluelium::kSerieColour);\n'
     '  if (launch_result == LaunchResult::kNormally &&\n'
     '      process_startup == chrome::startup::IsProcessStartup::kYes &&\n'
     '      !bluelium_colour.empty()) {\n'
     '    std::string helium_version(version_info::GetHeliumVersionNumber());\n'
     '#if BUILDFLAG(IS_WIN)\n'
     '    // Le dernier nombre porte aussi la série (scripts/build-windows.py,\n'
     '    // numero_plateforme) : la page est au nom de la version de Helium.\n'
     '    const base::Version numbers(helium_version);\n'
     '    if (numbers.IsValid() && numbers.components().size() == 4 &&\n'
     '        numbers.components()[3] >= 10000) {\n'
     '      std::vector<uint32_t> parts = numbers.components();\n'
     '      parts[3] /= 10000;\n'
     '      helium_version = base::Version(std::move(parts)).GetString();\n'
     '    }\n'
     '#endif\n'
     '    const std::string version = helium_version + "-" + bluelium_colour;\n'
     '    PrefService* prefs = profile_->GetPrefs();\n'
     '    const std::string seen = prefs->GetString(prefs::kBlueliumNotesVersion);\n'
     '    if (seen != version) {\n'
     '      prefs->SetString(prefs::kBlueliumNotesVersion, version);\n'
     '      if (!seen.empty()) {\n'
     '        UrlsToTabs({GURL(std::string(bluelium::kPatchNotesUrlPrefix) +\n'
     '                         version + ".html")},\n'
     '                   &tabs);\n'
     '      }\n'
     '    }\n'
     '  }\n'
     '\n'
     '  // Maybe add any tabs which the user has previously pinned.\n'
     '  AppendTabs(pinned_tabs, &tabs);\n'),
]
