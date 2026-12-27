---
name: nko-bambara-translation
description: Traduction, révision et vérification français ↔ N'Ko (ߒߞߏ) en grammaire bambara malienne (Standard Mali + lexique tonal natif N'Ko).
---

# Traduction & Norme « Bamanankan en N'Ko » (Standard Mali)

Ce skill encadre la production et la vérification de textes en **N'Ko (`nqo`, Unicode `U+07C0–U+07FF`)** utilisant **la grammaire naturellement parlée au Mali** (Standard Mali) tout en capitalisant sur **la richesse lexicale et les tons natifs** des dictionnaires N'Ko (sans franciser).

> **Ressources du dépôt** :
> - Transcodeur `Latin Profil C → N'Ko Mali` : `scripts/latin_to_nko.py`
> - Transcodeur `N'Ko → Latin Profil C` : `scripts/nko_to_latin.py`
> - Vérificateur de conformité N'Ko Mali : `scripts/nko_check.py`
> - Spécification complète : `docs/norme-bamanankan-nko.md`
> - **Base de noms propres (FR / Bambara / N'Ko)** : `data/noms_propres.tsv` → compiler avec `python3 scripts/build_noms_propres_db.py`, puis interroger via `python3 scripts/noms_propres_lookup.py "<terme>" --wrap`
> - *(Optionnel)* Bases lexicales tierces locales via `KAN_EXTENDED_DB` ou `--db`

---

## 1. Règles grammaticales & orthographiques obligatoires

1. **Auxiliaires (normalisés Mali — hors *Kángbɛ*)** :
   - Inaccompli général : **`ߓߍ߫`** (affirmatif) / **`ߕߍ߫`** (négatif).
   - **Progressif (« en ce moment »)** : **`ߓߍ߫ ... ߟߊ߫/ߠߊ߫`** / **`ߕߍ߫ ... ߟߊ߫/ߠߊ߫`** (à utiliser uniquement lorsqu'il y a une notion d'action en cours).
   - Futur : **`ߓߍߣߊ߬`** (affirmatif) / **`ߕߍߣߊ߬`** (négatif). *(Jamais `ߘߌ߫` du Kángbɛ. Note : la variante phonétique malienne **`ߓߌ߫`** / **`ߓߌߣߊ߬`** est attestée dans l'usage oral aux côtés de `ߓߍ߫` / `ߓߍߣߊ߬`, mais **`ߓߍ߫` / `ߓߍߣߊ߬`** reste le standard recommandé.)*
   - Accompli transitif : **`ߦߋ߫`** / **`ߡߊ߫`** · Accompli intransitif : **`-ߙߊ߫` / `-ߟߊ߫` / `-ߠߊ߫`** *(jamais `ߓߘߊ`)*.
   - Infinitif / subjonctif : **`ߞߊ߬`** / **`ߞߊߣߊ߬`** · Passé : **`ߕߎ߲߬`**.
   - Copule & focalisateur : **`ߦߋ߫`** (muté **`ߧߋ߫`** après nasale : `ߊ߲ ߧߋ߫`) et focalisateur malien **`ߘߋ߬`** *(jamais `ߟߋ߬`)*.

2. **Pluriel nominal (Standard Mali)** :
   - Utiliser systématiquement **`-ߥߎ߬`** (`-wù`, ton bas, soudé au nom) : `ߡߏ߬ߛߏߥߎ߬`, `ߓߊ߯ߙߊߥߎ߬`, `ߝߊ߬ߛߏ߬ߞߊ߲ߥߎ߬`, `ߓߊߘߋ߲ߥߎ߬`.
   - **Exception grammaticale (relatif pluriel)** : *mínnu* s'écrit **`ߡߌ߲ߠߎ߬`** (et non `ߡߍ߲ߥߎ߬`).
   - Ne pas utiliser `ߟߎ߬`/`ߠߎ߬` (*Kángbɛ*) sur les noms, ni `-ߎ` seul, ni `-ߥ` seul.

3. **Pronoms personnels & possessif** :
   - Singulier : **`ߒ`** (1SG), **`ߌ`** (2SG), **`ߊ߬`** (3SG).
   - Pluriel : **`ߊ߲`** / **`ߊ߲ߥߎ߬`** (1PL), **`ߊߥߎ߫`** (2PL), **`ߎ߬`** (3PL) et emphatique/démonstratif **`ߏ߬ߟߎ߬`** (*òlu*). *(Jamais `ߊߟߎ߫`, `ߊ߬ߟߎ߬` ni `ߎ߬ߥߎ߬`).*
   - Possessif aliénable : **`ߞߊ߫`** (`ߊ߲ ߞߊ߫`, `ߎ߬ ߞߊ߫`), jamais `ߟߊ߫`. **Exception inaliénable** : **`ߡߊ߫`** (*Máa*, Seigneur/Dieu) se juxtapose directement sans `ߞߊ߫` (`ߊ߲ ߡߊ߫`, `ߊߥߎ߫ ߡߊ߫`, `ߌ ߡߊ߫`).
   - **Postposition locative / de domaine (règle générale Mali)** : privilégier **`ߟߊ߫`** (muté **`ߠߊ߫`** après nasale) et **`ߞߣߐ߫`** (à l'intérieur de) plutôt que le **`ߘߐ߫`** systématique du *Kángbɛ* (ex. `ߓߡߊߣߊߞߊ߲ ߠߊ߫`, `ߒߞߏ ߟߊ߫`, `ߛߌߙߊ ߛߓߊ߬ ߟߊ߫`, `ߝߏ߬ߙߏ ߞߣߐ߫`).

4. **`/g/` intervocalique bambara (`ߜ`), `r` malien (`ߙ`) & Lexique N'Ko intact** :
   - **Mots courants et grammaticaux maliens** : appliquer systématiquement les formes maliennes :
     - `/g/` intervocalique → **`ߜ`** + syncope *gbàralí* (`ߡߜߐ߬`, `ߕߜߐ`, `ߗߜߏ`, `ߛߜߌ߬`, `ߣߜߐ߬ߡߊ߲`, `ߥߛߊ߬ߓߜߊ߬ߦߊ`).
     - `ߘ` (*d* guinéen) → **`ߙ`** (*r* malien) sur les mots courants : `ߛߐ߬ߙߐ߲߬` (*sɔ̀rɔ*), `ߥߊߙߌ` (*wári*), `ߞߎߙߊ` (*kúra*).
     - Mots-outils maliens : `ߥߊ߬ߟߊ߬ߛߊ` (pas `ߛߊ߫`), `ߛߊߣߌ` (pas `ߦߊ߬ߣߌ߲߫`), `ߗߊߡߊ߲` (pas `ߛߌߦߊߡߊ߲߫`), `ߘߏ߲`/`ߕߟߋ߬` (pas `ߟߏ߲`), `ߖߍߟߍ߲` (pas `ߜߍߣߍ߲`), `ߞߊߡߊ߬` (pas `ߞߊ߲ߡߊ߬`), `ߡߌ߲`/`ߡߌ߲ߠߎ߬` (pas `ߡߍ߲ߥߎ߬`), `ߏ߬ߟߎ߬` (pas `ߏ߬ߥߎ߬`).
   - **Néologismes & termes techniques N'Ko** (numérique, économie, droit, agriculture, sciences) : **chercher d'abord dans `nko_lexicon.sqlite`** et **préserver intégralement le mot et ses tons natifs** (`ߕߟߋ߬ߓߊ߮`, `ߖߊ߬ߥߏ߬ߘߊ`, `ߖߌ߬ߦߊ߬ߖߟߎ`, `ߜߟߊ߬ߜߟߊ`, `ߛߍ߬ߣߍ`, `ߞߍ߲ߘߍߦߊ`). **Interdiction de franciser** si un terme N'Ko existe.

5. **Unicode, élisions & ponctuation** :
   - Sortie **Unicode NFC strict**, plage `U+07C0–U+07FF`.
   - Élisions obligatoires : apostrophes tonales **`ߴ`** / **`ߵ`** (`ߣߴߌ`, **`ߣߴߊ`** sans marque de ton haut explicite, **`ߞߴߊ߬`** au lieu de `ߞߊ߬ ߊ߬`, **`ߦߴߊ߬`** au lieu de `ߦߋ߫ ߊ߬`).
   - Virgule N'Ko **`߸`** (`U+07F8`) et chiffres N'Ko **`߀–߉`** dans le texte courant.

6. **Montants d'argent (FCFA / `dɔrɔmɛ`) — Règle BiDi obligatoire** :
   - En bambara malien, l'argent se compte en **base 5 (`1 dɔrɔmɛ = 5 FCFA`)** : exprimer le montant naturellement en **`ߘߐ߬ߙߐ߬ߡߍ`** (en toutes lettres, ex. `ߘߐ߬ߙߐ߬ߡߍ ߥߊ߯ ߡߎ߬ߜߊ߲` pour 100 000 FCFA) et **toujours doubler le montant exact en français/FCFA entre parenthèses**.
   - **Isoler le segment LTR** avec les caractères Unicode **LRI (`\u2066`) ... PDI (`\u2069`)** pour garantir un affichage correct des parenthèses et des chiffres dans la phrase RTL :
     `ߘߐ߬ߙߐ߬ߡߍ ߥߊ߯ ߡߎ߬ߜߊ߲ (⁦100 000 FCFA⁩)`

7. **Noms propres (`ߞߟߋ߬ߣߊ ߕߜߐߥߎ߬`) — Marquage facultatif `'...'` & Base de référence** :
   - Avant de traduire un nom propre (lieu, personne, institution, marque), vérifier sa forme validée dans `data/noms_propres.tsv` via `python3 scripts/noms_propres_lookup.py "<terme>"`.
   - **Le marquage visuel des noms propres en N'Ko est facultatif** : ne pas l'imposer lorsque le contexte suffit. Lorsqu'un auteur ou un contexte a besoin de démarquer explicitement un nom propre (ambiguïté, nom étranger, titre), l'encadrer avec des **guillemets simples droits / *single quotes* `'...'`** (ex. `'ߓߡߊ߬ߞߐ߫'`, `'ߛߌߟߝ߭ߍ߲'`, `'ߊ߬ߡߌ'`), disponibles sur tous les claviers et compatibles avec les voyelles déjà accentuées (ne jamais utiliser de double accentuation, `<...>`, ni `‹...›`).
8. **Pourcentages, fractions & cotes techniques en RTL** :
   - Exprimer les pourcentages et fractions en mots suivis du chiffre entre parenthèses (`tìlancɛ (50 %)`, `kɛ̀mɛsarada lá mùgan (20 %)`, `tìla sàbanan kélen (1/3)`).
   - Conserver les cotes techniques (`32 mm`, `40/32`) en faisant strictement attention au sens d'écriture RTL (encapsulation BiDi `\u2066...\u2069` si besoin pour éviter l'inversion des nombres/symboles).

---

## 2. Workflow obligatoire de traduction (Pivot Bambara malien → Transcodage déterministe)

> [!IMPORTANT]
> **Ne jamais traduire directement du français vers le N'Ko** : cela réactive les automatismes *Kángbɛ* (Guinée) comme le subjonctif/impératif `ߦߋ߫` au lieu de `ߞߊ߬`, `ߛߊ߫` au lieu de `ߥߊ߬ߟߊ߬ߛߊ`, ou `ߛߐ߬ߘߐ߲߬` au lieu de `ߛߐ߬ߙߐ߲߬`.

Pour **toute** traduction français → N'Ko :

1. **Rédiger la phrase en Bambara malien tonalisé (Profil C)** en puisant le vocabulaire technique/moderne dans `bambara_extended_lookup.py` (Tier 3 N'Ko) pour ne pas franciser :
   - Partir d'une syntaxe **bambara malienne naturelle** (ex. `Áw kà dòn án ká kúru kɔ́nɔ.`, `sánì báyɛ̀lɛmali kà kɛ́`, `wálasa kà…`) afin de verrouiller les auxiliaires, l'impératif/subjonctif **`kà`** *(jamais `yé`)*, les postpositions, les tons Profil C et les montants doublés (`dɔ́rɔmɛ wáa mùgan (100 000 FCFA)`).
   - Vérifier les noms propres dans la base du dépôt (`python3 scripts/noms_propres_lookup.py "<terme>" --wrap`) et, si vous disposez d'une base lexicale locale (ex. Bamadaba / dictionnaire N'Ko), consulter les termes techniques/modernes avant toute rédaction.
2. **Transcoder de manière déterministe avec `latin_to_nko.py`** :
   ```bash
   python3 scripts/latin_to_nko.py "Áw kà báara' ɲíni jàwòda kúra nìn kɔ́nɔ (Mali Job) : sàra' yé dɔ́rɔmɛ wáa mùgan (100 000 FCFA) yé!"
   ```
   Le transcodeur applique automatiquement la table grammaticale malienne (zéro *Kángbɛ*, mutations `ߧߋ߫`/`ߠߊ߫`, pluriels `-ߥߎ߬`, relatif `ߡߌ߲ߠߎ߬`), préserve les tons N'Ko natifs depuis `bambara_extended.sqlite` (`tèlebâa` → `ߕߟߋ߬ߓߊ߮`, `jàwòda` → `ߖߊ߬ߥߏ߬ߘߊ`), protège le lexique malien courant (`sɔ̀rɔ`, `wári`, `kúra`, `mɔ̀gɔ`, `dɔ́rɔmɛ`, `mùso`), convertit ponctuation/chiffres et encapsule automatiquement les segments LTR/FCFA/téléphones en BiDi `\u2066...\u2069`.
3. **Vérifier obligatoirement avec `nko_check.py` et faire une relecture rapide** :
   ```bash
   python3 scripts/nko_check.py "ߊߥߎ߫ ߞߊ߬ ߘߏ߲߬ ߊ߲ ߞߊ߫ ߞߙߎ ߞߣߐ߫."
   ```
   Contrôler qu'il n'y a aucune alerte `[NFC]`, `[KANGBE]`, `[CFA]` ou `[BIDI]` et relire rapidement le sens, les tons composés et les données factuelles avant de livrer la traduction.
