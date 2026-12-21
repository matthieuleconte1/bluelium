// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

// Bluelium : moteur de traduction hors ligne (Bergamot, modèles Firefox).
// Ce script tourne dans une page cachée ; le navigateur lui envoie des
// demandes et récupère les traductions. Aucun texte ne quitte la machine.

'use strict';

// Alignements mémoire attendus par Bergamot (repris de Firefox).
const BLUELIUM_ALIGNEMENTS =
    {model: 256, lex: 64, vocab: 64, srcvocab: 64, trgvocab: 64};

function blueliumConfig(nomModele) {
  const lignes = [
    'beam-size: 1', 'normalize: 1.0', 'word-penalty: 0',
    'max-length-break: 128', 'mini-batch-words: 1024', 'workspace: 128',
    'max-length-factor: 2.0', 'skip-cost: true', 'cpu-threads: 0',
    'quiet: true', 'quiet-translation: true',
    'gemm-precision: ' +
        (nomModele.endsWith('intgemm8.bin') ? 'int8shiftAll' :
                                              'int8shiftAlphaAll'),
    'alignment: soft',
  ];
  const retrait = ' '.repeat(12);
  return '\n' + lignes.map(l => retrait + l).join('\n') + '\n' + retrait;
}

// bergamot : module chargé par loadBergamot().
// lireFichier(nom) : Promise<ArrayBuffer> d'un fichier de modèle.
function blueliumCreerMoteur(bergamot, lireFichier) {
  const service = new bergamot.BlockingService({cacheSize: 0});
  const modeles = new Map();  // "en-fr" -> Promise<TranslationModel>

  function memoire(octets, alignement) {
    const m = new bergamot.AlignedMemory(octets.byteLength, alignement);
    m.getByteArrayView().set(new Uint8Array(octets));
    return m;
  }

  // paire : {source, cible, fichiers: {model, lex?, vocab | srcvocab+trgvocab}}
  // chaque fichier : {nom, cle} ; cle sert à le lire.
  async function charger(paire) {
    const f = paire.fichiers;
    const lire = async type =>
        f[type] ? memoire(await lireFichier(f[type].cle),
                          BLUELIUM_ALIGNEMENTS[type]) :
                  null;
    const [model, lex, vocab, srcvocab, trgvocab] = await Promise.all(
        ['model', 'lex', 'vocab', 'srcvocab', 'trgvocab'].map(lire));
    const vocabs = new bergamot.AlignedMemoryList();
    if (vocab) {
      vocabs.push_back(vocab);
    } else {
      vocabs.push_back(srcvocab);
      vocabs.push_back(trgvocab);
    }
    return new bergamot.TranslationModel(
        paire.source, paire.cible, blueliumConfig(f.model.nom), model, lex,
        vocabs, null);
  }

  function modele(paire) {
    const cle = paire.source + '-' + paire.cible;
    if (!modeles.has(cle)) {
      const p = charger(paire);
      p.catch(() => modeles.delete(cle));
      modeles.set(cle, p);
    }
    return modeles.get(cle);
  }

  // paires : une paire directe, ou deux (pivot par l'anglais).
  async function traduire(paires, textes, html) {
    const m = await Promise.all(paires.map(modele));
    const messages = new bergamot.VectorString();
    const options = new bergamot.VectorResponseOptions();
    for (const t of textes) {
      messages.push_back(t);
      options.push_back({qualityScores: false, alignment: true, html: !!html});
    }
    const reponses = m.length === 1 ?
        service.translate(m[0], messages, options) :
        service.translateViaPivoting(m[0], m[1], messages, options);
    const sortie = [];
    for (let i = 0; i < reponses.size(); i++) {
      sortie.push(reponses.get(i).getTranslatedText());
    }
    messages.delete();
    options.delete();
    reponses.delete();
    return sortie;
  }

  // segments : [[{texte, traduire}]] (morceaux d'une phrase, cf. Helium).
  // Chaque segment part en un seul texte HTML pour garder le contexte ;
  // les morceaux à traduire y sont des <span id>, les autres des <code>.
  // Renvoie [[texte]] ; une chaîne vide garde l'original.
  async function traduireSegments(paires, segments) {
    if (!segments.length) {
      return [];
    }
    const actifs = [];
    const html = [];
    const resultat = segments.map(runs => runs.map(() => ''));
    for (let i = 0; i < segments.length; i++) {
      const runs = segments[i];
      if (!runs.some(r => r.traduire && r.texte.length > 0)) {
        continue;
      }
      actifs.push(i);
      html.push(runs.map((r, j) => r.traduire ?
          `<span id="${j}">${blueliumEchapper(r.texte)}</span>` :
          `<code>${blueliumEchapper(r.texte)}</code>`).join(''));
    }
    if (!html.length) {
      return resultat;
    }
    const traduits = await traduire(paires, html, true);
    for (let k = 0; k < actifs.length; k++) {
      const idx = actifs[k];
      resultat[idx] = blueliumRepartir(traduits[k], segments[idx]);
    }
    return resultat;
  }

  function oublier() {
    for (const p of modeles.values()) {
      p.then(m => m.delete(), () => {});
    }
    modeles.clear();
  }

  return {traduire, traduireSegments, oublier};
}

