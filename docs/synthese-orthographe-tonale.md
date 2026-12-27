# Synthèse comparative des systèmes d'orthographe tonale du bamanankan (alphabet latin)

*Note d'aide à la décision pour les projets Malijob, les interfaces web en bamanankan et les futurs outils de traduction / TAL.*

---

## 1. Contexte et enjeux

Le bamanankan (bambara) est une langue à tons (principalement deux tons lexicaux de base, **haut** et **bas/ascendant**, plus un **article tonal défini** réalisé comme un ton flottant bas en fin de syntagme nominal). Selon un décompte de Kirill Maslinsky sur le dictionnaire électronique **Bamadaba** (juin 2014, ~11 350 entrées), la langue compte **697 paires minimales** qui ne se distinguent que par le ton.

Pourtant, dans la pratique écrite au Mali en alphabet latin (journaux comme *Kibaru*, livrets d'alphabétisation, web, SMS), les tons ne sont presque jamais notés — contrairement à l'écriture N'ko où ils sont systématiques. Pour nos projets numériques (UI Malijob, rédaction d'annonces, corpus parallèles français–bambara, fine-tuning de LLM), le choix du standard orthographique tonal doit arbitrer entre **lisibilité grand public**, **compatibilité avec les ressources linguistiques de référence (CBR / Bamadaba)** et **non-ambiguïté pour le traitement automatique des langues (TAL)**.

### Sources locales mobilisées
- **Konta & Vydrin (2014)**, *Propositions pour l'orthographe du bamanankan*, Mandenkan 52 (`mandenkan_318.md`).
- **Dumestre (2014)**, *Remarques à propos des « Propositions pour l'orthographe du bambara »*, Mandenkan 52 (`mandenkan_326.md`).
- **Vydrin (2022)**, *Vers un dictionnaire orthographique bambara* (atelier AMALAN Bamako 2022), Mandenkan 68 (`mandenkan_2905.md`).
- **Vydrin**, *Le Bambara (bamanankan)* (`bambara4pages.v3.txt`).
- **Bamadaba / CBR**, grammaire morphotactique tonale (`bamana.gram.tonal.txt`).

---

## 2. Tableau comparatif des 4 approches

