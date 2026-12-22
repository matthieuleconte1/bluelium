#!/usr/bin/env node
// Bluelium : tests du moteur de traduction hors ligne (specs/bergamot/moteur.js).
// Usage :
//   node tools/tests/test-bergamot-moteur.mjs         # tests unitaires + pont simulé
//   node tools/tests/test-bergamot-moteur.mjs --live  # + vrai WASM + modèle Mozilla en->fr

import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const BERGAMOT_DIR = path.join(ROOT, 'specs', 'bergamot');
const MOTEUR_JS = fs.readFileSync(path.join(BERGAMOT_DIR, 'moteur.js'), 'utf8');

function loadMoteurContext(extra = {}) {
  const ctx = vm.createContext({
    console,
    Map,
    Promise,
    Uint8Array,
    Number,
    String,
    Error,
    ...extra,
  });
  vm.runInContext(MOTEUR_JS, ctx, { filename: 'moteur.js' });
  return ctx;
}

// 1. Tests unitaires : échappement, décodage, répartition des runs HTML.
{
  const ctx = loadMoteurContext();

  assert.equal(ctx.blueliumEchapper('a & b < c > d'), 'a &amp; b &lt; c &gt; d');
  assert.equal(
    ctx.blueliumDecoder('A &amp; B &lt; C &quot;ok&quot; &#39;x&#39; &#x20AC;'),
    'A & B < C "ok" \'x\' €',
  );

  const plain = (v) => JSON.parse(JSON.stringify(v));
  assert.deepEqual(
    plain(ctx.blueliumRepartir('<span id="0">Bonjour le monde</span>', [
      { texte: 'Hello world', traduire: true },
    ])),
    ['Bonjour le monde'],
  );

  assert.deepEqual(
    plain(ctx.blueliumRepartir(
      '<span id="0">Lisez la</span> <span id="1">documentation</span> <span id="2">attentivement.</span>',
      [
        { texte: 'Read the ', traduire: true },
        { texte: 'documentation', traduire: true },
        { texte: ' carefully.', traduire: true },
      ],
    )),
    ['Lisez la ', 'documentation ', 'attentivement.'],
  );

  assert.deepEqual(
    plain(ctx.blueliumRepartir(
      '<span id="0">Exécutez</span> <span id="1">git status</span> <span id="2">maintenant.</span>',
      [
        { texte: 'Run ', traduire: true },
        { texte: 'git status', traduire: false },
        { texte: ' now.', traduire: true },
      ],
    )),
    ['Exécutez ', '', ' maintenant.'],
  );

  // Un run perdu par Bergamot reste vide (Helium conserve l'original), et
  // l'espace de fin du run précédent est préservée pour ne pas coller les mots.
  assert.deepEqual(
    plain(ctx.blueliumRepartir('<span id="0">Gardez</span>', [
      { texte: 'Keep ', traduire: true },
      { texte: 'me', traduire: true },
    ])),
    ['Gardez ', ''],
  );

  // Fragments : ordre de la traduction, note collée au mot, espace gardée.
  const run = (texte, traduire = true) => ({ texte, traduire });
  assert.deepEqual(
    plain(ctx.blueliumFragments(
      '<span id="0">Fin.</span> <span id="1"></span><span id="3">Louis</span> <span id="2">XI</span>',
      [run('End.'), run('', false), run(' '), run('Louis')],
    )),
    [[0, 'Fin.'], [1, ''], [-1, ' '], [3, 'Louis'], [-1, ' '], [2, 'XI']],
  );
  assert.deepEqual(
    plain(ctx.blueliumFragments(
      '<span id="0">Cliquez</span> <span id="1"></span><span id="2">pour ouvrir</span>',
      [run('Click '), run('', false), run(' to open')],
    )),
    [[0, 'Cliquez'], [-1, ' '], [1, ''], [-1, ' '], [2, 'pour ouvrir']],
  );
  // Un mot intraduisible glissé dans le voisin n'est pas doublé.
  assert.deepEqual(
    plain(ctx.blueliumFragments(
      '<span id="0">Breton :</span> <span id="1"></span><span id="2">Kouenon) est</span>',
      [run('Breton: '), run('Kouenon', false), run(') is')],
    )),
    [[0, 'Breton :'], [-1, ' '], [1, ''], [2, ') est']],
  );
  assert.equal(
    ctx.blueliumEnHtml([run('a '), run('[kwenɔ̃]', false)]),
    '<span id="0">a </span><span id="1"></span>',
  );
  assert.equal(
    ctx.blueliumEnHtml([run('a\nb '), run('git status', false)]),
    '<span id="0">a b </span><span id="1">git_status</span>',
  );
  assert.equal(ctx.blueliumEnHtml([run('a\nb')]), '<span id="0">a\nb</span>');
  assert.deepEqual(
    plain(ctx.blueliumPaquets([[run('x'.repeat(400))], [run('y'.repeat(400))], [run('z')]])),
    [[0], [1, 2]],
  );

  console.log('OK unitaires (échappement, décodage, répartition HTML)');
}

