"""Bluelium (Windows) : icônes de l'app en bleu « Électrique ».

helium-windows génère chrome/app/theme/chromium/win/chromium.ico (exe,
raccourcis, barre des tâches, installateur) et les icônes de documents
(chromium_doc.ico, chromium_pdf.ico : fichiers HTML et PDF ouverts par le
navigateur) depuis celles de Helium. Bluelium les remplace par les siennes,
faites par tools/bluelium-ico.py depuis les images de specs/branding/.
Plateforme : win seulement (voir specs/SERIES).
"""
from pathlib import Path

WIN = Path(__file__).resolve().parent / 'branding' / 'win'
THEME = 'chrome/app/theme/chromium/win/'

NEW_FILES = {}
BINARY_FILES = {
    THEME + name: (WIN / name).read_bytes()
    for name in ('chromium.ico', 'chromium_doc.ico', 'chromium_pdf.ico')
}
EDITS = []