| Critère | 1. Officielle malienne (1979/1993) — Notation minimale | 2. Convention Charles Bailleul (dictionnaire 2007) | 3. Standard CBR / Bamadaba / Konta & Vydrin (2014, 2022) | 4. Position de Gérard Dumestre (2014) |
| :--- | :--- | :--- | :--- | :--- |
| **Statut** | **Officiel** (DNAFLA / AMALAN Mali). Standard de fait de la presse et de l'édition au Mali. | **Non officiel**. Convention éditoriale/lexicographique propre au dictionnaire papier de Bailleul (abandonnée dans Bamadaba au profit du CBR). | **Standard scientifique et TAL de référence** (Corpus Bambara de Référence, Bamadaba, INALCO/LLACAN). Proposé comme norme tonalisée parallèle à l'officielle. | **Position d'expert** (commentaire critique sur Konta & Vydrin 2014). |
| **Marquage des tons lexicaux** | Aucun ton marqué, **sauf** l'opposition pronominale `á` (2PL « vous ») vs `à` ou `a` (3SG « il/elle »). Parfois `a'` pour 2PL. | **Ton bas uniquement (`à`)** sur la voyelle ; le **ton haut n'est pas marqué** (`a`). | **Marquage bilatéral** : aigu `á` (haut), grave `à` (bas), circonflexe `â` (haut + flottant bas, ex. `jɔ̂n`, `bî`, `yɛ̀rɛ̂`), haček `ǎ` (très rare, ex. `fàbúrěmá`). | **Grand public** : aucun ton. **Graphie de « niveau supérieur »** : marquage simple sur la **1re syllabe** des mots (hors noms propres). |
| **Portée sur le mot (classes majeures)** | N/A | 1re syllabe (et syllabes basses internes selon les entrées). | **1re voyelle uniquement** pour les deux classes majeures (Haut et Ascendant), quelle que soit la longueur : `bà` / `bá`, `bàla` / `bála`, `báara`. | 1re syllabe uniquement (en graphie de niveau supérieur), pour identifier le lexème sans noter la prononciation en contexte. |
| **Préfixes & verbes composés** | Non marqués. | Ton bas marqué sur les éléments bas. | Ton sur le préfixe + sur la 1re syllabe de la base **si elle est basse** (`ládòn`, `màmìnɛ`, `kɔ́nɔnagàn`), sinon sur le préfixe seul (`lábiri`, `màdeli`). | Non spécifié au-delà de l'identification lexicale simple. |
| **Article tonal défini** | Non marqué. | Non marqué dans les textes courants. | Marqué par une **apostrophe `'` (ou accent grave `` ` ``)** après le mot : `mùso' tɛ́ yàn` (« la femme n'est pas ici ») vs `mùso tɛ́ yàn` (« il n'y a pas de femme ici »). | **Non recommandé** hors publications strictement linguistiques (jugé trop lourd). |
| **Pluriel (`-w`)** | `-w` (invariable). | `-w` (invariable). | `-w` par défaut (article tonal présent dans 99,99 % des cas) ; **`-ẃ`** uniquement dans les rares cas *sans* article tonal (`sàbaraẃ`). | `-w` (invariable). |
| **Mots grammaticaux** | Seul `á` (2PL) marqué. | Selon ton bas/haut. | Postpositions simples, focalisateur `dè` et marques prédicatives monosyllabiques **peuvent rester non marqués** (sauf infinitif `kà`), car leurs tons varient en contexte. | Non marqués en usage courant. |
| **Avantages majeurs** | Familière à 100 % des lecteurs maliens ; saisie rapide sur tout clavier. | Moins chargée visuellement que le marquage bilatéral (moins de diacritiques). | Exhaustive, cohérente, **alignée à 100 % avec Bamadaba et le CBR**, non ambiguë pour le TAL et les apprenants. | Très pragmatique : distingue clairement l'usage grand public de l'usage savant/pédagogique. |
| **Limites majeures** | Ambiguïtés hors contexte (697 paires minimales) ; difficile pour les apprenants et les modèles IA peu entraînés. | **Ambiguïté structurelle** entre « ton haut » et « mot non tonalisé / oubli / emprunt » ; non standardisée en TAL. | Visuellement dense (surtout avec l'apostrophe d'article tonal) ; exige un apprentissage pour être écrite sans faute. | Ne résout pas l'ambiguïté de l'article tonal ni des composés complexes pour un parseur automatique. |

---

## 3. Analyse approfondie : Marquer le ton haut (`á`) ou seulement le ton bas (`à`) ?

La question d'un marquage asymétrique (ne noter que le ton bas `à` comme chez Bailleul, et laisser le ton haut nu `a`) revient régulièrement car elle semble offrir un compromis élégant. L'analyse linguistique et informatique montre toutefois que **le marquage bilatéral (`á` + `à`) est nettement supérieur dès lors qu'on décide de tonaliser un texte**.

### 3.1. Sur le plan linguistique et lexicographique
- **L'illusion de l'économie** : si le ton haut n'est pas marqué, un mot sans accent (ex. `ba`, `kɔrɔ`, `sara`) devient **structurellement ambigu** : s'agit-il d'un mot à ton haut (`bá` « mère », `sára` « informer »), d'un mot grammatical atonal, d'un emprunt non adapté, ou d'un oubli de saisie ?
- **Rupture avec l'écosystème Bamadaba / CBR** : le dictionnaire Bamadaba lui-même — bien que basé historiquement sur le dictionnaire de Charles Bailleul — a **abandonné** la convention « ton bas seul » au profit du marquage bilatéral (`á` / `à`) défini dans Konta & Vydrin (2014). Adopter le système Bailleul nous couperait de la plus grande base lexicale ouverte du bambara (~13 365+ lexèmes).
- **Cas des composés et préfixes** : dans le système CBR, l'absence de marque sur la seconde partie d'un verbe préfixé (`lábiri`) signifie explicitement que la base est à ton haut, par contraste avec `ládòn` (base à ton bas). Ce mécanisme n'est lisible que si le lecteur sait que la première syllabe porte *toujours* son ton explicite.

### 3.2. Lisibilité humaine (grand public vs apprenants)
- **Locuteurs natifs maliens** : comme le soulignent Dumestre (2014) et Konta & Vydrin (2014), les lecteurs maliens lisent couramment le bambara **sans aucun ton** (le contexte, la segmentation correcte des composés et la ponctuation suffisent dans la quasi-totalité des cas). Qu'on mette uniquement des accents graves ou des graves + aigus, les deux paraissent inhabituels en lecture grand public.
- **Apprenants, diaspora et francophones** : les accents aigus (`é`, `á`) et graves (`è`, `à`) sont familiers, mais le risque de confusion avec le français existe si un seul accent est utilisé (un francophone lit souvent `e` nu comme neutre et `è` comme `ɛ`). Le marquage bilatéral (`á` / `à`) rend la convention tonale immédiatement explicite : « chaque mot porte son ton sur sa première syllabe ».

### 3.3. Fiabilité pour les LLM, la traduction IA et le TAL
- **Alignement direct avec les corpus** : le Corpus Bambara de Référence (CBR) et Bamadaba utilisent les diacritiques Unicode combinants (`U+0300` grave, `U+0301` aigu, `U+0302` circonflexe, `U+030C` haček). Travailler en marquage bilatéral permet un **lookup direct** dans Bamadaba et une lemmatisation fiable.
- **Asymétrie de conversion (propriété clé en ingénierie)** :
  - `CBR bilatéral (á/à) → Officiel sans tons` est une **projection déterministe sans erreur** (simple suppression des diacritiques tonals, en préservant `á` 2PL).
  - `Ton bas seul (à) → CBR bilatéral` est **non trivial** (il faut distinguer les vrais tons hauts des mots non marqués/emprunts/erreurs).
  - `Sans tons → Tonalisé` est un problème de désambiguïsation complexe (697 paires minimales).
- **Bruit de saisie** : dans un pipeline IA ou un glossaire collaboratif, le marquage bilatéral permet une **validation automatique** immédiate : tout lexème bambara dépourvu d'accent sur sa première voyelle est signalé comme manquant ou non vérifié. Avec le marquage du ton bas seul, une erreur d'omission d'accent grave transforme silencieusement un mot bas en mot haut !

---

## 4. Propositions de profils concrets à arbitrer

Plutôt que d'opposer un seul format à tous les usages, Konta & Vydrin (2014, § 46) rappellent l'exemple de l'arabe (voyelles brèves dans les dictionnaires/manuels, absentes de la presse) et du russe (accent tonique). Nous pouvons arbitrer entre **trois profils** (ou les combiner dans une architecture à double couche).

### Profil A — Officiel malien (notation tonale minimale)
- **Règles** : aucun ton marqué, sauf `á` (pronom 2PL) vs `a` (3SG). Voyelles `ɛ`, `ɔ` et nasale `ɲ` respectées (orthographe officielle).
- **Usage idéal** : interface utilisateur (UI) grand public de Malijob, boutons, menus, annonces publiées, SEO.

### Profil B — « Tonalité allégée » (hybride CBR / Dumestre)
- **Règles** :
  - Marquage **bilatéral (`á` / `à`)** sur la 1re voyelle des mots (et sur les préfixes/bases basses des verbes composés).
  - **Pas d'apostrophe d'article tonal (`'`)** ni de `-ẃ` (trop lourds visuellement pour des non-linguistes).
  - Pas de tons sur les noms propres ni sur les marques prédicatives monosyllabiques (sauf `kà` infinitif et `á` 2PL).
