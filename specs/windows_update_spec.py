r"""Bluelium (Windows) : mises à jour automatiques (WinSparkle) depuis GitHub.

Helium Windows embarque WinSparkle (patchs updater de helium-windows),
activé seulement avec une clé EdDSA et une organisation Authenticode passées
à GN. Bluelium lui donne sa clé EdDSA (la même que Sparkle sur macOS,
autobuild/sparkle-public-key) et son appcast GitHub (spec sparkle_bluelium).

Après :
  - nom d'application « Bluelium » pour WinSparkle (réglages rangés sous
    HKCU\Software\Bluelium, pas dans ceux de Helium) ;
  - version comparée par WinSparkle : bluelium_update_version (GN), soit
    <version Helium>.<AAAAMMJJ>.<hhmm> de la date du commit de la série
    (scripts/build-windows.py) : une nouvelle couleur sur la même version
    de Helium est aussi proposée ; vide = version de Helium, comme avant ;
  - installation système (Program Files) : l'installateur Bluelium n'a pas
    de signature Authenticode, la signature EdDSA de la mise à jour suffit.
    L'installation par utilisateur (%LOCALAPPDATA%) ne vérifiait déjà que
    l'EdDSA, dans WinSparkle.
Plateforme : win seulement (voir specs/SERIES).
"""

NEW_FILES = {}

EDITS = [
  ('chrome/updater/winsparkle.gni',
   '  winsparkle_check_interval = 3600\n',
   '  winsparkle_check_interval = 3600\n'
   '\n'
   '  # Bluelium : version comparée par WinSparkle (vide = version de Helium).\n'
   '  bluelium_update_version = ""\n'),
  ('chrome/browser/BUILD.gn',
   '      "WINSPARKLE_CHECK_INTERVAL=$winsparkle_check_interval",\n',
   '      "WINSPARKLE_CHECK_INTERVAL=$winsparkle_check_interval",\n'
   '      "BLUELIUM_UPDATE_VERSION=\\"$bluelium_update_version\\"",\n'),
  ('chrome/browser/win/winsparkle_glue.cc',
   '      const std::wstring version =\n'
   '          base::UTF8ToWide(std::string(version_info::GetHeliumVersionNumber()));\n'
   '      win_sparkle_set_app_details(L"Helium", L"Helium", version.c_str());\n',
   '      // Bluelium : version avec la date de la série, nom propre. Pas de\n'
   '      // condition constante (-Wunreachable-code, actif depuis Helium 0.22.7).\n'
   '      std::string version_utf8(BUILDFLAG(BLUELIUM_UPDATE_VERSION));\n'
   '      if (version_utf8.empty()) {\n'
   '        version_utf8 = std::string(version_info::GetHeliumVersionNumber());\n'
   '      }\n'
   '      const std::wstring version = base::UTF8ToWide(version_utf8);\n'
   '      win_sparkle_set_app_details(L"Bluelium", L"Bluelium", version.c_str());\n'),
  ('chrome/installer/helium_update_helper/payload_verifier.cc',
   '  auto [trusted, org_matches] = VerifyAuthenticode(file, path.value());\n'
   '  if (!trusted) {\n'
   '    return false;\n'
   '  }\n',
   '  auto [trusted, org_matches] = VerifyAuthenticode(file, path.value());\n'
   '  // Bluelium : installateur sans signature Authenticode, la signature\n'
   '  // EdDSA (clé Bluelium) suffit.\n'
   '  if (!trusted) {\n'
   '    return VerifyEdDSA(bytes, signature_b64);\n'
   '  }\n'),
]