// 2. Test du pont chrome.send + gestion des segments sans run traduisible.
{
  const sent = [];
  let translateCalls = 0;
  const fakeBergamot = {
    BlockingService: class {
      translate(_model, messages) {
        translateCalls++;
        const items = [];
        for (let i = 0; i < messages.items.length; i++) {
          items.push({ getTranslatedText: () => messages.items[i].replace('Hello', 'Bonjour') });
        }
        return {
          size: () => items.length,
          get: (i) => items[i],
          delete: () => {},
        };
      }
    },
    AlignedMemory: class {
      constructor(len) { this.buf = new Uint8Array(len); }
      getByteArrayView() { return this.buf; }
    },
    AlignedMemoryList: class {
      push_back() {}
    },
    TranslationModel: class {
      delete() {}
    },
    VectorString: class {
      constructor() { this.items = []; }
      push_back(v) { this.items.push(v); }
      delete() {}
    },
    VectorResponseOptions: class {
      push_back() {}
      delete() {}
    },
  };

  const windowObj = {};
  loadMoteurContext({
    window: windowObj,
    chrome: { send: (msg, args) => sent.push([msg, args]) },
    // Comme Chromium sur chrome:// : fetch() refusé, XMLHttpRequest accepté.
    fetch: async () => { throw new TypeError('Failed to fetch'); },
    XMLHttpRequest: class {
      open() {}
      send() {
        this.status = 200;
        this.response = new ArrayBuffer(16);
        queueMicrotask(() => this.onload());
      }
    },
    loadBergamot: (cfg) => {
      queueMicrotask(() => cfg.onRuntimeInitialized());
      return fakeBergamot;
    },
  });

  await new Promise((r) => setTimeout(r, 20));
  assert.equal(sent[0][0], 'pret');

  const pair = [{
    source: 'en',
    cible: 'fr',
    fichiers: {
      model: { nom: 'model.enfr.intgemm.alphas.bin', cle: 'aaa' },
      vocab: { nom: 'vocab.enfr.spm', cle: 'bbb' },
    },
  }];

  // Lot contenant un segment non traduisible + un segment normal.
  await windowObj.blueliumTraduire(42, pair, [
    [{ texte: 'const x = 1;', traduire: false }],
    [{ texte: 'Hello', traduire: true }],
  ]);
  assert.equal(translateCalls, 1);
  assert.equal(sent[1][0], 'traduit');
  assert.deepEqual(JSON.parse(JSON.stringify(sent[1][1])), [42, [[''], ['Bonjour']], '']);

  // Lot 100 % non traduisible : ne doit pas appeler Bergamot.
  await windowObj.blueliumTraduire(43, pair, [
    [{ texte: 'code()', traduire: false }],
  ]);
  assert.equal(translateCalls, 1);
  assert.deepEqual(JSON.parse(JSON.stringify(sent[2][1])), [43, [['']], '']);

  console.log('OK pont chrome.send + filtrage lots vides');
}

