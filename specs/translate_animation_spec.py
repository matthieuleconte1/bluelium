"""Bluelium : fondu des passages traduits dans helium_translate.js.

Quand un lot de traductions arrive, tout ce qui est à l'écran change en même
temps, avec un seul fondu court (180 ms). Pas de révélation élément par
élément : Chrome et Firefox changent aussi le texte d'un coup.

- Web Animations API uniquement, sans toucher au CSS ni aux classes de la page ;
- rien hors de l'écran, ni si `prefers-reduced-motion: reduce`, ni au retour à
  l'original ;
- positions lues avant les changements : une seule mise en page par lot ;
- fichier 100 % ASCII (`WebString::FromAscii`).
"""

JS = 'components/translate/core/browser/resources/helium_translate.js'

NEW_FILES = {}

EDITS = [
    (
        JS,
        '  // Requeues a failed batch, dropping segments that failed too often.\n',
        '  // Bluelium: the elements on screen whose text |pieces| is about to\n'
        '  // change, without those inside another one.\n'
        '  function elementsToFade(pieces) {\n'
        '    if (window.matchMedia(\'(prefers-reduced-motion: reduce)\').matches) {\n'
        '      return [];\n'
        '    }\n\n'
        '    const elements = new Set();\n'
        '    for (const {segment} of pieces) {\n'
        '      const element = segment.attribute ? null : elementOf(segment);\n'
        '      if (element && !segment.dropped && element !== document.body &&\n'
        '          !elements.has(element) && isOnScreen(element)) {\n'
        '        elements.add(element);\n'
        '      }\n'
        '    }\n\n'
        '    return [...elements].filter(element => {\n'
        '      let parent = parentOf(element);\n'
        '      while (parent && !elements.has(parent)) {\n'
        '        parent = parentOf(parent);\n'
        '      }\n\n'
        '      return !parent;\n'
        '    });\n'
        '  }\n\n'
        '  // One short fade for the whole screen.\n'
        '  function fadeIn(elements) {\n'
        '    for (const element of elements) {\n'
        '      element.animate(\n'
        '          [{opacity: 0.35}, {}], {duration: 180, easing: \'ease-out\'});\n'
        '    }\n'
        '  }\n\n'
        '  // Requeues a failed batch, dropping segments that failed too often.\n',
    ),
    (
        JS,
        '      for (let i = 0; i < pieces.length; ++i) {\n',
        '      const fading = elementsToFade(pieces);\n'
        '      for (let i = 0; i < pieces.length; ++i) {\n',
    ),
    (
        JS,
        '      if (observer) {\n'
        '        // Our own writes are ignored through |translated|, but the page may\n',
        '      fadeIn(fading);\n'
        '      if (observer) {\n'
        '        // Our own writes are ignored through |translated|, but the page may\n',
    ),
]
