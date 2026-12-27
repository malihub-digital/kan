# Kan (`ߞߊ߲`) — Bamanankan & N'Ko (Standard Mali)

> **Outils déterministes, normes linguistiques, données ouvertes et guides de traduction entre le français, le bamanankan latin tonalisé (Profil C / CBR) et le bamanankan en N'Ko (Standard Mali).**

[![Licence Code: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](./LICENSE)
[![Licence Données & Docs: CC BY-SA 4.0](https://img.shields.io/badge/Docs%20%26%20Data-CC%20BY--SA%204.0-lightgrey.svg)](./LICENSE-DATA.md)

🌐 **Portail web officiel** : [kan.malihub.digital](https://kan.malihub.digital) *(traducteur, dictionnaire, noms propres et propositions ouvertes)*

---

## Pourquoi ce projet ?

La plupart des ressources numériques pour le bambara et le N'Ko sont soit purement académiques, soit centrées sur le *Kángbɛ* guinéen, soit des modèles IA « boîte noire ».

**Kan** (`ߞߊ߲`, *la langue / la voix*) propose une base ouverte, vérifiable et communautaire pour écrire et traduire le **bamanankan tel qu'il est naturellement parlé au Mali**, dans ses deux graphies de référence :

1. **Bambara latin tonalisé (Profil C)** — aligné sur le Corpus Bambara de Référence (CBR), Bamadaba et Konta & Vydrin (2014) / Vydrin (2022).
2. **Bamanankan en N'Ko (Standard Mali)** — aligné sur la grammaire naturellement parlée au Mali (`-ߥߎ߬`, `ߓߍ߫`, `ߞߊ߫`, `ߜ`, impératif `ߞߊ߬`), tout en respectant les tons natifs N'Ko et le rendu bidirectionnel (BiDi).

---

## Ce que contient ce dépôt

```text
kan/
├── scripts/                         # Outils CLI Python déterministes (sans dépendances externes)
│   ├── latin_to_nko.py              # Transcodeur Latin Profil C → N'Ko Mali (avec isolation BiDi)
│   ├── nko_to_latin.py              # Transcodeur N'Ko → Latin Profil C
│   ├── nko_check.py                 # Vérificateur / linter N'Ko Mali (NFC, Kángbɛ, BiDi, FCFA)
│   ├── bamadaba_check.py            # Vérificateur d'orthographe tonale Profil C (NFC, tons)
│   ├── build_noms_propres_db.py     # Compile data/noms_propres.tsv en SQLite FTS5
│   └── noms_propres_lookup.py       # Recherche rapide FR / Bambara / N'Ko dans les noms propres
├── docs/                            # Normes, synthèses et propositions linguistiques
│   ├── norme-bamanankan-nko.md      # Spécification complète Bamanankan en N'Ko (Mali)
│   ├── synthese-orthographe-tonale.md # Synthèse orthographe tonale Profil C
│   ├── proposition-noms-propres-nko.md # Proposition sur le balisage des noms propres en N'Ko
│   └── noms-propres-autres-langues.md  # Comparatif typographique inter-langues
├── data/                            # Données ouvertes collaboratives (UTF-8 NFC)
│   └── noms_propres.tsv             # Base trilingue FR / Bambara Profil C / N'Ko (300+ entrées)
└── prompts/                         # Guides / skills réutilisables pour assistants IA (LLMs)
    ├── francais-facile-bambara-nko.md # Pré-édition « Français Facile à Traduire »
    ├── bambara-tonal-translation.md   # Protocole de traduction FR ↔ Bambara tonal
    └── nko-bambara-translation.md     # Protocole de traduction FR ↔ N'Ko Mali
```

> **Note sur les corpus tiers** : Les dictionnaires et corpus tiers (Bamadaba, corpus parallèles Bayɛlɛmabaga, NicoLingua, etc.) ne sont **pas** redistribués dans ce dépôt par respect de leurs licences et ayants droit respectifs. Les scripts fonctionnent de manière autonome et acceptent optionnellement vos bases SQLite locales via `--db` ou les variables d'environnement `KAN_EXTENDED_DB` / `KAN_BAMADABA_DB`.

---

## Démarrage rapide

Prérequis : **Python 3.10+** (bibliothèque standard uniquement, aucune dépendance `pip` requise).

```bash
git clone https://github.com/malihub-digital/kan.git
cd kan
```

### 1. Transcoder du Bambara latin (Profil C) vers le N'Ko (Mali)

```bash
python3 scripts/latin_to_nko.py "Áw kà báara' ɲíni yàn : sàra' yé dɔ́rɔmɛ wáa mùgan (100 000 FCFA) yé!"
```

### 2. Vérifier un texte N'Ko (norme Mali, Unicode NFC, BiDi)

```bash
python3 scripts/nko_check.py "ߊߥߎ߫ ߞߊ߬ ߘߏ߲߬ ߊ߲ ߞߊ߫ ߞߙߎ ߞߣߐ߫."
```

### 3. Transcoder du N'Ko vers le Bambara latin (Profil C)

```bash
python3 scripts/nko_to_latin.py "ߊߥߎ߫ ߞߊ߬ ߘߏ߲߬ ߊ߲ ߞߊ߫ ߞߙߎ ߞߣߐ߫."
```

### 4. Compiler et interroger la base des noms propres

```bash
python3 scripts/build_noms_propres_db.py
python3 scripts/noms_propres_lookup.py --stats
python3 scripts/noms_propres_lookup.py "Bamako" --wrap
```

---

## Contribuer

Ce projet est ouvert à tous : **locuteurs natifs, linguistes, enseignants N'Ko, développeurs et chercheurs NLP**. Vous n'avez pas besoin de maîtriser Git pour participer !

- Consultez [CONTRIBUTING.md](./CONTRIBUTING.md) pour les règles de contribution.
- Proposez un nom propre (ville, patronyme, institution, pays) via [une Issue « Nouveau nom propre »](../../issues/new?template=nouveau-nom-propre.md).
- Discutez d'une règle grammaticale ou tonale via [une Issue « Règle linguistique »](../../issues/new?template=regle-linguistique.md).

---

## Licences

Ce dépôt utilise une **double licence** adaptée à la nature de chaque ressource :

- **Code source (`scripts/`)** : Licence **MIT** — voir [LICENSE](./LICENSE).
- **Documentation, données et prompts (`docs/`, `data/`, `prompts/`)** : Licence **Creative Commons Attribution - Partage dans les Mêmes Conditions 4.0 International (CC BY-SA 4.0)** — voir [LICENSE-DATA.md](./LICENSE-DATA.md).
