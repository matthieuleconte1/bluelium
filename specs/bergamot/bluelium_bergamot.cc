// Copyright 2026 Bluelium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "chrome/browser/translate/bergamot/bluelium_bergamot.h"

#include <algorithm>
#include <array>
#include <deque>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "base/containers/lru_cache.h"
#include "base/files/file.h"
#include "base/files/file_enumerator.h"
#include "base/files/file_path.h"
#include "base/files/file_util.h"
#include "base/files/important_file_writer.h"
#include "base/functional/bind.h"
#include "base/functional/callback_helpers.h"  // ScopedClosureRunner
#include "base/json/json_reader.h"
#include "base/logging.h"
#include "base/memory/raw_ptr.h"
#include "base/memory/ref_counted_memory.h"
#include "base/memory/weak_ptr.h"
#include "base/no_destructor.h"
#include "base/path_service.h"
#include "base/scoped_observation.h"
#include "base/strings/string_number_conversions.h"
#include "base/strings/strcat.h"
#include "base/strings/string_split.h"
#include "base/strings/string_util.h"
#include "base/strings/utf_string_conversions.h"
#include "base/task/sequenced_task_runner.h"
#include "base/task/thread_pool.h"
#include "base/time/time.h"
#include "base/timer/timer.h"
#include "base/values.h"
#include "chrome/browser/browser_process.h"
#include "chrome/browser/net/system_network_context_manager.h"
#include "chrome/browser/profiles/profile.h"
#include "chrome/browser/profiles/profile_manager.h"
#include "chrome/browser/profiles/profile_observer.h"
#include "chrome/common/chrome_paths.h"
#include "components/translate/core/browser/translation_provider.h"
#include "components/translate/core/common/translate_errors.h"
#include "content/public/browser/navigation_controller.h"
#include "content/public/browser/web_contents.h"
#include "content/public/browser/web_contents_observer.h"
#include "content/public/browser/web_ui.h"
#include "content/public/browser/web_ui_data_source.h"
#include "content/public/browser/web_ui_message_handler.h"
#include "crypto/hash.h"
#include "net/traffic_annotation/network_traffic_annotation.h"
#include "services/network/public/cpp/resource_request.h"
#include "services/network/public/cpp/shared_url_loader_factory.h"
#include "services/network/public/cpp/simple_url_loader.h"
#include "services/network/public/mojom/content_security_policy.mojom.h"
#include "services/network/public/mojom/fetch_api.mojom.h"
#include "third_party/bergamot/resources/grit/bergamot_resources.h"
#include "third_party/bergamot/resources/grit/bergamot_resources_map.h"
#include "ui/base/webui/resource_path.h"
#include "ui/gfx/geometry/size.h"
#include "url/gurl.h"

