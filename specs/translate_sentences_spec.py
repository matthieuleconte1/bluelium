r"""Bluelium : traduction par phrases entières dans helium_translate.js.

Le script de Helium envoie chaque nœud de texte seul : dans « The <a>island</a>
is a <b>tidal</b> one », chaque lien et chaque mot en gras est traduit hors de
sa phrase. Pour un moteur qui sait traiter des phrases balisées
(`TranslationBatchLimits::whole_sentences`, posé par translate_bergamot_spec),
le script fait comme Firefox :
- les textes et éléments en ligne qui se suivent dans un bloc forment un
  groupe, envoyé en un seul segment de plusieurs morceaux ;
- le code, les images et les appels de note ne sont pas traduits, mais gardent
  leur place dans la phrase ;
- la réponse dit dans quel ordre viennent les morceaux : les liens sont
  déplacés dans leur bloc si la langue change l'ordre des mots ;
- un mot marqué d'une autre langue (`lang`) reste tel quel ;
- « Afficher l'original » remet les textes et l'ordre de départ.
Les moteurs en ligne (DeepL, LibreTranslate) gardent le découpage de Helium.

Dans tous les cas, l'écran visible part en premier, avant ses alentours.
Le fichier reste en ASCII (`WebString::FromAscii`).
"""

JS = 'components/translate/core/browser/resources/helium_translate.js'
PROVIDER_H = 'components/translate/core/browser/translation_provider.h'
MANAGER = 'components/translate/core/browser/translate_manager.cc'

# Fichier neuf de Helium : à la reprise d'un build, il est refait depuis la
# copie de Helium avec les éditions de la série (build-windows.py refresh).
FICHIERS_HELIUM = [JS, PROVIDER_H]

