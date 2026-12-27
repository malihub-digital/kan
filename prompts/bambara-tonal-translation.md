---
name: bambara-tonal-translation
description: Traduction, révision et vérification du bambara (bamanankan) en orthographe latine tonale moderne (Profil C — CBR / Bamadaba / Konta & Vydrin 2014 / Vydrin 2022). À utiliser obligatoirement pour toute traduction français ↔ bambara latin (notamment Malijob et projets malibub-digital).
---

# Traduction & Orthographe Tonale du Bamanankan (Standard CBR / Profil C)

Ce skill encadre la production et la vérification de textes en **bambara latin tonalisé** selon le standard moderne du **Corpus Bambara de Référence (CBR)**, de **Bamadaba**, de **Konta & Vydrin (2014)** et de **Vydrin (2022)**.

> **Ressources du dépôt** :
> - Vérificateur & lookup CLI : `scripts/bamadaba_check.py`
> - Synthèse des règles & arbitrages : `docs/synthese-orthographe-tonale.md`
> - *(Optionnel)* Base lexicale Bamadaba SQLite locale via `KAN_BAMADABA_DB` ou `--db`

---

## 1. Règles orthographiques obligatoires (Profil C — CBR complet)

1. **Alphabet & voyelles ouvertes** :
   - Utiliser les 7 voyelles (`a, e, ɛ, i, o, ɔ, u`) et les consonnes standard (`ɲ`, `ŋ`).
   - Voyelles longues doublées (`aa, ee, ɛɛ, ii, oo, ɔɔ, uu`).
   - Nasalité vocalique notée par `-n` après la voyelle (`dún`, `sɛ́bɛn`). Conserver la double nasale devant `-ntan` / `-nci` (`sènntan`, `kùnntan`).
   - **Normalisation Unicode NFC stricte** : précomposés pour `á/à/é/è/í/ì/ó/ò/ú/ù`, et séquences combinantes (`U+0301` aigu / `U+0300` grave) pour `ɛ́, ɛ̀, ɔ́, ɔ̀`.

2. **Marquage tonal bilatéral sur la première syllabe** *(abandon de la convention Bailleul « ton bas seul »)* :
   - **Ton haut** : accent aigu (`á`) sur la 1re voyelle (`bála` « balafon », `só` « maison », `báara` « travail »).
   - **Ton bas / ascendant** : accent grave (`à`) sur la 1re voyelle (`bàla` « porc-épique », `sò` « cheval », `mùso` « femme »).
   - **Ton haut + bas flottant** : circonflexe (`â`) uniquement pour le petit inventaire lexical : `jɔ̂n`, `bî` (dizaine), `yɛ̀rɛ̂`, `nê`, `ê`, `àlê`, `ô`, `mînkɛ́`.
   - **Caron (`ǎ`)** : exceptionnel (classes tonales minoritaires, ex. `fàbúrěmá`).

3. **Verbes à préfixes & composés** :
   - Marquer le ton sur le préfixe (ou la base nominale) **et** sur la 1re syllabe de la base verbale **uniquement si celle-ci est à ton bas** :
     - Base basse : `ládòn` (faire entrer), `lábɛ̀n` (préparer), `màmìnɛ` (réserver), `kùnkɔrɔtà` (honorer).
     - Base haute : `lábiri` (abaisser), `màdeli` (prier) — pas de second accent.

