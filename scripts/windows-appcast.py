#!/usr/bin/env python3
"""Bluelium : appcast WinSparkle (Windows x64) signé avec la clé EdDSA.

Usage : windows-appcast.py <update.exe> <version> <version WinSparkle> <url> <sortie.xml>
  SPARKLE_PRIVATE_KEY  clé privée EdDSA (format de Sparkle : base64 de la
                       graine de 32 octets, ou des 64/96 octets d'avant),
                       sinon le fichier BLUELIUM_SPARKLE_KEY
                       (défaut ~/.config/bluelium/sparkle-private-key).
La clé doit correspondre à autobuild/sparkle-public-key, que les builds
Windows et macOS embarquent ; sinon rien n'est écrit.
"""
import base64
import email.utils
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

if len(sys.argv) != 6:
  sys.exit(__doc__)
update, version, update_version, url, out = sys.argv[1:]
update = Path(update)

key = os.environ.get('SPARKLE_PRIVATE_KEY', '').strip()
if not key:
  path = Path(os.environ.get('BLUELIUM_SPARKLE_KEY',
                             Path.home() / '.config/bluelium/sparkle-private-key'))
  key = path.read_text(encoding='utf-8').strip()
raw = base64.b64decode(key)
if len(raw) not in (32, 64, 96):
  sys.exit(f'Clé privée EdDSA illisible ({len(raw)} octets)')
private = Ed25519PrivateKey.from_private_bytes(raw[:32])

public = base64.b64encode(private.public_key().public_bytes(
    Encoding.Raw, PublicFormat.Raw)).decode()
expected = (Path(__file__).resolve().parent.parent / 'autobuild' /
            'sparkle-public-key').read_text(encoding='utf-8').strip()
if public != expected:
  sys.exit('La clé privée ne correspond pas à autobuild/sparkle-public-key')

data = update.read_bytes()
signature = base64.b64encode(private.sign(data)).decode()

Path(out).write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:sparkle="http://www.andymatuschak.org/xml-namespaces/sparkle">
  <channel>
    <title>Bluelium</title>
    <item>
      <title>Bluelium {escape(version)}</title>
      <pubDate>{email.utils.formatdate(usegmt=True)}</pubDate>
      <sparkle:version>{escape(update_version)}</sparkle:version>
      <sparkle:shortVersionString>{escape(version)}</sparkle:shortVersionString>
      <sparkle:minimumSystemVersion>10.0</sparkle:minimumSystemVersion>
      <enclosure
        url={quoteattr(url)}
        sparkle:os="windows-x64"
        sparkle:edSignature="{signature}"
        length="{len(data)}"
        type="application/octet-stream"/>
    </item>
  </channel>
</rss>
''', encoding='utf-8', newline='\n')
print(f'Appcast : {out} ({update_version}, {len(data)} octets)')