namespace {

using translate::TranslateErrors;

// Copie des modèles de Firefox (le CDN de Mozilla refuse les navigateurs
// Chromium), dans la release du dépôt bluelium-modeles : catalogue.json, et
// chaque fichier sous son empreinte SHA-256.
constexpr char kModelesUrl[] =
    "https://github.com/matthieuleconte1/bluelium-modeles/releases/download/"
    "modeles/";

// Moteur bergamot-translator 3.0, accordé au bergamot-translator.js embarqué.
constexpr char kMoteurHash[] =
    "a3a89d9ad0a4ed8f27bf3e403701b23f5709816f6376438503f2fa5b0182c2dc";
constexpr int64_t kMoteurTaille = 4960506;

constexpr char kDossier[] = "Bluelium Traduction";
constexpr char kCatalogueFichier[] = "catalogue.json";
constexpr size_t kCatalogueMax = 8 * 1024 * 1024;
constexpr base::TimeDelta kDelaiPage = base::Seconds(30);
constexpr base::TimeDelta kDelaiTraduction = base::Seconds(90);
constexpr base::TimeDelta kDelaiTelechargement = base::Minutes(5);
// Au-delà, le catalogue du disque est retéléchargé avant d'être utilisé.
constexpr base::TimeDelta kCatalogueAge = base::Days(1);
// Traductions gardées en mémoire (jamais sur disque).
constexpr size_t kMemoireMax = 8 * 1024 * 1024;
constexpr base::TimeDelta kMemoireDuree = base::Minutes(30);
// La mémoire des moteurs (~200 Mo par ouvrier) est rendue après ce délai.
constexpr base::TimeDelta kInactivite = base::Minutes(3);

constexpr net::NetworkTrafficAnnotationTag kTrafficAnnotation =
    net::DefineNetworkTrafficAnnotation("bluelium_bergamot_models", R"(
      semantics {
        sender: "Bluelium Offline Translation"
        description:
          "Downloads Mozilla's catalogue of offline translation models, the "
          "Bergamot WebAssembly engine and the models for the language pair "
          "being translated. Page text is translated on the device and is "
          "never sent."
        trigger:
          "The user translates a page with the offline engine and the needed "
          "files are not cached yet."
        data: "None. Only the names of the files to download."
        destination: OTHER
        destination_other: "Bluelium's copy of the models, on GitHub."
      }
      policy {
        cookies_allowed: NO
        setting:
          "Settings > Languages > Translate > Translation engine."
        policy_exception_justification:
          "Files are only fetched when the user translates a page."
      })");

base::FilePath Dossier() {
  base::FilePath dossier;
  base::PathService::Get(chrome::DIR_USER_DATA, &dossier);
  return dossier.AppendASCII(kDossier);
}

bool EstHash(std::string_view texte) {
  return texte.size() == 64 &&
         std::ranges::all_of(texte, [](char c) {
           return base::IsAsciiDigit(c) || (c >= 'a' && c <= 'f');
         });
}

// Codes de langue Chromium -> codes des modèles Mozilla.
std::string VersMozilla(std::string_view code) {
  std::string c = base::ToLowerASCII(base::TrimWhitespaceASCII(
      code, base::TRIM_ALL));
  std::ranges::replace(c, '_', '-');
  if (c == "zh-tw" || c == "zh-hk" || c == "zh-mo" || c == "zh-hant") {
    return "zh-Hant";
  }
  if (c == "zh" || c.starts_with("zh-")) {
    return "zh-Hans";
  }
  const std::string base = c.substr(0, c.find('-'));
  if (base == "iw") {
    return "he";
  }
  if (base == "no") {
    return "nb";
  }
  if (base == "fil") {
    return "tl";
  }
  return base;
}

// --- Fichiers (tâches de fond) ---------------------------------------------

// Vrai si le fichier existe et correspond à son empreinte ; sinon le supprime.
bool VerifierFichier(base::FilePath chemin, std::string hash) {
  std::optional<std::vector<uint8_t>> octets = base::ReadFileToBytes(chemin);
  if (!octets) {
    return false;
  }
  if (base::HexEncodeLower(crypto::hash::Sha256(*octets)) == hash) {
    return true;
  }
  base::DeleteFile(chemin);
  return false;
}

bool FinaliserTelechargement(base::FilePath partiel,
                             base::FilePath final,
                             std::string hash) {
  if (partiel.empty() || !VerifierFichier(partiel, hash)) {
    base::DeleteFile(partiel);
    return false;
  }
  return base::ReplaceFile(partiel, final, nullptr);
}

scoped_refptr<base::RefCountedMemory> LireFichier(base::FilePath chemin) {
  std::optional<std::vector<uint8_t>> octets = base::ReadFileToBytes(chemin);
  if (!octets) {
    return nullptr;
  }
  return base::MakeRefCounted<base::RefCountedBytes>(std::move(*octets));
}

std::optional<std::string> LireCatalogue() {
  std::string texte;
  if (!base::ReadFileToStringWithMaxSize(
          Dossier().AppendASCII(kCatalogueFichier), &texte, kCatalogueMax)) {
    return std::nullopt;
  }
  return texte;
}

// Le catalogue du disque s'il date de moins de kCatalogueAge.
std::optional<std::string> LireCatalogueRecent() {
  base::File::Info info;
  if (!base::GetFileInfo(Dossier().AppendASCII(kCatalogueFichier), &info) ||
      (base::Time::Now() - info.last_modified).magnitude() > kCatalogueAge) {
    return std::nullopt;
  }
  return LireCatalogue();
}

void EcrireCatalogue(std::string texte) {
  const base::FilePath dossier = Dossier();
  if (base::CreateDirectory(dossier)) {
    base::ImportantFileWriter::WriteFileAtomically(
        dossier.AppendASCII(kCatalogueFichier), texte);
  }
}

template <typename R>
void EnFond(base::OnceCallback<R()> tache,
            base::OnceCallback<void(R)> reponse) {
  base::ThreadPool::PostTaskAndReplyWithResult(
      FROM_HERE,
      {base::MayBlock(), base::TaskPriority::USER_VISIBLE,
       base::TaskShutdownBehavior::SKIP_ON_SHUTDOWN},
      std::move(tache), std::move(reponse));
}

// --- Catalogue ---------------------------------------------------------------

struct Fichier {
  std::string nom;
  std::string hash;
  int64_t taille = 0;
};

struct Paire {
  std::string source;
  std::string cible;
  std::array<int, 2> version = {0, 0};
  std::map<std::string, Fichier> fichiers;  // model, lex, vocab…
};

using Catalogue = std::map<std::pair<std::string, std::string>, Paire>;

std::optional<std::array<int, 2>> LireVersion(const std::string& texte) {
  const std::vector<std::string> parties = base::SplitString(
      texte, ".", base::KEEP_WHITESPACE, base::SPLIT_WANT_ALL);
  std::array<int, 2> version;
  if (parties.size() != 2 || !base::StringToInt(parties[0], &version[0]) ||
      !base::StringToInt(parties[1], &version[1])) {
    return std::nullopt;  // Préversions (« 2.0a1 ») exclues.
  }
  // Majeures 1 et 2 : celles que comprend le moteur 3.0.
  if (version[0] < 1 || version[0] > 2) {
    return std::nullopt;
  }
  return version;
}

std::optional<Catalogue> AnalyserCatalogue(std::string_view texte) {
  std::optional<base::Value> racine = base::JSONReader::Read(
      texte, base::JSON_PARSE_CHROMIUM_EXTENSIONS);
  if (!racine || !racine->is_dict()) {
    return std::nullopt;
  }
  const base::ListValue* donnees = racine->GetDict().FindList("data");
  if (!donnees) {
    return std::nullopt;
  }

  // Version la plus récente par paire, puis ses fichiers.
  std::map<std::pair<std::string, std::string>,
           std::map<std::array<int, 2>, Paire>>
      versions;
  for (const base::Value& valeur : *donnees) {
    const base::DictValue* r = valeur.GetIfDict();
    if (!r) {
      continue;
    }
    const std::string* filtre = r->FindString("filter_expression");
    if (filtre && !filtre->empty() &&
        *filtre != "env.appinfo.OS != 'Android' || env.channel != 'release'") {
      continue;  // Nightly, bêta ou Android seulement.
    }
    const std::string* de = r->FindString("fromLang");
    const std::string* vers = r->FindString("toLang");
    const std::string* type = r->FindString("fileType");
    const std::string* nom = r->FindString("name");
    const std::string* version_texte = r->FindString("version");
    const base::DictValue* pj = r->FindDict("attachment");
    if (!de || !vers || !type || !nom || !version_texte || !pj) {
      continue;
    }
    const std::string* hash = pj->FindString("hash");
    const std::optional<double> taille = pj->FindDouble("size");
    const std::optional<std::array<int, 2>> version =
        LireVersion(*version_texte);
    if (!hash || !EstHash(*hash) || !version) {
      continue;
    }
    Paire& paire = versions[{*de, *vers}][*version];
    paire.source = *de;
    paire.cible = *vers;
    paire.version = *version;
    paire.fichiers[*type] = {*nom, *hash,
                             static_cast<int64_t>(taille.value_or(0))};
  }

  Catalogue catalogue;
  for (auto& [cle, par_version] : versions) {
    Paire& paire = par_version.rbegin()->second;
    const auto& f = paire.fichiers;
    const bool vocab = f.contains("vocab") ||
                       (f.contains("srcvocab") && f.contains("trgvocab"));
    if (f.contains("model") && vocab) {
      catalogue[cle] = std::move(paire);
    }
  }
  if (catalogue.empty()) {
    return std::nullopt;
  }
  return catalogue;
}

base::DictValue PaireVersPage(const Paire& paire) {
  base::DictValue fichiers;
  for (const auto& [type, fichier] : paire.fichiers) {
    fichiers.Set(type,
                 base::DictValue().Set("nom", fichier.nom).Set("cle",
                                                               fichier.hash));
  }
  return base::DictValue()
      .Set("source", paire.source)
      .Set("cible", paire.cible)
      .Set("fichiers", std::move(fichiers));
}

// --- Moteur ------------------------------------------------------------------

class BlueliumTraductionHandler;

using RappelTraduction =
    base::OnceCallback<void(std::optional<base::ListValue>, TranslateErrors)>;

class Moteur : public content::WebContentsObserver, public ProfileObserver {
 public:
  static Moteur& Get() {
    static base::NoDestructor<Moteur> moteur;
    return *moteur;
  }

