"""Bluelium : animation discrète des passages traduits dans helium_translate.js.

Lorsqu'un segment de texte traduit est appliqué sur la page (`applySegment`),
son élément parent reçoit un léger surlignage (teinte d'accent de la page ou
bleu Bluelium `#3b82f6`) qui s'estompe en 900 ms avec un court fondu du texte
(opacité 0,4 -> 1).

Respecte strictement :
- Web Animations API uniquement (`element.animate`), sans toucher au CSS ni aux
  classes de la page ;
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
        '  function blendColor(base, tint, alpha) {\n'
        '    const r = Math.round(tint[0] * alpha + base[0] * (1 - alpha));\n'
        '    const g = Math.round(tint[1] * alpha + base[1] * (1 - alpha));\n'
        '    const b = Math.round(tint[2] * alpha + base[2] * (1 - alpha));\n'
        '    return \'rgb(\' + r + \', \' + g + \', \' + b + \')\';\n'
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
        '        tag === \'OPTION\') {\n'
        '      return;\n'
        '    }\n'
        '    animatedElements.add(element);\n'
        '    try {\n'
        '      const tint = getHighlightRgb();\n'
        '      const baseStyle = getComputedStyle(element).backgroundColor;\n'
        '      const baseAlphaMatch =\n'
        '          /^rgba\\(\\s*\\d+\\s*,\\s*\\d+\\s*,\\s*\\d+\\s*,\\s*([0-9.]+)\\s*\\)$/i\n'
        '              .exec(baseStyle);\n'
        '      const isTransparent = !baseStyle || baseStyle === \'transparent\' ||\n'
        '          (baseAlphaMatch && Number(baseAlphaMatch[1]) === 0);\n'
        '      let startBg = \'rgba(\' + tint[0] + \', \' + tint[1] + \', \' +\n'
        '          tint[2] + \', 0.22)\';\n'
        '      let endBg = \'rgba(\' + tint[0] + \', \' + tint[1] + \', \' +\n'
        '          tint[2] + \', 0)\';\n'
        '      if (!isTransparent) {\n'
        '        const baseRgb = parseRgbColor(baseStyle);\n'
        '        if (baseRgb) {\n'
        '          startBg = blendColor(baseRgb, tint, 0.22);\n'
        '          endBg = baseStyle;\n'
        '        }\n'
        '      }\n'
        '      element.animate([\n'
        '        {opacity: 0.4, backgroundColor: startBg, offset: 0},\n'
        '        {opacity: 1, backgroundColor: startBg, offset: 0.22},\n'
        '        {opacity: 1, backgroundColor: endBg, offset: 1},\n'
        '      ], {\n'
        '        duration: 900,\n'
        '        easing: \'cubic-bezier(0.22, 1, 0.36, 1)\',\n'
        '      });\n'
        '    } catch (_) {\n'
        '      // Never let a highlight animation interfere with translation.\n'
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
