# scrappingNada — Corpus institutionnel « Soins palliatifs et fin de vie » (2016-2026)

Ce dépôt contient **la chaîne de collecte (scraping), de vérification et de transcription**
ainsi que **le corpus** de discours institutionnels français sur les soins palliatifs et la
fin de vie : textes de loi, rapports officiels, recommandations, référentiels, plans et
stratégie décennale 2024-2034, avis, discours, glossaires et lexiques institutionnels.

Période visée : **2016-2026**. Constitué le 11 juin 2026, vérifié et enrichi le 12 juin 2026.

---

## 1. Vue d'ensemble du dépôt

```
scrappingNada/
├── README.md                     ← ce fichier (présentation générale du dépôt)
├── .gitignore                    ← exclut les secrets et l'environnement virtuel
│
├── corpus/                       ← LE CORPUS (données collectées + transcriptions)
│   ├── README.md                 ← documentation détaillée du corpus (sources, méthode, limites)
│   ├── INDEX.csv                 ← index unifié : 1 ligne par document (953 entrées)
│   ├── _VERIFICATION_pdf.csv     ← contrôle d'intégrité de chaque PDF (245)
│   ├── _MISTRAL_OCR_manifest.csv ← journal des transcriptions Mistral OCR
│   ├── sfap/                     ← Société Française d'Accompagnement et de soins Palliatifs
│   ├── cnspfv/                   ← CNSPFV + documents gouvernementaux (sante.gouv.fr)
│   ├── vigipallia/               ← base documentaire VigiPallia du CNSPFV
│   └── calameo/                  ← « Lexique mortel » de la Plateforme VIP
│
├── mistral_ocr/                  ← MODULE DE TRANSCRIPTION par Mistral OCR
│   ├── README.md                 ← mode d'emploi
│   ├── transcribe.py             ← script de transcription du corpus
│   ├── config.example.json       ← modèle de configuration (sans clé)
│   ├── config.json               ← config réelle avec la clé API (ignoré par git)
│   ├── requirements.txt          ← dépendances Python du module
│   └── .venv/                    ← environnement virtuel isolé (ignoré par git)
│
└── (scripts et artefacts de collecte à la racine — voir §3 et §4)
```

Chaque sous-dossier de `corpus/` suit la même organisation :
`pdf/` (fichiers sources), `txt/` (texte extrait par PyMuPDF/OCR),
`mistral/` (transcriptions Mistral OCR en `.md`/`.txt`/`.json`).

---

## 2. Le corpus (`corpus/`)

Documentation complète : **`corpus/README.md`**. En résumé :

| Source | Entrées | PDF | Texte |
|--------|--------:|----:|------:|
| **SFAP** (référentiels, recommandations, archives, définitions) | 113 | 113 | 114 |
| **CNSPFV / gouv.** (définition-législation, plans, stratégie décennale 2024-2034) | 4 | 3 | 4 |
| **VigiPallia / CNSPFV** (catalogue documentaire) | 835 | 128 | 237 |
| **Plateforme VIP** (Lexique mortel, Calaméo) | 1 | 1 | 1 |
| **TOTAL** | **953** | **245** | **~355** |

- **`INDEX.csv`** — index unifié. Colonnes : `source, categorie, titre, type, date, auteur,
  pdf, txt, mistral, flag, url`. C'est le point d'entrée pour explorer le corpus.
- **Les 245 PDF sont aussi transcrits avec Mistral OCR** (`corpus/<source>/mistral/`).

Fichiers de métadonnées propres à chaque source :
- `corpus/sfap/_metadata.json`, `corpus/cnspfv/_metadata.json` — titre, URL, pages, taille.
- `corpus/vigipallia/_catalogue.json` — **les 835 notices** (titre, type, date, auteur,
  éditeur, résumé, lien source, documents primaires).
- `corpus/vigipallia/_catalogue_nuevas.json` — les 435 notices ajoutées lors de la moisson
  par type de document (12 juin).
- `corpus/vigipallia/_dl_state.json` / `_dl.log` — état et journal des téléchargements.
- `corpus/vigipallia/_NOTICES_<sélection>.txt` — résumés compilés par sélection/type.
- `corpus/calameo/pages/` — les 76 images de pages du lexique ; `Lexique-mortel_*.pdf` (PDF
  reconstruit) et `.txt` (texte de la couche vectorielle SVG).

---

## 3. Scripts de collecte et de traitement (racine)