  // segments : [[{texte, traduire}]] ; le rappel reçoit [[texte]].
  void Traduire(const std::string& source,
                const std::string& cible,
                base::ListValue segments,
                RappelTraduction rappel) {
    file_.push_back({prochain_id_++, VersMozilla(source), VersMozilla(cible),
                     std::move(segments), std::move(rappel)});
    Pomper();
  }

  void ViderCache(
      base::OnceCallback<void(translate::BlueliumBergamotCacheStatus)>
          callback) {
    io_weak_factory_.InvalidateWeakPtrs();
    chargement_.reset();
    delai_.Stop();
    Fermer();
    ToutEchouer(TranslateErrors::INITIALIZATION_ERROR);
    inactivite_.Stop();
    verifies_.clear();
    catalogue_.reset();
    dernier_essai_ = base::TimeTicks();
    EnFond(base::BindOnce([]() -> translate::BlueliumBergamotCacheStatus {
             base::DeletePathRecursively(Dossier());
             return {};
           }),
           std::move(callback));
  }

  // Page du moteur (seule celle de notre WebContents cachée compte).
  bool EstNotrePage(content::WebUI* web_ui) const {
    return web_contents_ && web_ui->GetWebContents() == web_contents_.get();
  }
  void PagePrete(BlueliumTraductionHandler* page);
  void PageEnEchec() { Abandonner(TranslateErrors::INITIALIZATION_ERROR); }
  void PageRepond(int id, std::optional<base::ListValue> traductions) {
    if (phase_ != Phase::kEnvoyee || file_.front().id != id) {
      return;
    }
    delai_.Stop();
    if (traductions) {
      Terminer(std::move(traductions), TranslateErrors::NONE);
    } else {
      Terminer(std::nullopt, TranslateErrors::TRANSLATION_ERROR);
    }
  }
  void PageFermee(BlueliumTraductionHandler* page) {
    if (page_ == page) {
      page_ = nullptr;
    }
  }

 private:
  friend class base::NoDestructor<Moteur>;

  struct Demande {
    int id;
    std::string source;
    std::string cible;
    base::ListValue segments;
    RappelTraduction rappel;
    base::ListValue paires;  // Une paire, ou deux par l'anglais.
    bool preparee = false;
  };

  // kPreparation : catalogue et fichiers ; kPage : attente de la page ;
  // kEnvoyee : la page traduit.
  enum class Phase { kAucune, kPreparation, kPage, kEnvoyee };

  Moteur() = default;
  ~Moteur() override = default;

  void PurgerAnnulees() {
    while (!file_.empty() && file_.front().rappel.IsCancelled()) {
      file_.pop_front();
    }
  }