function blueliumEchapper(texte) {
  return texte.replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
}

function blueliumDecoder(html) {
  const entites = {amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0'};
  return html.replace(/<[^>]*>/g, '').replace(
      /&(#x[0-9a-f]+|#[0-9]+|[a-z]+);/gi, (tout, e) => {
        if (e[0] === '#') {
          const n = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) :
                                                    parseInt(e.slice(1), 10);
          return n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : tout;
        }
        return entites[e.toLowerCase()] ?? tout;
      });
}

// Remet la traduction HTML d'un segment dans ses morceaux. Le texte hors des
// <span id> (souvent des espaces déplacées par Bergamot) rejoint le morceau
// précédent, ou le suivant en tête de segment.
function blueliumRepartir(html, runs) {
  const sortie = runs.map(() => '');
  const re = /<span id="(\d+)">([\s\S]*?)<\/span>|<code>[\s\S]*?<\/code>/g;
  let dernier = -1, attente = '', fin = 0, m;
  while ((m = re.exec(html))) {
    const entre = blueliumDecoder(html.slice(fin, m.index));
    fin = re.lastIndex;
    if (m[1] === undefined) {  // morceau à ne pas traduire : il coupe.
      if (dernier >= 0) sortie[dernier] += entre;
      dernier = -1;
      attente = '';
      continue;
    }
    const i = Number(m[1]);
    if (i >= runs.length || !runs[i].traduire) continue;
    if (dernier >= 0) {
      sortie[dernier] += entre;
    } else {
      attente += entre;
    }
    sortie[i] += attente + blueliumDecoder(m[2]);
    attente = '';
    dernier = i;
  }
  if (dernier >= 0) sortie[dernier] += blueliumDecoder(html.slice(fin));
  // Préserve les espaces aux bords des morceaux (évite deux mots collés autour
  // d'un lien ou d'un <code> quand Bergamot déplace une espace hors balise).
  for (let i = 0; i < runs.length; i++) {
    if (!runs[i].traduire || !sortie[i]) continue;
    const orig = runs[i].texte;
    sortie[i] = sortie[i].replace(/ {2,}/g, ' ');
    const prevHasSpace =
        i > 0 && runs[i - 1].traduire && /\s$/.test(sortie[i - 1]);
    if (/^\s/.test(orig) && !/^\s/.test(sortie[i]) && !prevHasSpace) {
      sortie[i] = ' ' + sortie[i];
    }
    const nextHasSpace =
        i + 1 < runs.length && runs[i + 1].traduire && /^\s/.test(sortie[i + 1]);
    if (/\s$/.test(orig) && !/\s$/.test(sortie[i]) && !nextHasSpace) {
      sortie[i] = sortie[i] + ' ';
    }
  }
  // Un morceau perdu par Bergamot garde l'original plutôt que de disparaître.
  return sortie;
}

// --- Pont avec le navigateur (page chrome://bluelium-traduction/) ----------
// Le navigateur appelle blueliumTraduire(id, paires, segments) ; la page
// répond par chrome.send('traduit', [id, traductions | null, erreur]).
if (typeof chrome !== 'undefined' && chrome.send) {
  // XMLHttpRequest : Chromium refuse fetch() sur les adresses chrome://.
  const lire = chemin => new Promise((resoudre, rejeter) => {
    const requete = new XMLHttpRequest();
    requete.open('GET', chemin);
    requete.responseType = 'arraybuffer';
    requete.onload = () => requete.status === 200 && requete.response ?
        resoudre(requete.response) :
        rejeter(new Error(chemin + ' : ' + requete.status));
    requete.onerror = () => rejeter(new Error(chemin + ' : illisible'));
    requete.send();
  });
  const lireFichier = cle => lire('fichiers/' + cle);

  const demarrage = (async () => {
    const wasmBinary = await lire('moteur.wasm');
    const bergamot = await new Promise((resoudre, rejeter) => {
      let module;
      module = loadBergamot({
        INITIAL_MEMORY: 41943040,
        print: () => {},
        printErr: texte => console.warn(texte),
        onAbort: rejeter,
        onRuntimeInitialized: () => resoudre(module),
        wasmBinary,
      });
    });
    return blueliumCreerMoteur(bergamot, lireFichier);
  })();

  window.blueliumTraduire = async (id, paires, segments) => {
    try {
      const moteur = await demarrage;
      chrome.send('traduit',
                  [id, await moteur.traduireSegments(paires, segments), '']);
    } catch (e) {
      chrome.send('traduit', [id, null, String(e && e.message || e)]);
    }
  };

  demarrage.then(() => chrome.send('pret'),
                 e => chrome.send('echec', [String(e && e.message || e)]));
}
