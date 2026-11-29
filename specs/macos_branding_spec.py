"""Bluelium : icône macOS en bleu « Électrique » (voir branding_spec.py).

Remplace les fichiers que helium-macos copie (resources/platform_resources.txt) :
Assets.car (icône Liquid Glass de macOS 26 et images des versions antérieures)
et app.icns, générés par tools/bluelium-icons.py avec actool d'Xcode.
"""
from pathlib import Path

ART = Path(__file__).resolve().parent / 'branding' / 'mac'
MAC = 'chrome/app/theme/chromium/mac/'

BINARY_FILES = {
  MAC + 'Assets.car': (ART / 'Assets.car').read_bytes(),
  MAC + 'app.icns': (ART / 'app.icns').read_bytes(),
}