  void Pomper() {
    if (occupe_) {
      return;
    }
    PurgerAnnulees();
    if (file_.empty()) {
      return;
    }
    occupe_ = true;
    phase_ = Phase::kPreparation;
    inactivite_.Stop();
    Etape();
  }

  // Avance la demande en tête de file d'une étape ; chaque étape asynchrone
  // revient ici une fois finie.
  void Etape() {
    if (file_.empty()) {
      occupe_ = false;
      phase_ = Phase::kAucune;
      return;
    }
    Demande& d = file_.front();
    if (d.rappel.IsCancelled()) {
      a_verifier_.clear();
      Terminer(std::nullopt, TranslateErrors::NONE);
      return;
    }
    if (!catalogue_) {
      ChargerCatalogue();
      return;
    }
    if (!d.preparee) {
      if (d.source.empty() || d.source == "auto" || d.source == "und") {
        Terminer(std::nullopt, TranslateErrors::UNKNOWN_LANGUAGE);
        return;
      }
      if (d.source == d.cible) {
        Terminer(std::nullopt, TranslateErrors::IDENTICAL_LANGUAGES);
        return;
      }
      std::vector<const Paire*> paires;
      if (auto it = catalogue_->find({d.source, d.cible});
          it != catalogue_->end()) {
        paires.push_back(&it->second);
      } else if (d.source != "en" && d.cible != "en") {
        auto aller = catalogue_->find({d.source, "en"});
        auto retour = catalogue_->find({"en", d.cible});
        if (aller != catalogue_->end() && retour != catalogue_->end()) {
          paires = {&aller->second, &retour->second};
        }
      }
      if (paires.empty()) {
        Terminer(std::nullopt, TranslateErrors::UNSUPPORTED_LANGUAGE);
        return;
      }
      a_verifier_.clear();
      if (!verifies_.contains(kMoteurHash)) {
        a_verifier_.push_back({"bergamot-translator.wasm", kMoteurHash,
                               kMoteurTaille});
      }
      for (const Paire* paire : paires) {
        d.paires.Append(PaireVersPage(*paire));
        for (const auto& [type, fichier] : paire->fichiers) {
          if (!verifies_.contains(fichier.hash)) {
            a_verifier_.push_back(fichier);
          }
        }
      }
      d.preparee = true;
    }
    if (!a_verifier_.empty()) {
      VerifierSuivant();
      return;
    }
    if (!page_) {
      phase_ = Phase::kPage;
      if (!web_contents_ && !OuvrirPage()) {
        Terminer(std::nullopt, TranslateErrors::INITIALIZATION_ERROR);
        return;
      }
      if (!delai_.IsRunning()) {
        delai_.Start(FROM_HERE, kDelaiPage,
                     base::BindOnce(&Moteur::Abandonner, base::Unretained(this),
                                    TranslateErrors::TRANSLATION_TIMEOUT));
      }
      return;  // PagePrete() relance l'étape.
    }
    phase_ = Phase::kEnvoyee;
    delai_.Start(FROM_HERE, kDelaiTraduction,
                 base::BindOnce(&Moteur::Abandonner, base::Unretained(this),
                                TranslateErrors::TRANSLATION_TIMEOUT));
    Envoyer(d);
  }

  void Envoyer(Demande& d);

  void Terminer(std::optional<base::ListValue> resultat,
                TranslateErrors erreur) {
    delai_.Stop();
    Demande d = std::move(file_.front());
    file_.pop_front();
    occupe_ = false;
    phase_ = Phase::kAucune;
    std::move(d.rappel).Run(std::move(resultat), erreur);
    PurgerAnnulees();
    if (file_.empty()) {
      inactivite_.Start(FROM_HERE, kInactivite,
                        base::BindOnce(&Moteur::Fermer, base::Unretained(this)));
    } else {
      base::SequencedTaskRunner::GetCurrentDefault()->PostTask(
          FROM_HERE, base::BindOnce(&Moteur::Pomper, base::Unretained(this)));
    }
  }

  // La page a planté, n'a pas répondu ou n'existe plus : on la ferme. La
  // demande qui l'attendait échoue ; un téléchargement en cours continue.
  void Abandonner(TranslateErrors erreur) {
    const bool attendait =
        phase_ == Phase::kPage || phase_ == Phase::kEnvoyee;
    Fermer();
    if (attendait) {
      Terminer(std::nullopt, erreur);
    }
  }

  // Échoue toutes les demandes (catalogue ou téléchargement impossibles).
  void ToutEchouer(TranslateErrors erreur) {
    std::deque<Demande> echecs;
    echecs.swap(file_);
    occupe_ = false;
    phase_ = Phase::kAucune;
    a_verifier_.clear();
    inactivite_.Start(FROM_HERE, kInactivite,
                      base::BindOnce(&Moteur::Fermer, base::Unretained(this)));
    for (Demande& d : echecs) {
      std::move(d.rappel).Run(std::nullopt, erreur);
    }
  }

  // --- Catalogue ---
  // La copie du disque évite d'attendre le réseau à chaque démarrage.
  void ChargerCatalogue() {
    EnFond(base::BindOnce(&LireCatalogueRecent),
           base::BindOnce(&Moteur::CatalogueRecentLu,
                          io_weak_factory_.GetWeakPtr()));
  }