GROUPES = r'''
  // Bluelium: whole sentences ------------------------------------------------
  // Inline siblings are translated together, as one segment with a run per
  // text node. A unit is a top-level child of the block: a text node, or an
  // inline or opaque element that moves as a whole.

  const WHOLE_SENTENCES = !!batchLimits.wholeSentences;
  const MAX_GROUP_CHARS = Math.min(4000, MAX_CHARS_PER_REQUEST);
  const INVISIBLE_TAGS = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE']);
  const SENTENCE_END = /[.!?\u2026\u3002]["'\u201d\u2019)\]]*\s*$/;
  // Moving these reloads or resets them.
  const PINNED = 'iframe, video, audio, object, embed, canvas, input, select, ' +
      'textarea';

  // Text node -> its Segment, queued or applied.
  let segmentOf = new WeakMap();
  // Element -> how it takes part in its block, for one collection.
  let kinds = new Map();

  function kindOf(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      return 'text';
    }

    if (node.nodeType !== Node.ELEMENT_NODE) {
      return 'ignored';
    }

    let kind = kinds.get(node);
    if (!kind) {
      kind = computeKind(node);
      kinds.set(node, kind);
    }

    return kind;
  }

  function computeKind(element) {
    const tag = element.tagName.toUpperCase();
    if (INVISIBLE_TAGS.has(tag)) {
      return 'ignored';
    }

    if (tag === 'BR') {
      return 'block';
    }

    const style = getComputedStyle(element);
    const display = style.display;
    if (display === 'none') {
      return 'ignored';
    }

    if (style.position === 'absolute' || style.position === 'fixed' ||
        style.float !== 'none') {
      return 'opaque';
    }

    if (!display.startsWith('inline') && !display.startsWith('ruby') &&
        display !== 'contents') {
      return 'block';
    }

    if (isSkippedElement(element) || element.shadowRoot ||
        !hasTranslatableText(element) ||
        explicitTranslate(element) === false ||
        (display.startsWith('inline-') && display !== 'inline')) {
      return 'opaque';
    }

    let hasText = false;
    for (let child = element.firstChild; child; child = child.nextSibling) {
      const kind = kindOf(child);
      if (kind === 'block') {
        return 'block';
      }

      hasText = hasText || kind === 'inline' ||
          (kind === 'text' && !!child.nodeValue.trim());
    }

    if (isNoteMark(element) || hasForeignLang(element) ||
        (!hasText && (element.firstElementChild || !element.firstChild))) {
      return 'opaque';
    }

    return 'inline';
  }

  // A word marked as being in another language, like a name or its
  // pronunciation, stays as it is.
  function hasForeignLang(element) {
    const base = lang => lang.toLowerCase().split(/[-_]/)[0];
    const lang = element.getAttribute('lang');
    return !!lang && !!sourceLang && base(lang) !== base(sourceLang);
  }

  // Footnote marks like [1] or [a] aren't part of the sentence.
  function isNoteMark(element) {
    if (element.tagName !== 'SUP') {
      return false;
    }

    const text = element.textContent.trim();
    return !HAS_LETTER.test(text) || (text.length < 12 && /^\[.*\]$/.test(text));
  }

  function pushRuns(node, unit, runs) {
    const kind = kindOf(node);
    if (kind === 'text') {
      if (node.nodeValue) {
        runs.push({node, unit, text: node.nodeValue, translate: true});
      }
    } else if (kind === 'opaque') {
      const isCode =
          /^(CODE|KBD|SAMP)$/i.test(node.tagName) || hasForeignLang(node);
      runs.push({
        node: null,
        unit,
        text: isCode ? node.textContent.trim().slice(0, 60) : '',
        translate: false,
      });
    } else if (kind === 'inline') {
      for (let child = node.firstChild; child; child = child.nextSibling) {
        pushRuns(child, unit, runs);
      }
    }
  }

  // Cuts units that are too long for one segment at the end of a sentence.
  function splitUnits(units) {
    const groups = [];
    let group = [];
    let length = 0;
    let cut = 0;
    for (const unit of units) {
      const size = unit.textContent.length;
      if (group.length && length + size > MAX_GROUP_CHARS) {
        const end = cut || group.length;
        groups.push(group.slice(0, end));
        group = group.slice(end);
        length = group.reduce((sum, node) => sum + node.textContent.length, 0);
        cut = 0;
      }

      group.push(unit);
      length += size;
      if (unit.nodeType === Node.TEXT_NODE &&
          SENTENCE_END.test(unit.nodeValue)) {
        cut = group.length;
      }
    }

    groups.push(group);
    return groups;
  }

  // Whether |segment| is queued with, or shows, what its nodes hold now.
  function isCurrent(segment) {
    if (segment.applied) {
      return segment.applied.records.every(
          r => r.node.nodeValue === r.value && r.node.parentNode === r.parent);
    }

    if (queued.has(segment.key)) {
      return segment.connected() && segment.get() === segment.original;
    }

    return segment.done !== undefined && segment.get() === segment.done;
  }

  // Queues the units of one group, unless all their text is already queued or
  // translated together.
  function queueUnits(units, parent) {
    const texts = [];
    for (const unit of units) {
      const runs = [];
      pushRuns(unit, unit, runs);
      for (const run of runs) {
        if (run.node) {
          texts.push(run.node);
        }
      }
    }

    const known = new Set(texts.map(node => segmentOf.get(node)));
    const isKnown = texts.every(
        node => segmentOf.has(node) || !HAS_LETTER.test(node.nodeValue));
    known.delete(undefined);
    if (isKnown && [...known].every(isCurrent)) {
      return;
    }

    if (known.size) {
      let reordered = false;
      for (const segment of known) {
        dropSegment(segment);
        reordered = undoSegment(segment) || reordered;
      }

      if (reordered) {
        // The units are back in their original order.
        const all = new Set(units);
        units = [...parent.childNodes].filter(node => all.has(node));
      }
    }

    units = units.filter(unit => unit.parentNode === parent);
    for (const group of splitUnits(units)) {
      queueGroup(group, parent);
    }
  }

  function queueGroup(units, parent) {
    // Whitespace and unsent elements around the sentence aren't part of it.
    const isEdge = unit => kindOf(unit) === 'opaque' ||
        (unit.nodeType === Node.TEXT_NODE && !unit.nodeValue.trim());
    while (units.length && isEdge(units[0])) {
      units.shift();
    }

    while (units.length && isEdge(units[units.length - 1])) {
      units.pop();
    }

    const runs = [];
    for (const unit of units) {
      pushRuns(unit, unit, runs);
    }

    const texts = runs.filter(run => run.translate);
    const length = runs.reduce((sum, run) => sum + run.text.length, 0);
    if (!texts.some(run => HAS_LETTER.test(run.text))) {
      return;
    }

    if (runs.length === 1 || length > MAX_CHARS_PER_REQUEST) {
      for (const run of texts) {
        queueTextNode(run.node);
      }

      return;
    }

    const get = () => texts.map(run => run.node.nodeValue).join('\0');
    const segment = {
      key: {group: true},
      host: parent.host || parent,
      opaque: new Set(units.filter(unit => kindOf(unit) === 'opaque')),
      element: parent.localName || '',
      attribute: '',
      runs,
      units,
      parent,
      get,
      original: get(),
      core: texts.map(run => run.text).join(''),
      pieces: ['x'.repeat(length)],
      results: [null],
      remaining: 1,
      retries: 0,
      dropped: false,
      applied: null,
      connected: () => parent.isConnected &&
          units.every(unit => unit.parentNode === parent),
      eligible: () => translateState(parent.host || parent) === true,
      requeue: () => collectAgain(parent),
    };
    for (const node of texts.map(run => run.node).concat(units)) {
      segmentOf.set(node, segment);
    }

    queueSegment(segment);
  }

  function collectAgain(parent) {
    if (parent.isConnected) {
      kinds = new Map();
      collect(parent);
    }
  }

  // Collects the text of |parent|. With |only|, blocks that don't lead to that
  // node are left alone, as nothing changed in them.
  function collectBlocks(parent, parentTranslates, only) {
    const stack = [[parent, parentTranslates]];
    while (stack.length) {
      const [container, translates] = stack.pop();
      const later = [];
      let units = [];
      const flush = () => {
        if (units.length && translates) {
          queueUnits(units, container);
        }

        units = [];
      };

      // Line breaks count here, so text nodes are kept apart.
      const isPre = hasLineBreaks(container);
      for (let child = container.firstChild; child;) {
        const next = child.nextSibling;
        const kind = kindOf(child);
        if (isPre && kind === 'text') {
          if (translates) {
            queueTextNode(child);
          }
        } else if (isPre && kind === 'inline') {
          later.push([child, explicitTranslate(child) ?? translates]);
        } else if (kind === 'text' || kind === 'inline' || kind === 'opaque') {
          units.push(child);
        } else if (kind === 'block') {
          flush();
        }

        if (child.nodeType === Node.ELEMENT_NODE &&
            (!only || only.contains(child) || child.contains(only))) {
          later.push(...visitElement(child, translates));
        }

        child = next;
      }

      flush();
      stack.push(...later.reverse());
    }
  }

  function hasLineBreaks(container) {
    return container.nodeType === Node.ELEMENT_NODE &&
        /^(pre|break)/.test(getComputedStyle(container).whiteSpace) &&
        container.textContent.trim().includes('\n');
  }

  // Queues the attributes in |element|, and returns the [container, state] of
  // the text in it that isn't part of the surrounding sentence.
  function visitElement(element, parentTranslates) {
    if (isSkippedElement(element) || isNoteMark(element)) {
      return [];
    }

    const explicit = explicitTranslate(element);
    const translates = explicit === null ? parentTranslates : explicit;
    if (translates) {
      queueAttributes(element);
    }

    if (!hasTranslatableText(element)) {
      return [];
    }

    const containers = [];
    if (element.shadowRoot) {
      // Observers don't see into shadow trees from the document.
      if (observer) {
        observer.observe(element.shadowRoot, OBSERVER_OPTIONS);
      }

      containers.push([element.shadowRoot, translates]);
    }

    if (kindOf(element) === 'opaque' && hasForeignLang(element)) {
      return containers;
    }

    if (kindOf(element) !== 'inline') {
      containers.push([element, translates]);
      return containers;
    }

    for (const child of element.children) {
      containers.push(...visitElement(child, translates));
    }

    return containers;
  }

  // Like collect(), for whole sentences. |root| can be in the middle of one.
  function collectSentences(root) {
    const known = segmentOf.get(root);
    if (!root.isConnected || (known && isCurrent(known))) {
      // Often one of our own changes.
      return;
    }

    let container = root;
    let only = null;
    while (['text', 'inline'].includes(kindOf(container)) &&
           container.parentNode) {
      only = root;
      container = container.parentNode;
    }

    const element = container.host || container;
    const state = element.nodeType === Node.ELEMENT_NODE ?
        translateState(element) :
        null;
    if (state === null) {
      return;
    }

    if (!only && container.nodeType === Node.ELEMENT_NODE && state) {
      queueAttributes(container);
    }

    collectBlocks(container, state, only);
  }

  // Line breaks in the page source would cut sentences for the engine.
  function textOf(segment, index) {
    const text = segment.pieces[index];
    return WHOLE_SENTENCES && !segment.attribute && segment.key.parentNode &&
            !hasLineBreaks(segment.key.parentNode) ?
        text.replace(/\s+/g, ' ') :
        text;
  }

  // A number that changes in a sentence doesn't need a new translation.
  function updateNumber({segment, value}) {
    const applied = segment.group && segment.group.applied;
    const record = applied &&
        applied.records.find(record => record.node === segment.key);
    if (!record || HAS_LETTER.test(value) || HAS_LETTER.test(record.original) ||
        !record.original.trim() || HAS_LETTER.test(segment.key.nodeValue)) {
      return false;
    }

    if (segment.key.nodeValue !== value) {
      record.original = record.value = segment.key.nodeValue;
      translated.get(segment.key).value = record.value;
    }

    return true;
  }

  function withSpacesOf(original, text) {
    if (!text.trim()) {
      return original;
    }

    return /^\s*/.exec(original)[0] + text.trim() + /\s*$/.exec(original)[0];
  }

  // Swaps |from| for |to|, two orders of the same children of |parent|. Text
  // nodes and comments between them stay where they are.
  function permute(parent, from, to) {
    const slots = from.map(node => {
      const slot = document.createTextNode('');
      parent.insertBefore(slot, node);
      return slot;
    });
    to.forEach((node, i) => {
      if (slots[i].nextSibling !== node) {
        parent.insertBefore(node, slots[i]);
      }

      slots[i].remove();
    });
  }

  function hasWords(text, words) {
    const at = text.toLowerCase().indexOf(words.toLowerCase());
    return at >= 0 && !HAS_LETTER.test(text[at - 1] || '') &&
        !HAS_LETTER.test(text[at + words.length] || '');
  }

  // Turns the ordered pieces of a translation into the order of the element
  // units, the text around them (one more than units) and the text of runs.
  function arrange(segment, fragments, fallbacks) {
    const elements =
        segment.units.filter(unit => unit.nodeType === Node.ELEMENT_NODE);
    // Consecutive fragments of one element go together.
    const parts = [];
    let space = '';
    for (const [index, text] of fragments) {
      const run = segment.runs[index];
      const last = parts[parts.length - 1];
      if (!run || run.unit.nodeType === Node.TEXT_NODE) {
        if (!run && !text.trim()) {
          space += text;
          continue;
        }

        if (last && !last.unit) {
          last.text += space + text;
        } else {
          parts.push({unit: null, text: space + text});
        }
      } else if (last && last.unit === run.unit) {
        last.pieces.push([index, space + text]);
      } else {
        if (space) {
          if (last && !last.unit) {
            last.text += space;
          } else {
            parts.push({unit: null, text: space});
          }
        }

        parts.push({unit: run.unit, pieces: [[index, text]]});
      }

      space = '';
    }

    // An element can only be in one place: the longest part keeps it.
    const best = new Map();
    const size = part =>
        part.pieces.reduce((sum, piece) => sum + piece[1].trim().length, 0);
    for (const part of parts) {
      const other = part.unit && best.get(part.unit);
      if (part.unit && (!other || size(part) > size(other))) {
        best.set(part.unit, part);
      }
    }

    const order = [];
    const gaps = [''];
    const texts = new Map();
    for (const part of parts) {
      if (part.unit && best.get(part.unit) === part) {
        order.push(part.unit);
        gaps.push('');
        for (const [index, text] of part.pieces) {
          texts.set(index, (texts.get(index) || '') + text);
        }
      } else {
        gaps[gaps.length - 1] += part.unit ?
            part.pieces.map(piece => piece[1]).join('') :
            part.text;
      }
    }

    // An element whose words are all gone keeps its place and its own
    // translation.
    elements.forEach((unit, i) => {
      if (order.includes(unit) &&
          (segment.opaque.has(unit) || size(best.get(unit)) > 0)) {
        return;
      }

      segment.runs.forEach((run, index) => {
        if (run.unit !== unit || !run.translate || !run.text.trim()) {
          return;
        }

        const text = withSpacesOf(run.text, fallbacks[index] || '');
        const words = text.replace(/^\P{L}+|\P{L}+$/gu, '') || text.trim();
        const isNextToIt = [-3, -2, -1, 1, 2, 3].some(
            step => hasWords(texts.get(index + step) || '', words));
        texts.set(index, isNextToIt ? '' : text);
      });
      const empty = order.indexOf(unit);
      if (empty >= 0) {
        order.splice(empty, 1);
        gaps.splice(empty, 2, gaps[empty] + gaps[empty + 1]);
      }

      if (!order.includes(unit)) {
        // Its words may be in the text next to it.
        const own = segment.runs.flatMap(
            (run, index) => run.unit === unit && run.translate ?
                [(texts.get(index) || '').trim()] :
                []);
        const words = own.length === 1 && own[0].length > 2 ? own[0] : null;
        const gap = words ? gaps.findIndex(text => text.includes(words)) : -1;
        if (gap >= 0) {
          const text = gaps[gap];
          const start = text.indexOf(words);
          order.splice(gap, 0, unit);
          gaps.splice(
              gap, 1, text.slice(0, start), text.slice(start + words.length));
          texts.set(segment.runs.findIndex(
                        run => run.unit === unit && run.translate),
                    words);
          return;
        }

        const at = i ? order.indexOf(elements[i - 1]) + 1 : 0;
        order.splice(at, 0, unit);
        gaps.splice(at, 0, at && !segment.opaque.has(unit) ? ' ' : '');
      }
    });
    return {elements, order, gaps, texts};
  }

  function applyGroup(segment) {
    const result = segment.results[0];
    const {runs, units, parent} = segment;
    const records = [];
    const created = [];
    const write = (node, value) => {
      records.push(
          {node, parent: node.parentNode, original: node.nodeValue, value});
      if (node.nodeValue !== value) {
        node.nodeValue = value;
      }
    };

    let moved = null;
    if (result.length !== runs.length + 1) {
      // Translated run by run.
      runs.forEach((run, i) => {
        if (run.translate) {
          write(run.node, withSpacesOf(run.text, result[i] || ''));
        }
      });
    } else {
      const {elements, order, gaps, texts} =
          arrange(segment, JSON.parse(result[runs.length]), result);
      let slots = elements;
      if (order.some((unit, i) => unit !== elements[i])) {
        const isPinned = elements.some(
            unit => unit.matches(PINNED) || unit.querySelector(PINNED) ||
                unit.contains(document.activeElement));
        if (isPinned) {
          // Better a clumsy sentence than a video that starts over.
          order.splice(0, order.length, ...elements);
        } else {
          permute(parent, elements, order);
          moved = {from: elements, to: order};
        }
      }

      slots = order;
      runs.forEach((run, i) => {
        if (run.node && run.unit.nodeType === Node.ELEMENT_NODE) {
          write(run.node, texts.get(i) || '');
        }
      });

      // The text between two elements goes to a text node that is there.
      const between = slots.map(() => []).concat([[]]);
      let slot = 0;
      const members = new Set(units);
      for (const child of parent.childNodes) {
        if (child === slots[slot]) {
          ++slot;
        } else if (child.nodeType === Node.TEXT_NODE && members.has(child)) {
          between[slot].push(child);
        }
      }

      between.forEach((nodes, i) => {
        if (nodes.length) {
          const first = /^\s*/.exec(nodes[0].nodeValue)[0];
          const last = /\s*$/.exec(nodes[nodes.length - 1].nodeValue)[0];
          let text = gaps[i];
          // The sentence keeps the space it had around it.
          if (i === 0 && nodes[0] === units[0]) {
            text = first + text.trimStart();
          }

          if (i === slots.length &&
              nodes[nodes.length - 1] === units[units.length - 1]) {
            text = text.trimEnd() + last;
          }

          nodes.forEach((node, j) => write(node, j ? '' : text));
        } else if (gaps[i]) {
          const node = document.createTextNode(gaps[i]);
          parent.insertBefore(
              node, i < slots.length ? slots[i] : slots[i - 1].nextSibling);
          created.push({node, value: gaps[i]});
          segmentOf.set(node, segment);
        }
      });
    }

    segment.applied = {records, created, moved};
    for (const record of records) {
      translated.set(record.node, {
        segment: {
          key: record.node,
          group: segment,
          connected: () => record.node.isConnected,
        },
        value: record.value,
      });
    }
  }

  // Puts back the text and order of |segment|, except what the page changed.
  // Returns whether elements moved.
  function undoSegment(segment) {
    if (!segment.runs) {
      const entry = translated.get(segment.key);
      if (entry) {
        restoreOriginal(entry);
        translated.delete(segment.key);
      }

      segmentOf.delete(segment.key);
      return false;
    }

    const applied = segment.applied;
    segment.applied = null;
    for (const run of segment.runs) {
      if (run.node && segmentOf.get(run.node) === segment) {
        segmentOf.delete(run.node);
      }
    }

    if (!applied) {
      return false;
    }

    for (const {node, value, original} of applied.records) {
      translated.delete(node);
      if (node.nodeValue === value) {
        node.nodeValue = original;
      }
    }

    for (const {node, value} of applied.created) {
      if (node.nodeValue === value) {
        node.remove();
      }
    }

    const moved = applied.moved;
    if (!moved ||
        !moved.to.every(node => node.parentNode === segment.parent)) {
      return false;
    }

    permute(segment.parent, moved.to, moved.from);
    return true;
  }
'''

