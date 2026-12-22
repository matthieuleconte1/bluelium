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

  // segments : [[{texte, traduire}]] (morceaux d'une phrase ou d'un
  // paragraphe, cf. translate_sentences_spec). Chaque segment part en un seul
  // texte HTML pour garder le contexte, un <span id> par morceau. Ceux à ne pas
  // traduire aussi : <code> couperait la phrase en deux pour Bergamot.
  // Renvoie [[texte]] ; une chaîne vide garde l'original. Un segment de
  // plusieurs morceaux a une chaîne de plus : ses fragments dans l'ordre de la
  // traduction, [[morceau, texte]] en JSON (morceau -1 : hors des balises).
  async function traduireSegments(paires, segments) {
    const actifs = [];
    const html = [];
    const resultat = segments.map(runs => runs.map(() => ''));
    segments.forEach((runs, i) => {
      if (!runs.some(r => r.traduire && r.texte.length > 0)) {
        return;
      }
      actifs.push(i);
      html.push(blueliumEnHtml(runs));
    });
    if (!html.length) {
      return resultat;
    }
    const traduits = await traduire(paires, html, true);
    const perdus = [];
    actifs.forEach((i, k) => {
      const runs = segments[i];
      const fragments = blueliumFragments(traduits[k], runs);
      resultat[i] = blueliumRepartir(traduits[k], runs);
      if (runs.length > 1) {
        resultat[i].push(JSON.stringify(fragments));
        runs.forEach((r, j) => {
          if (r.traduire && !resultat[i][j].trim() && /\p{L}/u.test(r.texte)) {
            perdus.push([i, j]);
          }
        });
      }
    });
    // Un morceau sans mot dans la traduction (souvent un article) : traduit
    // seul, pour le cas où c'est un lien que la page doit garder.
    if (perdus.length) {
      const seuls = await traduire(
          paires,
          perdus.map(([i, j]) => blueliumEnHtml([segments[i][j]])), true);
      perdus.forEach(([i, j], k) => {
        resultat[i][j] = blueliumDecoder(seuls[k]).trim();
      });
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

function blueliumEnHtml(runs) {
  // Dans une phrase de plusieurs morceaux, un retour à la ligne du code source
  // couperait la phrase en deux.
  if (runs.length > 1) {
    runs = runs.map(
        r => ({
          // Un seul mot pour du code : ses morceaux ne se dispersent pas.
          // Rien pour les signes rares (phonétique) : ils décalent les
          // balises de toute la phrase.
          texte: r.traduire ? r.texte.replace(/\s+/g, ' ') : blueliumMot(r),
          traduire: r.traduire,
        }));
  }
  return runs.map((r, j) => `<span id="${j}">${blueliumEchapper(r.texte)}</span>`)
      .join('');
}

function blueliumMot(run) {
  const mot = run.texte.trim().replace(/\s+/g, '_');
  return /^[ -~]*$/.test(mot) ? mot : '';
}

// Traduction HTML -> [[morceau, texte]] dans l'ordre de lecture ; le texte
// d'un morceau à ne pas traduire est vide.
function blueliumFragments(html, runs) {
  const fragments = [];
  const egares = [];
  const re = /<span id="(\d+)">([\s\S]*?)<\/span>/g;
  let fin = 0, m;
  const hors = texte => {
    if (texte) fragments.push([-1, blueliumDecoder(texte)]);
  };
  while ((m = re.exec(html))) {
    hors(html.slice(fin, m.index));
    fin = re.lastIndex;
    const j = Number(m[1]);
    if (!runs[j]) continue;
    const texte = blueliumDecoder(m[2]);
    fragments.push([j, runs[j].traduire ? texte : '']);
    if (!runs[j].traduire && blueliumMot(runs[j]) && !texte.trim()) {
      egares.push([fragments.length - 1, blueliumMot(runs[j])]);
    }
  }
  hors(html.slice(fin));
  // Le mot d'un morceau intraduisible a glissé dans le voisin : la page a déjà
  // l'original, il ferait double.
  for (const [k, mot] of egares) {
    const voisin = [k + 1, k + 2, k - 1, k - 2].map(i => fragments[i])
        .find(f => f && f[1].includes(mot));
    if (voisin) voisin[1] = voisin[1].replace(mot, () => '');
  }
  return blueliumRecoller(fragments, runs);
}

// Un appel de note collé au mot d'avant le reste : « 1433.[6] Louis » et non
// « 1433. [6]Louis ».
function blueliumRecoller(fragments, runs) {
  const colle = [];  // morceau intraduisible sans espace avant lui
  runs.forEach((r, j) => {
    colle[j] = !r.traduire && j > 0 &&
        (runs[j - 1].traduire ? /\S$/.test(runs[j - 1].texte) : colle[j - 1]);
  });
  const sortie = [];
  let espace = '';  // retirée avant un morceau collé, à remettre après
  fragments.forEach(([j, texte]) => {
    if (j >= 0 && colle[j]) {
      while (sortie.length && runs[sortie[sortie.length - 1][0]]?.traduire !== false) {
        const dernier = sortie[sortie.length - 1];
        const net = dernier[1].trimEnd();
        if (net !== dernier[1]) espace = ' ';
        dernier[1] = net;
        if (net || dernier[0] >= 0) break;
        sortie.pop();
      }
      sortie.push([j, '']);
      return;
    }
    if (texte) {
      if (espace && !/^[\s,.;:!?)\]]/.test(texte)) sortie.push([-1, espace]);
      espace = '';
    }
    sortie.push([j, texte]);
    if (j >= 0 && !runs[j].traduire && /^\s/.test(runs[j + 1]?.texte ?? '')) {
      espace = ' ';  // « Cliquez [image] pour » : l'espace d'après se garde.
    }
  });
  // Pas d'espace double entre deux morceaux.
  let precedent = '';
  for (const f of sortie) {
    if (/\s$/.test(precedent)) f[1] = f[1].trimStart();
    precedent = f[1] || (f[0] >= 0 && !runs[f[0]].traduire ? '' : precedent);
  }
  return sortie;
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
  const re = /<span id="(\d+)">([\s\S]*?)<\/span>/g;
  let dernier = -1, attente = '', fin = 0, m;
  while ((m = re.exec(html))) {
    const entre = blueliumDecoder(html.slice(fin, m.index));
    fin = re.lastIndex;
    const i = Number(m[1]);
    if (i >= runs.length) continue;
    if (!runs[i].traduire) {  // morceau à ne pas traduire : il coupe.
      if (dernier >= 0) sortie[dernier] += entre;
      dernier = -1;
      attente = '';
      continue;
    }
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

function blueliumChargerBergamot(wasmBinary) {
  return new Promise((resoudre, rejeter) => {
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
}

// --- Équipe d'ouvriers -------------------------------------------------------

// ~200 Mo par moteur : moins d'ouvriers sur une petite machine.
function blueliumTailleEquipe() {
  const coeurs = navigator.hardwareConcurrency || 2;
  const memoire = navigator.deviceMemory || 4;
  return Math.max(1, Math.min(4, coeurs - 1, memoire >= 8 ? 4 : 2));
}

// Paquets de segments à répartir : assez petits pour occuper tout le monde.
const BLUELIUM_PAQUET = 700;

function blueliumPaquets(segments) {
  const paquets = [];
  let courant = [], taille = 0;
  segments.forEach((runs, i) => {
    const n = runs.reduce((total, r) => total + r.texte.length, 0);
    if (courant.length && taille + n > BLUELIUM_PAQUET) {
      paquets.push(courant);
      courant = [];
      taille = 0;
    }
    courant.push(i);
    taille += n;
  });
  if (courant.length) paquets.push(courant);
  return paquets;
}

// Même interface que blueliumCreerMoteur().traduireSegments.
async function blueliumEquipe(nombre, wasmBinary, lireFichier) {
  const attentes = new Map();  // id de tâche -> {resoudre, rejeter}
  const fichiers = new Map();  // clé -> Promise<ArrayBuffer>
  let prochain = 1;

  function demander(ouvrier, message) {
    return new Promise((resoudre, rejeter) => {
      const id = prochain++;
      attentes.set(id, {ouvrier, resoudre, rejeter});
      ouvrier.postMessage({id, ...message});
    });
  }

  function tomber(ouvrier, raison) {
    for (const [id, a] of attentes) {
      if (a.ouvrier === ouvrier) {
        attentes.delete(id);
        a.rejeter(new Error(raison));
      }
    }
  }

  function recevoir(ouvrier, {id, resultat, erreur, fichier}) {
    if (fichier) {  // L'ouvrier demande un fichier de modèle.
      if (!fichiers.has(fichier)) {
        const p = lireFichier(fichier);
        p.catch(() => fichiers.delete(fichier));
        fichiers.set(fichier, p);
      }
      fichiers.get(fichier).then(
          octets => ouvrier.postMessage({fichier, octets}),
          e => ouvrier.postMessage({fichier, erreur: String(e.message || e)}));
      return;
    }
    const a = attentes.get(id);
    if (!a) return;
    attentes.delete(id);
    if (erreur) {
      a.rejeter(new Error(erreur));
    } else {
      a.resoudre(resultat);
    }
  }

  const equipe = [];
  for (let i = 0; i < nombre; i++) {
    const ouvrier = new Worker('ouvrier.js');
    ouvrier.onmessage = e => recevoir(ouvrier, e.data);
    ouvrier.onerror = e => tomber(ouvrier, e.message || 'ouvrier.js');
    equipe.push(ouvrier);
  }
  try {
    await Promise.all(equipe.map(o => demander(o, {wasmBinary})));
  } catch (e) {
    equipe.forEach(o => o.terminate());
    throw e;
  }

  async function traduireSegments(paires, segments) {
    const paquets = blueliumPaquets(segments);
    const resultat = [];
    let suivant = 0;
    await Promise.all(equipe.map(async ouvrier => {
      while (suivant < paquets.length) {
        const paquet = paquets[suivant++];
        const traduits = await demander(
            ouvrier, {paires, segments: paquet.map(i => segments[i])});
        paquet.forEach((i, k) => {
          resultat[i] = traduits[k];
        });
      }
    }));
    fichiers.clear();  // Chaque ouvrier a sa copie dans son moteur.
    return resultat;
  }

  return {traduireSegments};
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

  // Un moteur par ouvrier (Worker) : la page se traduit sur plusieurs cœurs.
  // Si les ouvriers ne démarrent pas, un seul moteur tourne ici.
  const demarrage = (async () => {
    const wasmBinary = await lire('moteur.wasm');
    try {
      return await blueliumEquipe(blueliumTailleEquipe(), wasmBinary, lireFichier);
    } catch (e) {
      console.warn('Ouvriers indisponibles : ' + (e && e.message || e));
      return blueliumCreerMoteur(
          await blueliumChargerBergamot(wasmBinary), lireFichier);
    }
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