  void CatalogueRecentLu(std::optional<std::string> texte) {
    if (texte) {
      catalogue_ = AnalyserCatalogue(*texte);
    }
    if (catalogue_) {
      Etape();
    } else {
      TelechargerCatalogue();
    }
  }

  void TelechargerCatalogue() {
    // Sans réseau, pas de nouvelle requête à chaque page : une par minute.
    const base::TimeTicks maintenant = base::TimeTicks::Now();
    if (!dernier_essai_.is_null() &&
        maintenant - dernier_essai_ < base::Minutes(1)) {
      ToutEchouer(TranslateErrors::NETWORK);
      return;
    }
    dernier_essai_ = maintenant;
    auto requete = std::make_unique<network::ResourceRequest>();
    requete->url = GURL(std::string(kModelesUrl) + kCatalogueFichier);
    requete->credentials_mode = network::mojom::CredentialsMode::kOmit;
    chargement_ =
        network::SimpleURLLoader::Create(std::move(requete), kTrafficAnnotation);
    chargement_->SetTimeoutDuration(base::Seconds(30));
    scoped_refptr<network::SharedURLLoaderFactory> usine = Usine();
    if (!usine) {
      CatalogueTelecharge(std::nullopt);
      return;
    }
    chargement_->DownloadToString(
        usine.get(),
        base::BindOnce(&Moteur::CatalogueTelecharge,
                       io_weak_factory_.GetWeakPtr()),
        kCatalogueMax);
  }

  void CatalogueTelecharge(std::optional<std::string> texte) {
    chargement_.reset();
    if (texte) {
      if (std::optional<Catalogue> catalogue = AnalyserCatalogue(*texte)) {
        catalogue_ = std::move(catalogue);
        base::ThreadPool::PostTask(
            FROM_HERE,
            {base::MayBlock(), base::TaskPriority::BEST_EFFORT,
             base::TaskShutdownBehavior::SKIP_ON_SHUTDOWN},
            base::BindOnce(&EcrireCatalogue, std::move(*texte)));
        Etape();
        return;
      }
    }
    // Hors ligne : la copie du dernier catalogue suffit pour les modèles
    // déjà téléchargés.
    EnFond(base::BindOnce(&LireCatalogue),
           base::BindOnce(&Moteur::CatalogueLu, io_weak_factory_.GetWeakPtr()));
  }

  void CatalogueLu(std::optional<std::string> texte) {
    if (texte) {
      catalogue_ = AnalyserCatalogue(*texte);
    }
    if (catalogue_) {
      Etape();
    } else {
      ToutEchouer(TranslateErrors::NETWORK);
    }
  }

  // --- Fichiers ---
  void VerifierSuivant() {
    const Fichier& f = a_verifier_.front();
    EnFond(base::BindOnce(&VerifierFichier,
                          Dossier().AppendASCII(f.hash), f.hash),
           base::BindOnce(&Moteur::FichierVerifie,
                          io_weak_factory_.GetWeakPtr()));
  }

  void FichierVerifie(bool present) {
    if (present) {
      verifies_.insert(a_verifier_.front().hash);
      a_verifier_.erase(a_verifier_.begin());
      Etape();
      return;
    }
    const Fichier& f = a_verifier_.front();
    auto requete = std::make_unique<network::ResourceRequest>();
    requete->url = GURL(std::string(kModelesUrl) + f.hash);
    requete->credentials_mode = network::mojom::CredentialsMode::kOmit;
    scoped_refptr<network::SharedURLLoaderFactory> usine = Usine();
    if (!requete->url.is_valid() || !usine) {
      ToutEchouer(TranslateErrors::NETWORK);
      return;
    }
    chargement_ =
        network::SimpleURLLoader::Create(std::move(requete), kTrafficAnnotation);
    chargement_->SetTimeoutDuration(kDelaiTelechargement);
    const base::FilePath dossier = Dossier();
    EnFond(base::BindOnce(&base::CreateDirectory, dossier),
           base::BindOnce(&Moteur::Telecharger, io_weak_factory_.GetWeakPtr(),
                          std::move(usine),
                          dossier.AppendASCII(f.hash + ".part"),
                          f.taille > 0 ? f.taille + 1 : 512 * 1024 * 1024));
  }

  void Telecharger(scoped_refptr<network::SharedURLLoaderFactory> usine,
                   base::FilePath partiel,
                   int64_t taille_max,
                   bool dossier_pret) {
    if (!dossier_pret || !chargement_) {
      chargement_.reset();
      ToutEchouer(TranslateErrors::NETWORK);
      return;
    }
    chargement_->DownloadToFile(
        usine.get(),
        base::BindOnce(&Moteur::Telecharge, io_weak_factory_.GetWeakPtr()),
        partiel, taille_max);
  }

  void Telecharge(base::FilePath partiel) {
    chargement_.reset();
    const Fichier& f = a_verifier_.front();
    EnFond(base::BindOnce(&FinaliserTelechargement, std::move(partiel),
                          Dossier().AppendASCII(f.hash), f.hash),
           base::BindOnce(&Moteur::Finalise, io_weak_factory_.GetWeakPtr()));
  }

  void Finalise(bool ok) {
    if (!ok) {
      ToutEchouer(TranslateErrors::NETWORK);
      return;
    }
    verifies_.insert(a_verifier_.front().hash);
    a_verifier_.erase(a_verifier_.begin());
    Etape();
  }