// 3. Test en conditions réelles avec le vrai WASM + modèle Mozilla en->fr (--live).
if (process.argv.includes('--live')) {
  const CACHE = path.join(os.tmpdir(), 'bluelium-bergamot-test');
  fs.mkdirSync(CACHE, { recursive: true });
  const CDN = 'https://firefox-settings-attachments.cdn.mozilla.net/';
  const WASM_LOC = 'main-workspace/translations-wasm/05082c31-aee8-4249-9e01-c1865afd7520.wasm';
  const WASM_HASH = 'a3a89d9ad0a4ed8f27bf3e403701b23f5709816f6376438503f2fa5b0182c2dc';

  async function fetchVerified(location, expectedHash) {
    const dest = path.join(CACHE, expectedHash);
    if (fs.existsSync(dest)) {
      const buf = fs.readFileSync(dest);
      const h = crypto.createHash('sha256').update(buf).digest('hex');
      if (h === expectedHash) return buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
    }
    const res = await fetch(CDN + location);
    assert.ok(res.ok, `HTTP ${res.status} pour ${location}`);
    const arr = Buffer.from(await res.arrayBuffer());
    const h = crypto.createHash('sha256').update(arr).digest('hex');
    assert.equal(h, expectedHash, `SHA-256 invalide pour ${location}`);
    fs.writeFileSync(dest, arr);
    return arr.buffer.slice(arr.byteOffset, arr.byteOffset + arr.byteLength);
  }

  const catRes = await fetch('https://firefox.settings.services.mozilla.com/v1/buckets/main/collections/translations-models/records');
  assert.ok(catRes.ok);
  const { data } = await catRes.json();
  const enFrRecords = data.filter(
    (r) => r.fromLang === 'en' && r.toLang === 'fr' &&
      (!r.filter_expression || r.filter_expression === "env.appinfo.OS != 'Android' || env.channel != 'release'") &&
      /^[12]\.\d+$/.test(r.version || ''),
  );
  const maxVer = enFrRecords
    .map((r) => r.version)
    .sort((a, b) => {
      const [am, an] = a.split('.').map(Number);
      const [bm, bn] = b.split('.').map(Number);
      return am !== bm ? bm - am : bn - an;
    })[0];
  assert.ok(maxVer, 'Aucune version stable en->fr trouvée');
  const chosen = enFrRecords.filter((r) => r.version === maxVer);
  const files = {};
  const byHash = {};
  for (const r of chosen) {
    files[r.fileType] = { nom: r.name, cle: r.attachment.hash };
    byHash[r.attachment.hash] = r.attachment.location;
  }

  const wasmBinary = await fetchVerified(WASM_LOC, WASM_HASH);
  const glueCode = fs.readFileSync(path.join(BERGAMOT_DIR, 'bergamot-translator.js'), 'utf8');
  const ctx = vm.createContext({
    console,
    WebAssembly,
    TextDecoder,
    TextEncoder,
    URL,
    performance,
    setTimeout,
    clearTimeout,
    crypto,
  });
  vm.runInContext(glueCode, ctx, { filename: 'bergamot-translator.js' });
  vm.runInContext(MOTEUR_JS, ctx, { filename: 'moteur.js' });

  const bergamot = await new Promise((resolve, reject) => {
    let mod;
    mod = ctx.loadBergamot({
      INITIAL_MEMORY: 41943040,
      print: () => {},
      printErr: () => {},
      onAbort: reject,
      onRuntimeInitialized: () => resolve(mod),
      wasmBinary,
    });
  });

  const moteur = ctx.blueliumCreerMoteur(bergamot, (cle) => fetchVerified(byHash[cle], cle));
  const t0 = performance.now();
  const out = await moteur.traduireSegments(
    [{ source: 'en', cible: 'fr', fichiers: files }],
    [
      [{ texte: 'Offline translation keeps your text private on this device.', traduire: true }],
      [
        { texte: 'Run ', traduire: true },
        { texte: 'git status', traduire: false },
        { texte: ' in your terminal.', traduire: true },
      ],
    ],
  );
  const elapsed = Math.round(performance.now() - t0);
  assert.ok(out[0][0].toLowerCase().includes('traduction'), `Sortie inattendue: ${out[0][0]}`);
  assert.equal(out[1][1], '');
  assert.ok(out[1][0].endsWith(' ') && !out[1][0].endsWith('  '), `Espace de fin attendue: ${JSON.stringify(out[1][0])}`);
  assert.ok(out[1][2].startsWith(' '), `Espace de début attendue: ${JSON.stringify(out[1][2])}`);
  console.log(`OK LIVE Bergamot 3.0 (en->fr v${maxVer}, ${elapsed} ms) :`);
  console.log('  [0]', out[0]);
  console.log('  [1]', out[1]);
  moteur.oublier();
}