- **Usage idéal** : glossaires métiers, fiches pédagogiques, mode « aide à la lecture / prononciation » dans une application.

### Profil C — Standard CBR / Bamadaba complet
- **Règles** : toutes les règles de Konta & Vydrin (2014) / Vydrin (2022), incluant `á`, `à`, `â`, `ǎ`, l'article tonal `'`, le pluriel `-w` / `-ẃ`, et la segmentation morphologique CBR.
- **Usage idéal** : base de données lexicale interne, corpus d'entraînement / évaluation pour la traduction IA, dictionnaires.

### Recommandation d'architecture (double couche)
> **Stocker et annoter en Profil C (CBR complet) côté données/IA**, et **dériver automatiquement le Profil A (officiel sans tons)** pour l'affichage grand public sur Malijob (avec possibilité d'exposer le Profil B dans un mode glossaire/apprenant).

---

## 5. Exemples concrets comparés

### 5.1. Paires minimales et lexique utile (emploi, formation, interface)

| Sens (français) | Profil A (Officiel minimal) | Bailleul (ton bas seul) | Profil B (Tonalité allégée) | Profil C (CBR complet) |
| :--- | :--- | :--- | :--- | :--- |
| travail / place de danse | baara / bara | baara / bara | **báara** / **bára** | **báara** / **bára** |
| salaire / informer | sara / sara | **sàra** / sara | **sàra** / **sára** | **sàra** / **sára** |
| chercher / ami | ɲini / ɲin | ɲini / **ɲìn** | **ɲíni** / **ɲìn** | **ɲíni** / **ɲìn** |
| école / apprentissage | kalanso / kalan | kalanso / kalan | **kálanso** / **kálan** | **kálanso'** / **kálan'** |
| préparer, réparer | labɛn | la**bɛ̀n** | **lábɛ̀n** | **lábɛ̀n** |
| envoyer, faire entrer | ladon | la**dòn** | **ládòn** | **ládòn** |
| vous (2PL) / il, elle (3SG) | **á** / a | a / **à** | **á** / **à** | **á** / **à** |

### 5.2. Phrases d'interface web et d'annonces (contexte Malijob)

1. **« Cherchez un travail ici »** (CTA / barre de recherche)
   - **Profil A (Officiel)** : *Á ka baara ɲini yan.*
   - **Bailleul (bas seul)** : *A kà baara ɲini yàn.*
   - **Profil B (Allégé)** : *Á kà báara ɲíni yàn.*
   - **Profil C (CBR complet)** : *Á kà báara' ɲíni yàn.*

2. **« Il n'y a pas d'offre d'emploi ici » vs « L'offre d'emploi n'est pas ici »**
   - **Profil A (Officiel)** : *Baaraɲini tɛ yan.* (identique dans les deux cas)
   - **Profil B (Allégé)** : *Báaraɲini tɛ yàn.* (identique dans les deux cas)
   - **Profil C (CBR complet)** : *Báaraɲini tɛ́ yàn.* (« pas d'offre ») vs *Báaraɲini' tɛ́ yàn.* (« l'offre n'est pas ici »)

3. **« Les jeunes qui cherchent une formation peuvent s'inscrire »**
   - **Profil A (Officiel)** : *Kanbelenw minnu bɛ kalan ɲini, olu bɛ se ka u tɔgɔ sɛbɛn.*
   - **Profil B (Allégé)** : *Kànbelenw mínnu bɛ kálan ɲíni, òlú bɛ sé kà ù tɔ́gɔ sɛ́bɛn.*
   - **Profil C (CBR complet)** : *Kànbelenw mínnu bɛ́ kálan' ɲíni, òlú bɛ́ sé kà ù tɔ́gɔ' sɛ́bɛn.*

---

## 6. Décisions validées (Standard unifié : Profil C — CBR / Konta & Vydrin)

Suite aux arbitrages du 26/11/2026, le **Profil C (CBR / Bamadaba / Konta & Vydrin 2014 / Vydrin 2022)** est retenu comme **standard unifié**, aussi bien pour les données/outils IA que pour l'affichage public (notamment Malijob) :

1. **Affichage public (Malijob & futurs projets)** : **Profil C (tonalisé complet)** retenu plutôt que le Profil A sans tons, afin de restituer toute la richesse et la subtilité du bamanankan au public. *(Une détonalisation déterministe vers le Profil A reste toujours possible techniquement si un canal spécifique l'impose.)*
2. **Marquage tonal bilatéral (`á` / `à`)** : **Abandon définitif de la convention « ton bas seul » (Bailleul)**. On applique le marquage bilatéral sur la 1re voyelle (et sur la base verbale à ton bas dans les composés/préfixés), garantissant 100 % de compatibilité avec **Bamadaba** et la détection automatique des oublis.
3. **Article tonal défini (`'`)** : **Conservé partout** (corpus TAL *et* affichage public), à la fois pour son utilité technique de désambiguïsation et pour la subtilité grammaticale qu'il apporte à la lecture (`mùso'` vs `mùso`).
4. **Voyelles ouvertes tonalisées (`ɛ́`, `ɛ̀`, `ɔ́`, `ɔ̀`) & Unicode** : **Conservées intégralement**, avec **normalisation Unicode NFC** systématique dans tous nos pipelines (ce qui précompose `á`/`à`/`é`/`è`/`í`/`ì`/`ó`/`ò`/`ú`/`ù` et conserve proprement les séquences combinantes `ɛ`+`U+0301`/`U+0300` et `ɔ`+`U+0301`/`U+0300`, qui n'ont pas de forme précomposée en Unicode).
5. **Prochaine étape** : rédiger la spécification opérationnelle (règles de rédaction + cas limites) et construire le **skill + outil CLI/IA de traduction et vérification** branché sur `bamadaba.sqlite`.