  static scoped_refptr<network::SharedURLLoaderFactory> Usine() {
    SystemNetworkContextManager* reseau =
        g_browser_process ? g_browser_process->system_network_context_manager()
                          : nullptr;
    return reseau ? reseau->GetSharedURLLoaderFactory() : nullptr;
  }

  // --- Page cachée ---
  bool OuvrirPage() {
    Profile* profil = ProfileManager::GetLastUsedProfileIfLoaded();
    if (!profil) {
      return false;
    }
    profil = profil->GetOriginalProfile();
    web_contents_ =
        content::WebContents::Create(content::WebContents::CreateParams(profil));
    // Comptée comme visible : sinon le système bride son processus, et la
    // traduction est six fois plus lente (mesuré sur macOS).
    capture_ = web_contents_->IncrementCapturerCount(
        gfx::Size(), /*stay_hidden=*/false, /*stay_awake=*/false,
        /*is_activity=*/false);
    Observe(web_contents_.get());
    profil_.Observe(profil);
    web_contents_->GetController().LoadURLWithParams(
        content::NavigationController::LoadURLParams(
            GURL(std::string("chrome://") + kBlueliumTraductionHost + "/")));
    return true;
  }

  void Fermer() {
    inactivite_.Stop();
    page_ = nullptr;
    Observe(nullptr);
    profil_.Reset();
    capture_.RunAndReset();
    web_contents_.reset();
  }

  // content::WebContentsObserver:
  void PrimaryMainFrameRenderProcessGone(
      base::TerminationStatus status) override {
    // Fermer() détruit la WebContents : pas pendant son propre rappel.
    base::SequencedTaskRunner::GetCurrentDefault()->PostTask(
        FROM_HERE, base::BindOnce(&Moteur::PageEnEchec, base::Unretained(this)));
  }

  // ProfileObserver:
  void OnProfileWillBeDestroyed(Profile* profile) override {
    Abandonner(TranslateErrors::INITIALIZATION_ERROR);
  }

  std::deque<Demande> file_;
  int prochain_id_ = 1;
  bool occupe_ = false;
  Phase phase_ = Phase::kAucune;
  std::optional<Catalogue> catalogue_;
  base::TimeTicks dernier_essai_;
  std::vector<Fichier> a_verifier_;
  std::set<std::string> verifies_;
  std::unique_ptr<network::SimpleURLLoader> chargement_;
  std::unique_ptr<content::WebContents> web_contents_;
  base::ScopedClosureRunner capture_;
  base::ScopedObservation<Profile, ProfileObserver> profil_{this};
  raw_ptr<BlueliumTraductionHandler> page_ = nullptr;
  base::OneShotTimer delai_;
  base::OneShotTimer inactivite_;
  base::WeakPtrFactory<Moteur> io_weak_factory_{this};
};

// --- Page : messages ---------------------------------------------------------

class BlueliumTraductionHandler : public content::WebUIMessageHandler {
 public:
  BlueliumTraductionHandler() = default;
  ~BlueliumTraductionHandler() override { Moteur::Get().PageFermee(this); }

  void Envoyer(int id, const base::ListValue& paires,
               const base::ListValue& segments) {
    CallJavascriptFunction("blueliumTraduire", base::Value(id),
                           base::Value(paires.Clone()),
                           base::Value(segments.Clone()));
  }

  // content::WebUIMessageHandler:
  void RegisterMessages() override {
    web_ui()->RegisterMessageCallback(
        "pret", base::BindRepeating(&BlueliumTraductionHandler::Pret,
                                    base::Unretained(this)));
    web_ui()->RegisterMessageCallback(
        "echec", base::BindRepeating(&BlueliumTraductionHandler::Echec,
                                     base::Unretained(this)));
    web_ui()->RegisterMessageCallback(
        "traduit", base::BindRepeating(&BlueliumTraductionHandler::Traduit,
                                       base::Unretained(this)));
  }

 private:
  void Pret(const base::ListValue& args) {
    if (!Moteur::Get().EstNotrePage(web_ui())) {
      return;
    }
    AllowJavascript();
    Moteur::Get().PagePrete(this);
  }

  void Echec(const base::ListValue& args) {
    if (Moteur::Get().EstNotrePage(web_ui())) {
      LOG(WARNING) << "Bluelium Traduction : moteur indisponible ("
                   << (args.size() && args[0].is_string()
                           ? args[0].GetString()
                           : std::string())
                   << ")";
      base::SequencedTaskRunner::GetCurrentDefault()->PostTask(
          FROM_HERE, base::BindOnce(&Moteur::PageEnEchec,
                                    base::Unretained(&Moteur::Get())));
    }
  }

  // args : [id, [[texte]] | null, erreur]
  void Traduit(const base::ListValue& args) {
    if (!Moteur::Get().EstNotrePage(web_ui()) || args.size() < 2 ||
        !args[0].is_int()) {
      return;
    }
    if (args.size() > 2 && args[2].is_string() &&
        !args[2].GetString().empty()) {
      LOG(WARNING) << "Bluelium Traduction : " << args[2].GetString();
    }
    std::optional<base::ListValue> traductions;
    if (args[1].is_list()) {
      traductions = args[1].GetList().Clone();
    }
    Moteur::Get().PageRepond(args[0].GetInt(), std::move(traductions));
  }
};

void Moteur::PagePrete(BlueliumTraductionHandler* page) {
  page_ = page;
  if (phase_ == Phase::kPage) {
    delai_.Stop();
    Etape();
  }
}

void Moteur::Envoyer(Demande& d) {
  page_->Envoyer(d.id, d.paires, d.segments);
}

// --- Traductions en mémoire --------------------------------------------------

// Les segments déjà traduits, les moins récents oubliés d'abord.
class Memoire {
 public:
  using Textes = std::vector<std::u16string>;

