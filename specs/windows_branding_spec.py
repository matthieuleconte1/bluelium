"""Bluelium (Windows) : icône de l'app en bleu « Électrique ».

helium-windows génère chrome/app/theme/chromium/win/chromium.ico (exe,
raccourcis, barre des tâches, installateur) depuis l'icône de Helium. Bluelium
le remplace par le sien, fait par tools/bluelium-ico.py depuis les mêmes
images que branding_spec.py (onglets, fenêtres). Les icônes de documents
(chromium_doc.ico, chromium_pdf.ico) restent celles de Helium.
Plateforme : win seulement (voir specs/SERIES).
"""
from pathlib import Path

ICO = Path(__file__).resolve().parent / 'branding' / 'win' / 'chromium.ico'

NEW_FILES = {}
BINARY_FILES = {'chrome/app/theme/chromium/win/chromium.ico': ICO.read_bytes()}
EDITS = []
