r"""Bluelium : le texte traduit passe du flou au net dans helium_translate.js.

- Au défilement, un bloc entre à l'écran flou et devient net en arrivant, déjà
  dans la langue voulue. La zone floue part du bord d'arrivée, grandit avec la
  vitesse et ne dépasse jamais la moitié de l'écran ; à l'arrêt, tout est net
  en un quart de seconde.
- Un bloc pas encore traduit attend un peu dans cette zone (0,9 s au plus),
  puis se montre dans sa langue d'origine.
- Ce qui est à l'écran quand la traduction arrive passe du flou au net d'un
  seul mouvement, de haut en bas.
- Chaque bloc n'est animé qu'une fois par traduction. Rien si
  `prefers-reduced-motion: reduce`, ni au retour à l'original.

Web Animations API uniquement (animations en pause, réglées à chaque image),
sans toucher au CSS ni aux classes de la page. Fichier 100 % ASCII
(`WebString::FromAscii`).
"""

JS = 'components/translate/core/browser/resources/helium_translate.js'

NEW_FILES = {}

FLOU = r'''
  // Bluelium: translated text comes into focus -------------------------------
  // Blocks are blurred while they're about to scroll in ("armed"), and get
  // sharp as they move away from the edge they came from.

  const FOCUS_MS = 260;
  const FIRST_FOCUS_MS = 420;
  const WAIT_FOR_TEXT_MS = 900;
  // The blurred area reaches as far as the page scrolls in this time.
  const SCROLL_REACH_MS = 200;
  const MAX_ARMED = 200;
  const BLURRED = {filter: 'blur(7px)', opacity: 0.35};

  let armObserver = null;
  let screenObserver = null;
  // Element -> {animation, amount, ready, delay, duration, shownAt}.
  let armed = new Map();
  // Elements whose translation has arrived, or that were animated already.
  let readyElements = new WeakSet();
  let focused = new WeakSet();
  let focusFrame = 0;
  let lastFrame = 0;
  let scrolled = 0;
  let scrollsDown = true;
  let reach = 0;
  const scrollPositions = new WeakMap();

  function wantsMotion() {
    return !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function watchFocus(element) {
    if (focused.has(element) || element === document.body ||
        /^(TITLE|HTML|OPTION)$/.test(element.tagName) || !wantsMotion()) {
      return;
    }

    if (!armObserver) {
      const margin = '75% 0px';
      armObserver = new IntersectionObserver(
          onNearScreen, {rootMargin: margin, scrollMargin: margin});
      // Also catches blocks that the page moves without scrolling.
      screenObserver = new IntersectionObserver(startFocusing);
      document.addEventListener(
          'scroll', onScroll, {capture: true, passive: true});
      window.addEventListener('beforeprint', disarmAll);
    }

    armObserver.observe(element);
  }

  function stopFocusing() {
    disarmAll();
    if (armObserver) {
      armObserver.disconnect();
      screenObserver.disconnect();
      armObserver = screenObserver = null;
      document.removeEventListener('scroll', onScroll, {capture: true});
      window.removeEventListener('beforeprint', disarmAll);
    }

    readyElements = new WeakSet();
    focused = new WeakSet();
    reach = scrolled = 0;
  }

  function onScroll(event) {
    const target = event.target === document ? document.scrollingElement :
                                               event.target;
    if (!target) {
      return;
    }

    const top = target.scrollTop;
    const delta = top - (scrollPositions.get(target) ?? 0);
    scrollPositions.set(target, top);
    if (delta) {
      scrolled += Math.abs(delta);
      scrollsDown = delta > 0;
      startFocusing();
    }
  }

  function onNearScreen(entries) {
    for (const {target, isIntersecting, boundingClientRect: rect} of entries) {
      if (!isIntersecting) {
        disarm(target);
      } else if (rect.bottom <= 0 || rect.top >= window.innerHeight) {
        arm(target, rect.height);
      } else if (reach > 0) {
        // Scrolled in too fast to be armed before.
        arm(target, rect.height, 1 - edgeDistance(rect) * 2 / window.innerHeight);
      }
      // Other text was readable already, and stays so until it's translated.
    }
  }

  // How far a block is from the edge of the screen that it came from.
  function edgeDistance(rect) {
    return Math.max(
        0, scrollsDown ? window.innerHeight - rect.top : rect.bottom);
  }

  function arm(element, height, amount = 1, delay = 0, duration = FOCUS_MS) {
    if (armed.has(element) || focused.has(element) ||
        armed.size >= MAX_ARMED || !height || amount <= 0 ||
        height > window.innerHeight * 0.8) {
      return;
    }

    for (let e = parentOf(element); e; e = parentOf(e)) {
      if (armed.has(e)) {
        return;
      }
    }

    const animation =
        element.animate([{}, BLURRED], {duration: 1000, fill: 'both'});
    animation.pause();
    animation.currentTime = amount * 1000;
    armed.set(element, {animation, amount, delay, duration, shownAt: 0});
    screenObserver.observe(element);
  }

  function disarm(element) {
    const state = armed.get(element);
    if (state) {
      state.animation.cancel();
      armed.delete(element);
      screenObserver.unobserve(element);
    }
  }

  function disarmAll() {
    for (const element of [...armed.keys()]) {
      disarm(element);
    }
  }

  function startFocusing() {
    if (!focusFrame && armed.size) {
      lastFrame = performance.now();
      focusFrame = requestAnimationFrame(focusStep);
    }
  }

  function focusStep() {
    focusFrame = 0;
    const now = performance.now();
    const elapsed = Math.min(50, Math.max(1, now - lastFrame));
    lastFrame = now;
    const height = window.innerHeight;
    const half = height / 2;
    const wanted = scrolled ?
        Math.min(
            half,
            Math.max(height * 0.15, scrolled / elapsed * SCROLL_REACH_MS)) :
        0;
    scrolled = 0;
    reach = Math.max(wanted, reach * Math.exp(-elapsed / 140));
    if (reach < 2) {
      reach = 0;
    }

    // All reads first, then all changes.
    const rects = [...armed].map(
        ([element, state]) =>
            [element, state, element.getBoundingClientRect()]);
    let isBusy = reach > 0;
    for (const [element, state, rect] of rects) {
      if (rect.bottom <= 0 || rect.top >= height) {
        continue;
      }

      state.shownAt = state.shownAt || now;
      isBusy = true;
      if (now - state.shownAt < state.delay) {
        continue;
      }

      let amount = state.amount - elapsed / state.duration;
      if (state.duration === FOCUS_MS) {
        const distance = edgeDistance(rect);
        if (!readyElements.has(element) &&
            now - state.shownAt < WAIT_FOR_TEXT_MS) {
          amount = Math.max(amount, 0.8);
        }

        amount = Math.max(amount, reach ? 1 - distance / reach : 0);
        // Never blurred past the middle of the screen.
        amount = Math.min(amount, 1 - distance / half);
      }

      state.amount = Math.min(state.amount, amount);
      if (state.amount <= 0.01) {
        disarm(element);
        focused.add(element);
        armObserver.unobserve(element);
      } else {
        state.animation.currentTime = state.amount * 1000;
      }
    }

    if (isBusy && armed.size) {
      focusFrame = requestAnimationFrame(focusStep);
    }
  }

  // The elements on screen, not animated yet, whose text is about to change.
  function elementsToFocus(pieces) {
    const elements = new Map();
    for (const {segment} of pieces) {
      const element = segment.attribute ? null : elementOf(segment);
      if (element) {
        readyElements.add(element);
      }
    }

    if (!armObserver || document.hidden) {
      return elements;
    }

    for (const {segment} of pieces) {
      const element = segment.attribute ? null : elementOf(segment);
      if (!element || segment.dropped) {
        continue;
      }

      if (!armed.has(element) && !focused.has(element) &&
          !elements.has(element)) {
        const rect = element.getBoundingClientRect();
        if (rect.bottom > 0 && rect.top < window.innerHeight) {
          elements.set(element, rect);
        }
      }
    }

    return elements;
  }

  function focusElements(elements) {
    for (const [element, rect] of elements) {
      // From top to bottom, in one movement.
      const delay = Math.max(0, rect.top) / window.innerHeight * 160;
      if (element.isConnected) {
        arm(element, rect.height, 1, delay, FIRST_FOCUS_MS);
      }
    }

    startFocusing();
  }

'''