  static Memoire& Get() {
    static base::NoDestructor<Memoire> memoire;
    return *memoire;
  }

  static std::string Cle(const translate::TranslationRequest& request,
                         const translate::TranslationSegment& segment) {
    std::string cle = request.source_lang + '>' + request.target_lang;
    for (const translate::TranslationRun& run : segment.runs) {
      const std::string texte = base::UTF16ToUTF8(run.text);
      // La longueur sépare les morceaux sans ambiguïté.
      base::StrAppend(&cle, {run.translate ? "|" : "!",
                             base::NumberToString(texte.size()), ":", texte});
    }
    return cle;
  }

  const Textes* Lire(const std::string& cle) {
    oubli_.Start(FROM_HERE, kMemoireDuree,
                 base::BindOnce(&Memoire::Vider, base::Unretained(this)));
    auto it = textes_.Get(cle);
    return it == textes_.end() ? nullptr : &it->second;
  }

  void Garder(const std::string& cle, const Textes& textes) {
    if (auto it = textes_.Peek(cle); it != textes_.end()) {
      taille_ -= Taille(*it);
      textes_.Erase(it);
    }
    taille_ += Taille(*textes_.Put(cle, textes));
    while (taille_ > kMemoireMax && !textes_.empty()) {
      taille_ -= Taille(*textes_.rbegin());
      textes_.Erase(textes_.rbegin());
    }
  }

  void Vider() {
    oubli_.Stop();
    textes_.Clear();
    taille_ = 0;
  }

 private:
  friend class base::NoDestructor<Memoire>;
  using Cache = base::LRUCache<std::string, Textes>;

  Memoire() : textes_(Cache::NO_AUTO_EVICT) {}
  ~Memoire() = default;

  static size_t Taille(const Cache::value_type& entree) {
    size_t taille = 128 + 2 * entree.first.size();  // Clé aussi dans l'index.
    for (const std::u16string& texte : entree.second) {
      taille += sizeof(texte) + 2 * texte.size();
    }
    return taille;
  }

  Cache textes_;
  size_t taille_ = 0;
  base::OneShotTimer oubli_;
};

// --- Session -----------------------------------------------------------------

class BergamotSession : public translate::TranslationSession {
 public:
  BergamotSession() = default;
  ~BergamotSession() override = default;

  void Translate(const translate::TranslationRequest& request,
                 TranslateCallback callback) override {
    Demande demande;
    demande.source = request.source_lang;
    demande.resultat.resize(request.segments.size());
    base::ListValue segments;
    for (size_t i = 0; i < request.segments.size(); ++i) {
      const translate::TranslationSegment& segment = request.segments[i];
      std::string cle = Memoire::Cle(request, segment);
      if (const Memoire::Textes* textes = Memoire::Get().Lire(cle)) {
        demande.resultat[i] = *textes;
        continue;
      }
      base::ListValue runs;
      std::vector<bool> forme;
      for (const translate::TranslationRun& run : segment.runs) {
        runs.Append(base::DictValue()
                        .Set("texte", std::u16string_view(run.text))
                        .Set("traduire", run.translate));
        forme.push_back(run.translate);
      }
      segments.Append(std::move(runs));
      demande.manquants.push_back({i, std::move(cle), std::move(forme)});
    }
    if (demande.manquants.empty()) {
      // Asynchrone, comme une vraie traduction.
      base::SequencedTaskRunner::GetCurrentDefault()->PostTask(
          FROM_HERE,
          base::BindOnce(&BergamotSession::Fini, weak_factory_.GetWeakPtr(),
                         std::move(demande), std::move(callback),
                         base::ListValue(), TranslateErrors::NONE));
      return;
    }
    Moteur::Get().Traduire(
        request.source_lang, request.target_lang, std::move(segments),
        base::BindOnce(&BergamotSession::Fini, weak_factory_.GetWeakPtr(),
                       std::move(demande), std::move(callback)));
  }

 private:
  struct Manquant {
    size_t place;
    std::string cle;
    std::vector<bool> forme;  // Un booléen par morceau : à traduire ou non.
  };
  struct Demande {
    std::string source;
    translate::TranslationResult resultat;  // Rempli par la mémoire.
    std::vector<Manquant> manquants;        // Le reste, dans l'ordre envoyé.
  };