EDITS = [
    # --- Réglage du fournisseur --------------------------------------------
    (PROVIDER_H,
     '  size_t max_characters = 5000;\n};\n',
     '  size_t max_characters = 5000;\n'
     '  // Bluelium: the provider translates segments of several runs as one\n'
     '  // sentence, so the page script sends whole sentences.\n'
     '  bool whole_sentences = false;\n};\n'),
    (MANAGER,
     '      "var batchLimits = {maxSegments: %zu, maxCharacters: %zu};\\n",\n'
     '      limits.max_segments, limits.max_characters);\n',
     '      "var batchLimits = {maxSegments: %zu, maxCharacters: %zu, "\n'
     '      "wholeSentences: %s};\\n",\n'
     '      limits.max_segments, limits.max_characters,\n'
     '      limits.whole_sentences ? "true" : "false");\n'),
    # --- Groupes ------------------------------------------------------------
    (JS,
     '  // The last |granularity| boundary in |text| at or before |limit|, or 0.\n',
     GROUPES.lstrip('\n') + '\n'
     '  // The last |granularity| boundary in |text| at or before |limit|, or 0.\n'),
    (JS,
     '  function elementOf(segment) {\n',
     '  function elementOf(segment) {\n'
     '    if (segment.runs) {\n'
     '      return segment.host;\n'
     '    }\n\n'),
    (JS,
     '    const parent = parentOf(node);\n'
     '    queueSegment(new Segment(\n'
     '        node, parent ? parent.localName : \'\', \'\', () => node.nodeValue,\n',
     '    const parent = parentOf(node);\n'
     '    if (queued.has(node)) {\n'
     '      return;\n'
     '    }\n\n'
     '    const segment = new Segment(\n'
     '        node, parent ? parent.localName : \'\', \'\', () => node.nodeValue,\n'),
    (JS,
     '          if (node.isConnected) {\n'
     '            collect(node);\n'
     '          }\n'
     '        }));\n'
     '  }\n',
     '          if (node.isConnected) {\n'
     '            collect(node);\n'
     '          }\n'
     '        });\n'
     '    segmentOf.set(node, segment);\n'
     '    queueSegment(segment);\n'
     '  }\n'),
    (JS,
     '    if (!COLLECTED_NODE_TYPES.has(root.nodeType)) {\n'
     '      return;\n'
     '    }\n',
     '    if (!COLLECTED_NODE_TYPES.has(root.nodeType)) {\n'
     '      return;\n'
     '    }\n\n'
     '    if (WHOLE_SENTENCES) {\n'
     '      collectSentences(root);\n'
     '      return;\n'
     '    }\n'),
    # --- Remise à l'original --------------------------------------------------
    (JS,
     '  function restoreOriginal(entry) {\n'
     '    const segment = entry.segment;\n',
     '  function restoreOriginal(entry) {\n'
     '    const segment = entry.segment;\n'
     '    if (segment.group) {\n'
     '      undoSegment(segment.group);\n'
     '      return;\n'
     '    }\n\n'),
    (JS,
     '        restoreOriginal(entry);\n'
     '        translated.delete(key);\n'
     '      }\n'
     '    }\n'
     '  }\n\n'
     '  function startObserving() {\n',
     '        restoreOriginal(entry);\n'
     '        translated.delete(key);\n'
     '        if (entry.segment.group) {\n'
     '          // The rest of the sentence can still be on the page.\n'
     '          collectAgain(entry.segment.group.parent);\n'
     '        }\n'
     '      }\n'
     '    }\n'
     '  }\n\n'
     '  function startObserving() {\n'),
    (JS,
     '    queued = new Set();\n'
     '    inFlight = null;\n'
     '    finished = false;\n',
     '    queued = new Set();\n'
     '    segmentOf = new WeakMap();\n'
     '    inFlight = null;\n'
     '    finished = false;\n'),
    # La page a changé un texte traduit : toute sa phrase est à refaire.
    (JS,
     '        const entry = translated.get(record.target);\n'
     '        if (entry && record.target.nodeValue !== entry.value) {\n',
     '        const entry = translated.get(record.target);\n'
     '        if (entry && updateNumber(entry)) {\n'
     '          continue;\n'
     '        }\n\n'
     '        if (entry && !entry.segment.group &&\n'
     '            record.target.nodeValue !== entry.value) {\n'),
    # --- Application ----------------------------------------------------------
    (JS,
     '    const text = segment.pieces\n',
     '    if (segment.runs) {\n'
     '      if (segment.connected()) {\n'
     '        applyGroup(segment);\n'
     '      } else {\n'
     '        segment.requeue();\n'
     '      }\n\n'
     '      return;\n'
     '    }\n\n'
     '    const text = segment.pieces\n'),
    (JS,
     '    const value = segment.leading + text + segment.trailing;\n',
     '    const value = segment.leading + text + segment.trailing;\n'
     '    segment.done = value;\n'),
    (JS,
     '  function handleMutations(records) {\n',
     '  function handleMutations(records) {\n'
     '    kinds = new Map();\n'),
    (JS,
     '        if (!segment.connected()) {\n'
     '          dropSegment(segment);\n',
     '        if (!segment.connected()) {\n'
     '          dropSegment(segment);\n'
     '          if (segment.runs) {\n'
     '            segment.requeue();\n'
     '          }\n\n'),
    # --- Écran visible d'abord --------------------------------------------------
    (JS,
     '      const near = [];\n'
     '      const rest = [];\n'
     '      for (const piece of pending) {\n'
     '        const element = elementOf(piece.segment);\n'
     '        (element && isNearViewport(element) ? near : rest).push(piece);\n'
     '      }\n\n'
     '      pending = near.concat(rest);\n',
     '      // What is on screen goes on its own, so that it changes at once.\n'
     '      const visible = [];\n'
     '      const near = [];\n'
     '      const rest = [];\n'
     '      for (const piece of pending) {\n'
     '        const element = elementOf(piece.segment);\n'
     '        (!element || !isNearViewport(element) ? rest :\n'
     '             isShownNow(piece.segment, element) ? visible :\n'
     '                                                  near)\n'
     '            .push(piece);\n'
     '      }\n\n'
     '      pending = visible.concat(near, rest);\n'),
    (JS,
     '        if (pieces.length && length + text.length > MAX_CHARS_PER_REQUEST) {\n'
     '          break;\n'
     '        }\n',
     '        if (pieces.length &&\n'
     '            (length + text.length > MAX_CHARS_PER_REQUEST ||\n'
     '             pending.length === near.length + rest.length)) {\n'
     '          break;\n'
     '        }\n'),
    (JS,
     '  function watchVisibility(element) {\n',
     '  function isShownNow(segment, element) {\n'
     '    return isOnScreen(element) &&\n'
     '        [\'\', \'placeholder\', \'value\'].includes(segment.attribute);\n'
     '  }\n\n'
     '  function isOnScreen(element) {\n'
     '    const rect = element.getBoundingClientRect();\n'
     '    return rect.bottom > 0 && rect.top < window.innerHeight &&\n'
     '        rect.right > 0 && rect.left < window.innerWidth;\n'
     '  }\n\n'
     '  function watchVisibility(element) {\n'),
    # --- Échange avec le navigateur ----------------------------------------------
    (JS,
     '          runs: [{text: segment.pieces[piece.index], translate: true}],\n',
     '          runs: segment.runs ?\n'
     '              segment.runs.map(\n'
     '                  ({text, translate}) => ({text, translate})) :\n'
     '              [{text: textOf(segment, piece.index), translate: true}],\n'),
    (JS,
     '      // Each piece is sent as a segment with a single run.\n'
     '      const isWellFormed = Array.isArray(translations) &&\n'
     '          translations.length === pieces.length &&\n'
     '          translations.every(runs => Array.isArray(runs) && runs.length === 1);\n',
     '      // A sentence can come with one more string: its runs in the order of\n'
     '      // the translation (see specs/bergamot/moteur.js in Bluelium).\n'
     '      const isWellFormed = Array.isArray(translations) &&\n'
     '          translations.length === pieces.length &&\n'
     '          translations.every((runs, i) => {\n'
     '            const sent = pieces[i].segment.runs;\n'
     '            return Array.isArray(runs) &&\n'
     '                (runs.length === (sent ? sent.length : 1) ||\n'
     '                 (!!sent && runs.length === sent.length + 1));\n'
     '          });\n'),
    (JS,
     "        const translation = translations[i][0];\n",
     "        if (segment.runs) {\n"
     "          segment.results[0] = translations[i];\n"
     "          segment.remaining = 0;\n"
     "          applySegment(segment);\n"
     "          continue;\n"
     "        }\n\n"
     "        const translation = translations[i][0];\n"),
]

REPRISE = [e for e in EDITS if e[0] == MANAGER]