À exécuter depuis le dossier `scrappingNada/`. Dépendances : `requests`, `beautifulsoup4`,
`pymupdf` (fitz), `playwright` (+ `playwright install chromium`), `img2pdf`, `tesseract`
(pour l'OCR de secours).

| Script | Rôle |
|--------|------|
| **`dl_vigipallia.py`** | Télécharge les documents primaires des notices VigiPallia (à partir de `_catalogue.json`), extrait le texte, enregistre les pages HTML, met à jour `_dl_state.json`. Réentrant. |
| **`recover_vigipallia.py`** | Récupère via **Playwright** (navigateur réel) les documents institutionnels bloqués par WAF/anti-bot (sante.gouv, Legifrance, HAS, IGAS, Sénat…). |
| **`measure_selections.py`** | Résout, via Playwright, la requête de chacune des **43 sélections** de la page « toute la documentation de référence » et mesure leur nombre de résultats. |
| **`ocr_calameo.py`** | OCR de secours (tesseract `fra`) des pages du lexique Calaméo et fusion en PDF avec couche texte. |

> La logique de scraping SFAP / CNSPFV et la moisson VigiPallia **par type de document**
> ont été exécutées de façon scriptée ; les requêtes résolues sont conservées dans les
> artefacts JSON ci-dessous pour la reproductibilité.

---

## 4. Artefacts JSON (racine) — traçabilité et reproductibilité

| Fichier | Contenu |
|---------|---------|
| **`sfap_pdfs.json`** | URLs des 113 PDF découverts lors du crawl du site SFAP (URL → libellé). |
| **`vigipallia_queries.json`** | Requêtes API des 7 sélections institutionnelles initiales. |
| **`vigipallia_all_selections.json`** | Carte des 43 sélections (hash `SearchMinify` → libellé). |
| **`vigipallia_all_queries.json`** | Pour les 43 sélections : requête résolue **et nombre de résultats** (NBResults). Sert à justifier le périmètre retenu. |
| **`vigipallia_search_sample.json`** | Réponse-type de l'API `Search.svc/Search` (référence de structure). |

---

## 5. Module de transcription Mistral OCR (`mistral_ocr/`)

Transcrit les PDF du corpus avec **Mistral OCR** (`mistral-ocr-latest`), selon la
méthodologie de la guide ARIANE. Mode d'emploi complet : **`mistral_ocr/README.md`**.

```bash
cp mistral_ocr/config.example.json mistral_ocr/config.json   # puis y mettre la clé API
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py            # PDF marqués (scannés)
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --all      # tout le corpus (réentrant)
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --dry-run  # estimation, sans appel API
```

Sortie : `corpus/<source>/mistral/<doc>.{md,txt,json}`. Les **245 PDF** ont été transcrits
(≈6 100 pages, 0 erreur). Manifeste : `corpus/_MISTRAL_OCR_manifest.csv`.

> Un environnement virtuel isolé (`mistral_ocr/.venv`) est utilisé pour ne pas entrer en
> conflit avec d'autres paquets (`mistralai` 1.x requis par l'API OCR).

---

## 6. Reproduire la chaîne (ordre indicatif)

1. **SFAP** : crawl de `sfap.org/referentiels-aide-a-la-pratique/` → `sfap_pdfs.json` → PDF + texte.
2. **CNSPFV / gouv.** : page définition-législation + PDF sante.gouv.fr (en-têtes navigateur
   complets pour contourner le WAF).
3. **VigiPallia** : `measure_selections.py` (cartographie) → moisson de l'API `Search.svc/Search`
   par type de document → `dl_vigipallia.py` → `recover_vigipallia.py`.
4. **Calaméo** : capture des pages via Playwright → texte SVG (+ `ocr_calameo.py` en secours).
5. **Vérification** : génération de `_VERIFICATION_pdf.csv` (intégrité, adéquation titre↔contenu).
6. **Transcription** : `mistral_ocr/transcribe.py --all`.
7. **Index** : (re)génération de `corpus/INDEX.csv`.

---

## 7. Sécurité

`.gitignore` exclut **les secrets** (`mistral_ocr/config.json`, `.env`, `*.key`) et l'environnement
virtuel. Ne jamais committer de clé API : `config.example.json` ne doit contenir qu'un
placeholder. En cas d'exposition d'une clé, la **révoquer** sur la console Mistral.

---

## 8. Chiffres clés

- **953** entrées indexées · **245** PDF (100 % transcrits par Mistral OCR) · **~355** documents
  en texte intégral · corpus ≈ **452 Mo**.
- VigiPallia : **835** notices (128 PDF + 109 pages HTML + 598 notices avec métadonnées/résumé).
- Vérification : 245 PDF → 241 OK, 4 scans (récupérés par OCR), **0 document erroné**.
- Couverture institutionnelle complétée par **moisson par type de document** :
  Texte réglementaire 47, Étude et rapport 328, Discours 13, Outil d'anticipation 68,
  Synthèse documentaire 24, Brochure 312, Infographie 3, Communiqué 1.

---

*Constitution, vérification et documentation du corpus :*
Andrés Echavarría using:
**— EMMY-CNRS**