  void Fini(Demande demande,
            TranslateCallback callback,
            std::optional<base::ListValue> traductions,
            TranslateErrors erreur) {
    if (!traductions || traductions->size() != demande.manquants.size()) {
      std::move(callback).Run(std::nullopt, demande.source,
                              erreur == TranslateErrors::NONE
                                  ? TranslateErrors::TRANSLATION_ERROR
                                  : erreur);
      return;
    }
    for (size_t i = 0; i < demande.manquants.size(); ++i) {
      const Manquant& manquant = demande.manquants[i];
      const size_t morceaux = manquant.forme.size();
      const base::ListValue* runs = (*traductions)[i].GetIfList();
      // Une chaîne de plus : l'ordre des morceaux, pour le script de la page.
      if (!runs || (runs->size() != morceaux &&
                    (morceaux < 2 || runs->size() != morceaux + 1))) {
        std::move(callback).Run(std::nullopt, demande.source,
                                TranslateErrors::TRANSLATION_ERROR);
        return;
      }
      std::vector<std::u16string>& segment = demande.resultat[manquant.place];
      for (size_t j = 0; j < runs->size(); ++j) {
        const std::string* texte = (*runs)[j].GetIfString();
        segment.push_back((j == morceaux || manquant.forme[j]) && texte
                              ? base::UTF8ToUTF16(*texte)
                              : std::u16string());
      }
      Memoire::Get().Garder(manquant.cle, segment);
    }
    std::move(callback).Run(std::move(demande.resultat), demande.source,
                            TranslateErrors::NONE);
  }

  base::WeakPtrFactory<BergamotSession> weak_factory_{this};
};

// Fichiers du moteur et des modèles servis à la page, depuis le disque.
bool FichierDemande(const std::string& chemin) {
  return chemin == "moteur.wasm" ||
         (chemin.starts_with("fichiers/") && EstHash(chemin.substr(9)));
}

void ServirFichier(const std::string& chemin,
                   content::WebUIDataSource::GotDataCallback rappel) {
  const std::string hash =
      chemin == "moteur.wasm" ? std::string(kMoteurHash) : chemin.substr(9);
  EnFond(base::BindOnce(&LireFichier, Dossier().AppendASCII(hash)),
         base::BindOnce(
             [](content::WebUIDataSource::GotDataCallback rappel,
                scoped_refptr<base::RefCountedMemory> octets) {
               std::move(rappel).Run(std::move(octets));
             },
             std::move(rappel)));
}

translate::BlueliumBergamotCacheStatus LireEtatCacheSurDisque() {
  translate::BlueliumBergamotCacheStatus etat;
  const base::FilePath dossier = Dossier();
  if (!base::DirectoryExists(dossier)) {
    return etat;
  }
  base::FileEnumerator parcours(dossier, /*recursive=*/false,
                                base::FileEnumerator::FILES);
  for (base::FilePath chemin = parcours.Next(); !chemin.empty();
       chemin = parcours.Next()) {
    const int64_t taille = parcours.GetInfo().GetSize();
    if (taille > 0) {
      etat.total_bytes += taille;
    }
  }
  if (std::optional<std::string> texte = LireCatalogue()) {
    if (std::optional<Catalogue> catalogue = AnalyserCatalogue(*texte)) {
      for (const auto& [cle, paire] : *catalogue) {
        const bool complete = std::ranges::all_of(
            paire.fichiers, [&dossier](const auto& entree) {
              return base::PathExists(dossier.AppendASCII(entree.second.hash));
            });
        if (complete) {
          ++etat.language_pairs;
        }
      }
    }
  }
  return etat;
}

}  // namespace

namespace translate {

std::unique_ptr<TranslationSession> CreateBlueliumBergamotSession() {
  return std::make_unique<BergamotSession>();
}

void GetBlueliumBergamotCacheStatus(
    base::OnceCallback<void(BlueliumBergamotCacheStatus)> callback) {
  EnFond(base::BindOnce(&LireEtatCacheSurDisque), std::move(callback));
}

void ClearBlueliumBergamotCache(
    base::OnceCallback<void(BlueliumBergamotCacheStatus)> callback) {
  Memoire::Get().Vider();
  Moteur::Get().ViderCache(std::move(callback));
}

}  // namespace translate

BlueliumTraductionUI::BlueliumTraductionUI(content::WebUI* web_ui)
    : content::WebUIController(web_ui) {
  content::WebUIDataSource* source = content::WebUIDataSource::CreateAndAdd(
      web_ui->GetWebContents()->GetBrowserContext(), kBlueliumTraductionHost);
  constexpr std::string_view kPrefixe = "bergamot/";
  for (const webui::ResourcePath& ressource : kBergamotResources) {
    std::string_view chemin = ressource.path;
    if (chemin.starts_with(kPrefixe)) {
      chemin.remove_prefix(kPrefixe.size());
    }
    source->AddResourcePath(chemin, ressource.id);
  }
  source->SetDefaultResource(IDR_BERGAMOT_INDEX_HTML);
  source->SetRequestFilter(base::BindRepeating(&FichierDemande),
                           base::BindRepeating(&ServirFichier));

  using Directive = network::mojom::CSPDirectiveName;
  source->OverrideContentSecurityPolicy(
      Directive::ScriptSrc, "script-src 'self' 'wasm-unsafe-eval';");
  source->OverrideContentSecurityPolicy(Directive::ConnectSrc,
                                        "connect-src 'self';");
  source->OverrideContentSecurityPolicy(Directive::WorkerSrc,
                                        "worker-src 'self';");
  source->DisableTrustedTypesCSP();

  web_ui->AddMessageHandler(std::make_unique<BlueliumTraductionHandler>());
}

BlueliumTraductionUI::~BlueliumTraductionUI() = default;

WEB_UI_CONTROLLER_TYPE_IMPL(BlueliumTraductionUI)
