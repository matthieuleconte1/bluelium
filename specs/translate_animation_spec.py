"""Bluelium : balayage des passages traduits dans helium_translate.js.

Lorsqu'un segment de texte traduit est appliqué sur la page (`applySegment`),
son élément parent se révèle de gauche à droite en sortant du flou, avec un
halo dans la teinte d'accent de la page (sinon le bleu Bluelium `#3b82f6`) qui
s'éteint en 820 ms. Le balayage passe par un masque en dégradé animé
(`mask-position`) et un flou `blur(5px) -> 0`. Un élément plus haut que deux
écrans n'a qu'un fondu d'opacité (flou trop coûteux).

Respecte strictement :
- Web Animations API uniquement (`element.animate`), sans toucher au CSS ni aux
  classes de la page ; rien ne reste une fois l'animation finie ;
- un élément n'est animé qu'une fois par session de traduction (`WeakSet`) ;
- aucune animation si `prefers-reduced-motion: reduce` ;
- aucune animation lors du retour à l'original (`restoreOriginal`) ;
- fichier `helium_translate.js` 100 % ASCII (`WebString::FromAscii`).
"""

JS = 'components/translate/core/browser/resources/helium_translate.js'

NEW_FILES = {}

EDITS = [
    (
        JS,
        '  // Whether elements with queued text are within a viewport height of it.\n'
        '  let nearViewport = new WeakMap();\n'
        '  let visibilityObserver = null;\n',
        '  // Whether elements with queued text are within a viewport height of it.\n'
        '  let nearViewport = new WeakMap();\n'
        '  let visibilityObserver = null;\n'
        '  // Elements already highlighted during the current translation session.\n'
        '  let animatedElements = new WeakSet();\n'
        '  let highlightRgb = null;\n\n'
        '  function parseRgbColor(value) {\n'
        '    if (!value || typeof value !== \'string\') {\n'
        '      return null;\n'
        '    }\n'
        '    const trimmed = value.trim();\n'
        '    const hex = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(trimmed);\n'
        '    if (hex) {\n'
        '      const raw = hex[1];\n'
        '      if (raw.length === 3) {\n'
        '        return [\n'
        '          parseInt(raw[0] + raw[0], 16),\n'
        '          parseInt(raw[1] + raw[1], 16),\n'
        '          parseInt(raw[2] + raw[2], 16),\n'
        '        ];\n'
        '      }\n'
        '      return [\n'
        '        parseInt(raw.slice(0, 2), 16),\n'
        '        parseInt(raw.slice(2, 4), 16),\n'
        '        parseInt(raw.slice(4, 6), 16),\n'
        '      ];\n'
        '    }\n'
        '    const rgb = /^rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/i.exec(trimmed);\n'
        '    if (rgb) {\n'
        '      return [Number(rgb[1]), Number(rgb[2]), Number(rgb[3])];\n'
        '    }\n'
        '    return null;\n'
        '  }\n\n'
        '  function isUsefulAccent(rgb) {\n'
        '    if (!rgb) {\n'
        '      return false;\n'
        '    }\n'
        '    const max = Math.max(rgb[0], rgb[1], rgb[2]);\n'
        '    const min = Math.min(rgb[0], rgb[1], rgb[2]);\n'
        '    return max - min >= 28;\n'
        '  }\n\n'
        '  function getHighlightRgb() {\n'
        '    if (highlightRgb) {\n'
        '      return highlightRgb;\n'
        '    }\n'
        '    let candidate = null;\n'
        '    try {\n'
        '      const meta = document.querySelector(\'meta[name="theme-color"]\');\n'
        '      if (meta) {\n'
        '        candidate = parseRgbColor(meta.getAttribute(\'content\'));\n'
        '      }\n'
        '      if (!isUsefulAccent(candidate) && document.documentElement) {\n'
        '        candidate = parseRgbColor(\n'
        '            getComputedStyle(document.documentElement).accentColor);\n'
        '      }\n'
        '    } catch (_) {\n'
        '      candidate = null;\n'
        '    }\n'
        '    // Fallback to Bluelium blue (#3b82f6).\n'
        '    highlightRgb = isUsefulAccent(candidate) ? candidate : [59, 130, 246];\n'
        '    return highlightRgb;\n'
        '  }\n\n'
        '  function animateTranslatedSegment(segment) {\n'
        '    if (!(segment.key instanceof Node)) {\n'
        '      return;\n'
        '    }\n'
        '    if (window.matchMedia &&\n'
        '        window.matchMedia(\'(prefers-reduced-motion: reduce)\').matches) {\n'
        '      return;\n'
        '    }\n'
        '    const element = parentOf(segment.key);\n'
        '    if (!element || typeof element.animate !== \'function\' ||\n'
        '        animatedElements.has(element)) {\n'
        '      return;\n'
        '    }\n'
        '    const tag = element.tagName ? element.tagName.toUpperCase() : \'\';\n'
        '    if (tag === \'TITLE\' || tag === \'HEAD\' || tag === \'HTML\' ||\n'
        '        tag === \'BODY\' || tag === \'OPTION\') {\n'
        '      return;\n'
        '    }\n'
        '    animatedElements.add(element);\n'
        '    try {\n'
        '      const tint = getHighlightRgb();\n'
        '      const rgb = tint[0] + \', \' + tint[1] + \', \' + tint[2];\n'
        '      const glow = \'0 0 14px rgba(\' + rgb + \', 0.55)\';\n'
        '      const glowOff = \'0 0 0px rgba(\' + rgb + \', 0)\';\n'
        '      const ease = \'cubic-bezier(0.33, 0, 0.2, 1)\';\n'
        '      const rect = element.getBoundingClientRect();\n'
        '      if (rect.height > window.innerHeight * 2) {\n'
        '        // Too large to blur cheaply: a plain fade.\n'
        '        element.animate([{opacity: 0.4}, {opacity: 1}],\n'
        '                        {duration: 500, easing: ease});\n'
        '        return;\n'
        '      }\n'
        '      // Sweep: a gradient mask slides from right to left, so the\n'
        '      // translated text appears left to right as it comes into focus.\n'
        '      const mask = \'linear-gradient(90deg, #000 33%, \' +\n'
        '          \'rgba(0, 0, 0, 0.25) 46%, transparent 62%)\';\n'
        '      element.animate([\n'
        '        {\n'
        '          maskImage: mask, webkitMaskImage: mask,\n'
        '          maskSize: \'300% 100%\', webkitMaskSize: \'300% 100%\',\n'
        '          maskPosition: \'100% 0\', webkitMaskPosition: \'100% 0\',\n'
        '          filter: \'blur(5px)\', textShadow: glow,\n'
        '        },\n'
        '        {\n'
        '          maskImage: mask, webkitMaskImage: mask,\n'
        '          maskSize: \'300% 100%\', webkitMaskSize: \'300% 100%\',\n'
        '          maskPosition: \'0% 0\', webkitMaskPosition: \'0% 0\',\n'
        '          filter: \'blur(0px)\', textShadow: glowOff,\n'
        '        },\n'
        '      ], {duration: 820, easing: ease});\n'
        '    } catch (_) {\n'
        '      // Never let an animation interfere with translation.\n'
        '    }\n'
        '  }\n',
    ),
    (
        JS,
        '    pollsSincePrune = 0;\n'
        '    translationTime = 0;\n'
        '  }\n',
        '    pollsSincePrune = 0;\n'
        '    translationTime = 0;\n'
        '    animatedElements = new WeakSet();\n'
        '    highlightRgb = null;\n'
        '  }\n',
    ),
    (
        JS,
        '    segment.set(value);\n'
        '    if (!translated.has(segment.key)) {\n'
        '      translated.set(segment.key, {segment: segment, value: value});\n'
        '    }\n',
        '    segment.set(value);\n'
        '    if (!translated.has(segment.key)) {\n'
        '      translated.set(segment.key, {segment: segment, value: value});\n'
        '    }\n'
        '    animateTranslatedSegment(segment);\n',
    ),
]