EDITS = [
    (JS,
     '  function watchVisibility(element) {\n',
     FLOU.lstrip('\n') + '  function watchVisibility(element) {\n'),
    (JS,
     '    if (element) {\n'
     '      watchVisibility(element);\n'
     '    }\n',
     '    if (element) {\n'
     '      watchVisibility(element);\n'
     '      if (!segment.attribute) {\n'
     '        watchFocus(element);\n'
     '      }\n'
     '    }\n'),
    (JS,
     '    stopObserving();\n'
     '    stopWatchingVisibility();\n'
     '    pending = [];\n'
     '    queued = new Set();\n'
     '    segmentOf = new WeakMap();\n',
     '    stopObserving();\n'
     '    stopWatchingVisibility();\n'
     '    stopFocusing();\n'
     '    pending = [];\n'
     '    queued = new Set();\n'
     '    segmentOf = new WeakMap();\n'),
    (JS,
     '    // The browser can\'t revert a failed translation.\n',
     '    stopFocusing();\n'
     '    // The browser can\'t revert a failed translation.\n'),
    (JS,
     '      for (let i = 0; i < pieces.length; ++i) {\n',
     '      const focusing = elementsToFocus(pieces);\n'
     '      for (let i = 0; i < pieces.length; ++i) {\n'),
    (JS,
     '      if (observer) {\n'
     '        // Our own writes are ignored through |translated|, but the page may\n',
     '      focusElements(focusing);\n'
     '      if (observer) {\n'
     '        // Our own writes are ignored through |translated|, but the page may\n'),
]
