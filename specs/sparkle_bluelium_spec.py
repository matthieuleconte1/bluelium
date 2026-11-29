"""Bluelium : mises à jour automatiques intégrées (Sparkle, WinSparkle) depuis GitHub.

Helium embarque Sparkle sur macOS et WinSparkle sur Windows mais les pointe
vers ses propres serveurs
(updates.helium.computer), et ne vérifie les mises à jour que si les
« services Helium » sont acceptés. Pour Bluelium :
- l'appcast est un fichier de la release GitHub « appcast » du dépôt
  Bluelium : appcast-<arch>.xml sur macOS (réécrit par
  scripts/package-macos.sh), appcast-windows-x64.xml sur Windows (réécrit
  par scripts/publish-windows.sh) ;
- la vérification ne dépend plus que du réglage « mises à jour » (activé par
  défaut), pas des services Helium : GitHub n'est pas un service Helium.

Les mises à jour sont signées avec la clé EdDSA Bluelium (clé publique
autobuild/sparkle-public-key, passée à GN par scripts/build-macos.sh et
scripts/build-windows.py ; clé privée : secret SPARKLE_PRIVATE_KEY).
Plateformes : mac et win (voir specs/SERIES et windows_update_spec.py).
"""
NEW_FILES = {}
_HS = 'components/helium_services/helium_services_helpers.cc'
EDITS = [
 (_HS,
  'constexpr std::string_view kUpdateBaseUrl = "https://updates.helium.computer/";',
  '// Bluelium : appcast publié sur GitHub (release « appcast »).\n'
  'constexpr std::string_view kUpdateBaseUrl =\n'
  '    "https://github.com/matthieuleconte1/bluelium/releases/download/appcast/";'),
 (_HS,
  '    "mac/appcast-" CPU_ARCH_STR ".xml";',
  '    "appcast-" CPU_ARCH_STR ".xml";'),
 (_HS,
  '    "win/appcast.xml";',
  '    "appcast-windows-x64.xml";  // Bluelium : x64 seulement'),
 (_HS,
  'bool ShouldAccessUpdateService(const PrefService& prefs) {\n'
  '  return ShouldAccessServices(prefs) &&\n'
  '         prefs.GetBoolean(prefs::kHeliumUpdateFetchingEnabled);\n'
  '}\n',
  'bool ShouldAccessUpdateService(const PrefService& prefs) {\n'
  '  // Bluelium : mises à jour depuis GitHub, sans les services Helium.\n'
  '  return prefs.GetBoolean(prefs::kHeliumUpdateFetchingEnabled);\n'
  '}\n'),
]
