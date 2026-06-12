# Corpus institutionnel — Soins palliatifs et fin de vie (2016–2026)

Corpus de discours institutionnels sur les soins palliatifs et la fin de vie :
textes de loi, rapports officiels, recommandations, référentiels, avis, stratégie
décennale 2024-2034, glossaires et lexiques institutionnels.

Constitué par scraping le **11 juin 2026** ; vérifié et complété le **12 juin 2026**.

## Contenu

| Source | Entrées | PDF | Texte |
|--------|--------:|----:|------:|
| **SFAP** (référentiels, recommandations, archives, définitions) | 113 | 113 | 114 |
| **CNSPFV / gouv.** (définition-législation + plans + stratégie décennale 2024-2034) | 4 | 3 | 4 |
| **VigiPallia / CNSPFV** (catalogue documentaire) | 835 | 128 | 237 |
| **Plateforme VIP** (Lexique mortel, Calaméo) | 1 | 1 | 1 |
| **TOTAL** | **953** | **245** | **~355** |

**Tous les PDF (245) sont aussi transcrits avec Mistral OCR** (`corpus/<source>/mistral/`,
~17 Mo de texte Markdown). Voir la section *Transcription Mistral OCR*.

> `INDEX.csv` à la racine du corpus liste chaque document : source, catégorie, titre,
> type, date, auteur, chemin PDF, chemin texte, **chemin transcription Mistral**, **flag de
> vérification**, URL d'origine.

## Vérification (12 juin 2026)

- **Intégrité** (`_VERIFICATION_pdf.csv`) : 187 PDF contrôlés → **184 OK**, 3 scans image
  sans couche texte (traités par OCR). Aucun PDF n'est un faux (HTML/erreur déguisé).
- **Adéquation** : contrôle titre↔contenu sur les PDF VigiPallia → **0 document erroné**
  (le PDF téléchargé correspond bien à sa notice).
- **Exhaustivité** : récupération renforcée des documents primaires VigiPallia bloqués par
  WAF/anti-bot via navigateur réel (Playwright) → **+21 PDF et +20 pages** récupérés
  (Stratégie décennale, rapport Chauvin « Vers un modèle français », Avis 139 du CCNE,
  LOI 2026-404, Convention/Conférence citoyenne, « Penser solidairement la fin de vie »,
  Plan 2015-2018, rapports IGAS/Sénat…). **13 liens restent irrécupérables** : URLs
  héritées de la HAS désormais mortes (404) et articles de revues sous DOI payant.