4. **Compacité tonale & soudure des mots** :
   - **Nom + Nom déterminatif (compact)** → **collé**, un seul ton sur la 1re voyelle : `báaraɲini` (recherche d'emploi), `mùsokun` (femme dynamique).
   - **Nom + Nom génitif inaliénable (non-compact)** → **séparé**, chacun garde son ton : `mùso' kùn'` (la tête de la femme).
   - **Nom + Adjectif / Participe** → **séparé** ; si compact, ton sur le nom seul (`sò bilen'`, `dùgu kura'`).
   - **Redoublements** : non-motivés **collés** (`sɔ̀gɔsɔgɔ` tousser) ; motivés (pluriaction/distributif) avec **trait d'union** (`bòli-bòli`, `kélen-kélen`).

5. **Article tonal défini (`'`) & pluriel (`-w` / `-ẃ`)** :
   - **Conserver l'apostrophe finale (`'`)** pour l'article tonal défini (`mùso' tɛ́ yàn` « la femme n'est pas ici » vs `mùso tɛ́ yàn` « il n'y a pas de femme ici »).
   - **Pluriel** : `-w` par défaut (défini dans 99,99 % des cas : `mùsow`, `báaraw`) ; accent aigu `-ẃ` uniquement en l'absence d'article tonal.

6. **Mots grammaticaux & pronoms** :
   - Toujours distinguer `à` (3SG) et `á` (2PL), et marquer l'infinitif `kà`.
   - Les marques prédicatives et postpositions monosyllabiques (`bɛ́`/`bɛ`, `tɛ́`/`tɛ`, `yé`/`ye`, `ná`/`na`, `lá`/`la`, `mà`/`ma`) peuvent être tonalisées selon Bamadaba (recommandé en Profil C).

7. **Valence des verbes ditransitifs (éviter les calques COD/COI du français)** :
   - En français, les pronoms clitiques (*vous montrer, vous dire, vous donner, leur envoyer*) masquent la différence entre COD et COI. En bambara (SOV), **l'objet direct (chose) se place avant le verbe**, et **le destinataire après le verbe avec sa postposition** :
     - **Montrer X à Y** : `X jìra Y lá` — ✅ `Án bɛ́nà à jìra áw lá` (*nous allons vous le montrer*), ❌ `Án bɛ́nà áw jìra` (*nous allons vous exhiber*).
     - **Dire X à Y** : `X fɔ́ Y yé` (`à fɔ́ áw yé`).
     - **Donner X à Y** : `X dí Y mà` (`à dí áw mà`).
     - **Envoyer X à Y** : `X cí Y mà` (`à cí áw mà`).

8. **Définitions, ordre SOV, temps, cause & tournures idiomatiques (validées terrain Mali)** :
   - **Définitions pédagogiques** : préférer **`Ò yé [définition] dè yé`** (N'Ko : `ߏ߬ ߦߋ߫ ... ߘߋ߬ ߦߋ߫`) au singulier générique (`dùgukolo bála kɔ́rɔtalen`, et non `kɔ́rɔtalenw`).
   - **Passif direct & relatifs spatiaux** : exploiter le passif direct (`nákɔfɛnw bɛ́ túru mín kàn`, `dùgukolo sɛ̀nɛlen' tɛ́ mɛ́rɛnkɛ hábada`, `fúra júunsalaka má kɛ́ à lá`) et les postpositions précises (`cɛ́ lá`, `mín kàn`, `mín kɔ́nɔ`).
   - **Ordre SOV avec `tó` & démonstratif encadrant** : garder `[Nom + Adjectif]` avant le verbe (`kà dùgukolo' ɲɛ́nama tó`, et non `tó ɲɛ́nama`) ; employer **`nìn [Nom] nìn`** (`Nìn kɛ́cogo nìn`) pour insister sur un référent déjà introduit.
   - **Titres d'étapes & opposition tonale `lá-` / `là-`** : sans `kà`, un verbe transitif est un impératif (`Yɔ́rɔ' lábɛ̀n`), tandis que le ton bas forme le nom (`Yɔ́rɔ' làbɛn`). Homogénéiser les titres d'étapes à l'infinitif avec **`Kà`** (`Kà yɔ́rɔ' lábɛ̀n`).
   - **Conditionnelle d'instruction (`ní ...`) & transitivité** : après `ní ...` dans une consigne, employer l'impératif direct (`Ní dùgukolo' jàlen dòn, à sɔ́n`), toujours expliciter le COD devant un verbe transitif (`kà dùgukolo sèn`), et utiliser `ɲɔ̀gɔn ná` pour « environ ».
   - **Faux-amis de registre** : ne pas employer `dèli` (*supplier / prier*) pour un simple *« demander »* → préférer **`ɲìninka`** ou **`ɲíni ... fɛ̀`**. Pour *« corriger (une erreur / un texte) »*, préférer **`látilen`**. Pour *« circuler »*, adapter au sujet : **à pied** = **`tàgama` / `tàama`**, **véhicule** = **`bòli`**, **liquide / eau / sève** = **`wòyo`** (❌ jamais `tàgama` pour l'eau).
   - **Comparatif, temps & cause** :
     - **Comparatif** : **`ká fìsa ni [X] yé [domaine] lá`** (`Nìn kɛ́cogo nìn ká fìsa ni kɔ̀rɔlen yé sùman sɔ̀rɔli lá`).
     - **État résultant** : participe `-len/-nen` + `dòn` (`Ní dùgukolo' jàlen dòn, à sɔ́n`).
     - **« Avant de… »** : éviter `sánì` / `yánì` (ambiguïté avec *« plutôt que de »*) ; privilégier l'ordre chronologique **`... fɔ́lɔ, kà sɔ̀rɔ kà ...`**.
     - **« Après avoir… »** : **`Ní [sujet] [accompli] kà bán...`** (`Ní táamasiraw sènna kà bán...`).
     - **« Parce que… »** : **`bàri`** (`Bàri dùgukolo' bálolen bɛ́ tó`).
   - **Relatives longues (`mín ... ò ...`)** : privilégier la tournure passive fluide (`Dùgukolo mín bɛ́ sèn táamasiraw kɔ́nɔ, ò bɛ́ jɛ́nsɛn ntùgunw kàn`).
   - **Possession aliénable (`ká`) vs inaliénable (directe)** :
     - Parties constitutives & relations inaliénables → juxtaposition directe **sans `ká`** (`jíri díliw` *les racines de la plante*, `ntùgun dá` *le bord de la planche*, **`án Máa` / `áw Máa`** *notre/votre Seigneur*).
     - **Tournures validées** : `fó n'á kɛ́ra [X] yé` (*sauf si c'est / de manière…*), `nìn nùnun ná` (*parmi ceux-ci*), contractions **`k'à`** (`kà à`) et **`y'à`** (`yé à`), **`dálasɔsɔ`** (ton haut sur `dá-`). Pronom 3PL = **`ù`** / **`òlu`** (jamais `àlu` qui est 2PL en maninka/dioula).
     - Biens possédés (aliénable) → **`ká` obligatoire** (`áw ká nákɔfɛnw` *vos légumes* ; ❌ `áw nákɔfɛnw` = *« vous, les légumes »*).
   - **Registre des guides pratiques & unités de mesure** :
     - Toujours s'adresser au lecteur avec **`áw`** (vous collectif).
     - Placer l'unité **avant** le chiffre : en latin, garder les abréviations standard (`cm 10 fó 20`, `m 10 × cm 75`, sans transcrire `santimɛtiri`) ; en N'Ko, utiliser les unités natives (`ߜߟߊ߬ߗߡߍ߬ߘߋ߲ ߁߀ ߝߏ߫ ߂߀`, `ߜߟߊ߬ߜߟߊ ߁߀`).
     - **Pourcentages, fractions & cotes techniques** : écrire le pourcentage ou la fraction en mots suivi du chiffre entre parenthèses — **50 %** = `tìlancɛ (50 %)` ou `kɛ̀mɛsarada lá bí dúuru (50 %)`, **X %** = `kɛ̀mɛsarada lá [X] (X %)` (ex. `kɛ̀mɛsarada lá mùgan (20 %)`), **1/3** = `tìla sàbanan kélen (1/3)`. Conserver les cotes de plomberie/quincaillerie telles quelles (`tiyo 32 mm`, `rakɔri 40/32`).
   - **Excès, manque, évitement, obligation & cause positive (guides techniques)** :
     - **Postposition `mà` vs `lá` après adjectifs d'évaluation / excès / convenance** : avec `ká cá` (trop/beaucoup), `ká dɔ́gɔ` (trop peu), `ká ɲì` (bon), `ká júgu` (mauvais), `ká gɛ̀lɛn` (difficile), `ká nɔ̀gɔn` (facile), `ká bòn` (trop grand), `bɛ́ bɛ̀n` (convenir), le complément « **pour X / envers X** » prend **`mà`** (et ❌ jamais `lá`, qui reste locatif/domaine) — ex. `Jí' ká cá kójugu sɛ̀nɛfɛn' mà` (*l'eau est en excès pour la plante*), `À ká ɲì dùgukolo' mà`.
     - **Omettre « module » (`Kàlansen`)** : ne pas traduire « module » par `Kàlansen` dans les titres ; dans le texte, l'omettre ou utiliser **`yàn`** / **`yànɔ`** (*ici*) ou **`nìn kɔ́nɔ`** (`ߣߌ߲߬ ߞߣߐ߫`, *dans ceci*) — ❌ jamais `yàn kɔ́nɔ`.
    - **Formules d'introduction pédagogiques (« Découvrez… »)** : ne pas traduire *« Découvrez… »* par `Áw k'à dɔ́n...` (trop sec/impératif). Varier parmi ces formules validées (avec **virgule de respiration** avant la subordonnée) :
      - **Invitation collective (« Voyons / regardons ensemble »)** — toujours avec **`Án`** (1PL, ❌ pas `Áw k'à lájɛ`) :
        - `Án k'à lájɛ ɲɔ̀gɔn fɛ̀, mùn dè bɛ́ [X] kɔ́nɔ.` (*Regardons ensemble ce qu'il y a dans [X]* — `mùn` interrogatif = ton bas).
        - `Án k'à lájɛ fɛ́n mín bɛ́ [X] kɔ́nɔ.` (ou variante orale `mún`, relatif = ton haut).
        - `Án k'à lájɛ [X] bɛ́ báara kɛ́ cógo mín ná.`
      - **Promesse pédagogique (« Ici, nous allons vous montrer / vous allez apprendre »)** :
        - `Yàn, án bɛ́nà à jìra áw lá, fɛ́n mín bɛ́ [X] kɔ́nɔ.` (ou `Yànɔ, ...`).
        - `Yàn, áw bɛ́nà [X] kàlan.` (ou `Yànɔ, ...`).
      - **Avec `Áw` (2PL)** — préférer le futur d'ouverture **`Áw bɛ́nà à yé`** (*vous allez voir*) avec virgule de respiration :
        - `Áw bɛ́nà à yé yàn, [proposition].`
     - **« Trop » / « pas assez »** : **`kójugu`** (`Ní dùgukolo' jàlen dòn kójugu, à sɔ́n`) et **`má bɔ́likɛ`** (`Ní jí má bɔ́likɛ, sùma bulu bɛ́ jà`).
     - **« Éviter que [X] ne [Y] »** : **`kà [X] bàli kà [Y]`** (`Ò bɛ́ liliw bàli kà tɔ̀li`).
     - **« Il faut / on doit »** : les 3 formes sont valides selon l'insistance : **`à ká kán kà [verbe] dè`** (ou `kà kɛ́ [adj] yé`), **`fɔ́ [sujet] kà [verbe] dè`**, et **`wájibi dòn [sujet] kà [verbe]`** (sans `dè`/`yé` final avec `wájibi dòn`).
     - **« Grâce à » (cause positive technique)** : privilégier la mise en relief verbale **`Kà [action], ò dè bɛ́ [résultat]`** (`Kà bín kɛ́ kà dùgukolo' dátugu, ò dè bɛ́ súmaya màra`) ; `sàbabu lá` reste correct mais moins fluide en contexte technique.
   - **Glossaire maraîchage validé (Campus Nakobio)** :
     - *Maraîchage bio-intensif* : **`súnkunma sɛ̀nɛ fànkama`** (`ߛߎ߲߯ߞߎ߲ߡߊ ߛߍ߬ߣߍ ߝߊ߲߬ߞߊ߬ߡߊ`)
     - *Planche de culture* : **`ntùgun`** (garder la nasalisation initiale) | *Passe-pied* : **`sèntɛmɛsira`** | *Sol vivant* : **`dùgukolo bálolen`** (verbe `bálo`) | *Humidité* : **`súmaya`**
     - *Compost* : **`nɔ́gɔ`** (ton haut) / *Compost mûr (actif)* : **`nɔ́gɔ mɔ̀len`** | *Compostière* : **`nɔ́gɔ mɔ̀lan`** / **`nɔ́gɔ dìlannan`** | *Paillage* : **`bín-datugu`** (ton haut `bín` = herbe/paille)
     - *Pépinière* : **`fálɛn-yɔrɔ`** (si `sìɲɛdonni` est utilisé en N'Ko, toujours l'expliciter ou ajouter `(fálɛn-yɔrɔ)` entre parenthèses) | *Bactéries / micro-organismes* : **`fɛ́n-ɲɛnama misɛnmanw`**
     - *Plante* : **`sùma`** (pl. `sùmaw` — ne pas utiliser `túru` qui signifie *repiquer / piquet*) | *Semer (graines) / Semis direct* : **`kà kìsɛw dán`** | *Jeunes plants* : **`sùma fínitiniw`** | *Repiquer / transplanter* : **`kà túru`** | *Rotation / alternance des cultures* : **`sɛ̀nɛfɛnw fàlen-fàlen`**
     - *Irrigation* : *aspersion* = **`fùnfùnni sɔ̀nni`**, *goutte-à-goutte* = **`tònintòninni`**, *inondation* = **`sɔ̀nni ni wòyoli`**, *arrosoir* = **`nákɔsɔnnan`**
     - *Matériel d'irrigation / plomberie (approche pragmatique terrain)* : **`tiyo`** (tuyau), **`vani`** (vanne), **`rakɔri`** (raccord), **`asipɛrisɛri`** (asperseur)
     - *Environnement & gestion* : *érosion et lessivage* = **`kòli ni cɛ̀li`**, *environnement* = **`sìgida`**, *planification* = **`bólodali`**
     - **Faux-ami « hivernage »** : en Afrique de l'Ouest, *hivernage* = **saison des pluies** → **`sàmiɲa tùma`** (❌ jamais `nɛ̀nɛtuma` qui signifie *saison froide*).

9. **Patrons du bambara parlé au Mali (validés sur 45 750 paires humaines Bayɛlɛmabaga / CBR)** :
   > *Note* : Les corpus parallèles tiers (ex. Bayɛlɛmabaga / CBR) ne sont pas redistribués dans ce dépôt mais peuvent être consultés localement selon leurs licences respectives.
   - **« Sans + infinitif / sans que »** : ne pas calquer de préposition ; employer **`k'à sɔ̀rɔ [sujet] tɛ́ / má [verbe]`** (*« alors qu'il ne… »*) — ex. `ù bɛ́ fìlɛli kɛ́ k'à sɔ̀rɔ ù tɛ́ yéli kɛ́` (*ils voient sans voir*).
   - **« Ne … plus » / « Ne … jamais »** : placer **`bìlen`** ou **`tùgun`** en fin de proposition négative (`tɛ́ ... bìlen`, `tɛ́nà ... tùgun`), ou **`bánna`** pour l'épuisement ; placer **`hábada` / `ábada`** pour « jamais » (`À tɔ́gɔ tɛ́ tùnu ábada`).
   - **« Après avoir / après que »** : en plus de `Ní ... kà bán`, le bambara malien courant emploie **`[participe -len/-nen] kɔ́`** (`délili kɛ́len kɔ́` *après avoir prié*) ou l'enchaînement **`... ò kɔ́ ...`** (*après cela*).
   - **« Même si / bien que / malgré »** : **`hàli ní [proposition]`**, souvent repris dans la principale par le marqueur de contraste **`kɔ̀ni`** (*quant à, en tout cas*).
   - **« Pour que / afin de / à l'abri de »** : **`wálasa [sujet] kà [verbe]`** (affirmatif) et **`wálasa [sujet] kánà [verbe]`** (but négatif — ex. `gɔ̀ngɔn ni sànji kán'ù sɔ̀rɔ` *à l'abri de la poussière et de la pluie*).
   - **« Sinon / autrement » & « Alors »** : **`n'ò tɛ́`** (très naturel pour les avertissements) et **`ò tùma`** (reprise d'une condition `ní ...`).
   - **« Parce que / car »** : **`bàri`** et **`sàbu`** (très courants à l'oral au Mali), **`bàwo`** / **`kàtugu`** (registre écrit/soutenu).
   - **« Il y a » existentiel** : supprimer le « il » impersonnel → **`[Sujet] bɛ́ yèn`** (*il y a quelqu'un* = `mɔ̀gɔ bɛ́ yèn`), **`[Sujet] bɛ́ [lieu]`**, ou **`[Sujet] ká cá`** (*il y a beaucoup de…*).
   - **« C'est … qui / que »** : pas de clivée lourde ; garder l'ordre SOV et poser **`dè`** juste après le constituant mis en relief (`Nê dè y'à wólo` *c'est moi qui l'ai enfanté*).
   - **Modaux, habitudes & verbes courants du malien parlé** :
     - *Savoir + infinitif* (capacité pratique) : **`bɛ́ sé kà [verbe]`** (`í bɛ́ sé k'à kàlan` *tu sais le lire*) ou **`à kɛ́cogo bɛ́ [sujet] bólo`** — ❌ jamais `dɔ́n kà`.
     - *Avoir besoin de* : **`[sujet] màgo bɛ́ [X] lá`** (`áw màgo bɛ́ nìn bɛ́ɛ lá`).
     - *Faire attention à / prendre garde* : **`kà [réfléchi] jànto [X] lá`** (`í k'í jànto síni ná`) ou **`kà [réfléchi] kɔ̀lɔsi`**.
     - *Avoir l'habitude de* : **`bɛ́ tó kà [verbe]`** ou **`dèlila kà [verbe]`**.
     - *Essayer / s'efforcer de* : **`kà [réfléchi] jìja kà [verbe]`**.
     - *Permettre de* : supprimer le verbe-écran français et faire de la cause le sujet direct du verbe d'action (`Sì kuntaalajan dè bɛ́ mɔ̀nɛ bɔ́`).
     - *Gérondif (`en + -ant`)* : enchaînement verbal simple par **`kà [verbe]`** (`ù bɛ́ tùgu ɲɔ̀gɔn kɔ́ kà bòli` *se suivent en courant*).
   - **Comparatif, indéfinis & comparaison** :
     - *Plus [adj] que [X]* : **`ká [adj] [X] yé`** (court) ou **`ká [adj] kà tɛ̀mɛ [X] kàn`** (insistant).
     - *Personne ne* : **`mɔ̀gɔ sí tɛ́ / má`** · *Tout le monde / chacun* : **`bɛ́ɛ`** / **`mɔ̀gɔ bɛ́ɛ làjɛlen`** / **`bɛ́ɛ kélen-kélen`**.
     - *Comme* : **`í n'à fɔ́`** (très idiomatique à l'oral) ou **`ìko`**.
   - **Idiomes & idéophones expressifs maliens (validés sur *mali-pense.net* / Hymne & Charte du Mandé)** :
     - *Se mobiliser / s'engager* : **`kà [réfléchi] cɛ́ sìri`** · *S'entraider / au coude à coude* : **`kà bólo dí ɲɔ̀gɔn mà`** · *Être rassuré / en confiance* : **`hàkili látigɛ`** · *L'unique moyen de…* : **`ò sàbu dán yé [X] yé`**.
     - *Idéophones d'intensité* : **`péwu-péwu`** (*totalement*), **`háali`** (*vraiment très*), **`fɛ́wu`** (*pas du tout* en négation).

---

## 2. Workflow obligatoire de traduction & vérification

Pour **toute** traduction en bambara latin :

1. **Vérifier le vocabulaire clé** dans Bamadaba avant de traduire :
   ```bash
   python3 scripts/bamadaba_check.py lookup --fr "travail"
   python3 scripts/bamadaba_check.py lookup "baara"
   ```
2. **Rédiger la traduction** en respectant les 6 règles du Profil C ci-dessus.
3. **Passer obligatoirement le texte au vérificateur CLI** :
   ```bash
   python3 scripts/bamadaba_check.py check "Á kà báara' ɲíni yàn."
   ```
4. **Corriger** tout statut `UNTONED` ou `TONE_MISMATCH` signalé par le script, et vérifier manuellement chaque `UNKNOWN` (mot composé légitime, nom propre ou emprunt).
5. **Garantir la sortie en Unicode NFC** (`bamadaba_check.py normalize` si nécessaire).
