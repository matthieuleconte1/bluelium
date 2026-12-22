// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

// Bluelium : un moteur de traduction dans un Worker (voir moteur.js,
// blueliumEquipe). La page lui donne le moteur, les modèles et les segments.

'use strict';

importScripts('bergamot-translator.js', 'moteur.js');

const enAttente = new Map();  // clé de fichier -> {resoudre, rejeter}
let moteur = null;

function lireParLaPage(cle) {
  return new Promise((resoudre, rejeter) => {
    enAttente.set(cle, {resoudre, rejeter});
    postMessage({fichier: cle});
  });
}

onmessage = async ({data}) => {
  if (data.fichier) {
    const attente = enAttente.get(data.fichier);
    enAttente.delete(data.fichier);
    if (data.erreur) {
      attente.rejeter(new Error(data.erreur));
    } else {
      attente.resoudre(data.octets);
    }
    return;
  }
  try {
    let resultat = null;
    if (data.wasmBinary) {
      moteur = blueliumCreerMoteur(
          await blueliumChargerBergamot(data.wasmBinary), lireParLaPage);
    } else {
      resultat = await moteur.traduireSegments(data.paires, data.segments);
    }
    postMessage({id: data.id, resultat});
  } catch (e) {
    postMessage({id: data.id, erreur: String(e && e.message || e) || 'erreur'});
  }
};