- **Moisson par type de document** (12 juin) : au lieu de se limiter aux sélections
  curées de la page (qui ne montrent qu'un sous-ensemble), le catalogue a été interrogé
  par **type institutionnel** sur l'ensemble des 48 912 documents. Cela a révélé et comblé
  des manques : la sélection « Lois » + « Instructions et décrets » ne donnait que 10
  textes, alors que le type **« Texte réglementaire » en compte 47** (→ +37) ; les
  **13 « Discours »** n'étaient pas couverts. Types récupérés intégralement :
  Texte réglementaire (47), Discours (13), Synthèse documentaire (24), Outil
  d'anticipation (68), Communiqué/Dossier de presse (1), Étude et rapport (328),
  Brochure (312), Infographie (3). **+435 notices** → catalogue **835 notices**.
- Les très grandes sélections de la page (Soins palliatifs 14 216, Aidants 7 798,
  Deuil 5 798, Éthique 3 861, Droits des patients 3 477, Aide à mourir 3 227,
  Aspects juridiques 3 006…) sont des **facettes thématiques** couvrant tout le catalogue
  (articles de revues, livres, vidéos, presse, livres jeunesse), fortement redondantes
  entre elles : volontairement **non moissonnées** (hors champ « discours institutionnel »).
  Inventaire complet des comptes par sélection : `vigipallia_all_queries.json`.
- Sur les **835 notices** VigiPallia : **128 avec PDF + 109 avec page HTML** = 237 en texte
  intégral ; les **598 autres** conservent métadonnées + résumé (références à des
  ouvrages/articles externes non téléchargeables, p. ex. brochures d'associations).

## Organisation

```
corpus/
├── INDEX.csv                 # index unifié de tout le corpus
├── sfap/        {pdf/, txt/, _metadata.json}
├── cnspfv/      {pdf/, txt/, _metadata.json}
├── vigipallia/  {pdf/, txt/, _catalogue.json, _NOTICES_*.txt}
└── calameo/     {Lexique-mortel_*.pdf, pages/, svg/}
```

Chaque PDF a son équivalent texte (`.txt`) dans le sous-dossier `txt/`, extrait avec
PyMuPDF. Les pages web (lois Legifrance, etc.) sont enregistrées en texte suffixé `_PAGE.txt`.

## Détail par source

### SFAP — sfap.org
Crawl de `/referentiels-aide-a-la-pratique/` (référentiels & recommandations, documents
institutionnels/SFAP/universitaires, outils d'aide à la pratique, archives) et de la page
« Définitions ». **113 PDF** collectés (recommandations HAS/ANAES/AFSSAPS, référentiels SFAP,
circulaires, plans, rapports IGAS, articles). 2 PDF sont des scans image (peu/pas de texte).

### CNSPFV — capalliatif.org + sante.gouv.fr
La page glossaire historique (`glossaire.php`) n'existe plus ; remplacée par
`/soins-palliatifs/definition/` (texte enregistré). Cette page pointe vers 3 documents
gouvernementaux majeurs, récupérés :
- **Stratégie décennale des soins d'accompagnement 2024-2034** (27 p.)
- Plan national soins palliatifs / fin de vie 2021-2024
- Programme national de développement des soins palliatifs 2008-2012

### VigiPallia — vigipallia.parlons-fin-de-vie.fr (base documentaire du CNSPFV)
Portail Archimed/Syracuse. Les données ont été moissonnées via l'API de recherche
(`Search.svc/Search`) pour les sélections institutionnelles : **Lois, Instructions et
décrets, Rapports et études, Référentiels et bonnes pratiques, Guides et manuels,
Glossaires, Atlas et données**.
- **400 notices uniques** : titre, type, date, auteur, éditeur, **résumé**, lien source.
  → `_catalogue.json` et résumés compilés dans `_NOTICES_<sélection>.txt`.
- VigiPallia est un **catalogue bibliographique** : les notices renvoient à des documents
  hébergés ailleurs (HAS, sante.gouv, Legifrance, CCNE, IGAS, Sénat, CESE…). Les
  **documents primaires téléchargeables ont été récupérés** : **51 PDF + 48 pages HTML**.
  Les notices sans document primaire (lien vers livre/article payant ou simple page
  d'accueil) conservent leurs métadonnées et résumé.

### Plateforme VIP — « Lexique mortel » (Calaméo)
Publication Calaméo (téléchargement PDF désactivé par l'éditeur, pages rendues en images).
Reconstruite en **PDF de 76 pages** à partir des images du visualiseur. Le texte de
référence (`calameo/Lexique-mortel_Plateforme-VIP.txt`) est extrait de la **couche
vectorielle SVG** (~31 000 caractères) : pour ce document très stylisé, c'est nettement
plus fidèle que l'OCR (Mistral OCR n'en lit que ~3 400 car., les pages étant des images).

## Transcription Mistral OCR

Module `mistral_ocr/` (à la racine du projet) : transcription des PDF avec **Mistral OCR**
(`mistral-ocr-latest`), selon la méthodologie de la guide ARIANE. Sortie dans
`corpus/<source>/mistral/<doc>.{md,txt,json}`. Voir `mistral_ocr/README.md`.

**Les 245 PDF du corpus ont été transcrits** (≈6 100 pages, 0 erreur). Exemples :
- `vigipallia/.../139844_Rapport-d-activité-2023` : était **vide** (scan) → **64 819 car.** ✅
- `sfap/.../article-ym-doublet-4-aout-2017-1` : scan 11 p → 54 540 car.
- `calameo/Lexique-mortel` : 3 436 car. seulement (document stylisé → garder la version SVG).

Manifeste : `corpus/_MISTRAL_OCR_manifest.csv`. Colonne `mistral` de `INDEX.csv` =
chemin de la transcription. Pour rejouer / compléter : `mistral_ocr/transcribe.py --all`
(réentrant, ignore ce qui est déjà fait).

## Méthode / reproductibilité

- `requests` + BeautifulSoup pour le HTML ; en-têtes navigateur complets (User-Agent,
  Accept, Accept-Language) pour contourner le WAF de `sante.gouv.fr`.
- Playwright (Chromium) pour les portails dynamiques (VigiPallia/Syracuse, Calaméo) :
  interception des requêtes/réponses de l'API de recherche et capture des ressources SVG.
- Extraction de texte : PyMuPDF (PDF), img2pdf (reconstruction Calaméo), tesseract (OCR).
- Scripts conservés à la racine du projet : `dl_vigipallia.py`, `sfap_pdfs.json`,
  `vigipallia_queries.json`.

## Limites connues

- VigiPallia : seules les sélections institutionnelles ont été moissonnées (le catalogue
  complet compte ~48 900 documents, incluant presse, livres jeunesse, vidéos — hors champ).
- Quelques liens de documents primaires VigiPallia sont tronqués (pages d'accueil sans
  document) ou pointent vers des ressources payantes (DOI/éditeurs) non récupérables.
- 2 PDF SFAP et le lexique Calaméo sont des images : qualité de texte dépendante de l'OCR.
- Période visée 2016-2026 : le corpus inclut aussi quelques textes fondateurs antérieurs
  (lois de 1999/2005, recommandations) cités comme références ; filtrer via la colonne
  `date` de `INDEX.csv` si besoin.
