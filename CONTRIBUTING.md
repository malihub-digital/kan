# Contribuer à Kan (`ߞߊ߲`)

Merci de votre intérêt pour **Kan** ! Ce projet vise à construire une référence ouverte, rigoureuse et vivante pour le **bamanankan** (en orthographe latine tonale Profil C et en **N'Ko malien**).

Toute contribution est la bienvenue, que vous soyez **locuteur natif, linguiste, auteur N'Ko, traducteur ou développeur**.

---

## Comment contribuer (sans maîtriser Git)

Vous pouvez contribuer directement depuis l'interface web de GitHub :

1. **Enrichir la base des noms propres** (villes, communes, patronymes, pays, institutions, personnalités) :
   - Ouvrez une Issue avec le modèle **« Nouveau nom propre »**.
   - Indiquez la forme en français, en bambara latin (avec tons si connus) et en N'Ko.
2. **Signaler une erreur ou proposer une règle linguistique** :
   - Ouvrez une Issue avec le modèle **« Règle linguistique »**.
   - Donnez un exemple concret (phrase source, rendu actuel, rendu attendu et justification).

---

## Comment contribuer via Pull Request (Git)

### 1. Modifier `data/noms_propres.tsv`

- Encodage **UTF-8**, normalisation **Unicode NFC**, séparateur **tabulation (`\t`)**.
- Colonnes obligatoires : `fr`, `bambara_latin`, `nko`, `categorie`, `sous_categorie`, `notes`.
- La colonne `nko` contient le nom propre **brut** (sans guillemets `'...'` ; l'encadrement optionnel par single quotes est généré automatiquement à la compilation).
- Après modification, vérifiez que la compilation SQLite réussit sans erreur :
  ```bash
  python3 scripts/build_noms_propres_db.py
  python3 scripts/noms_propres_lookup.py --stats
  ```
- Ne commitez **pas** le fichier généré `build/noms_propres.sqlite`.

### 2. Améliorer les scripts (`scripts/`)

- Privilégiez la bibliothèque standard Python 3.10+ (zéro dépendance externe pour les outils CLI).
- Ne mettez aucun chemin absolu local dans le code.
- Testez vos modifications sur des phrases réelles (y compris cas limites : élisions, tons composés, chiffres/FCFA, BiDi).

### 3. Enrichir la documentation (`docs/`) ou les prompts (`prompts/`)

- Citez vos sources lorsque vous documentez un arbitrage linguistique (CBR, Bamadaba, Konta & Vydrin, usage malien attesté).
- Respectez la distinction claire entre **usage malien (bamanankan)** et *Kángbɛ* guinéen.

---

## Licences des contributions

En soumettant une contribution à ce dépôt, vous acceptez qu'elle soit publiée sous :
- **MIT** pour le code (`scripts/`),
- **CC BY-SA 4.0** pour les données, la documentation et les prompts (`data/`, `docs/`, `prompts/`).

Merci de respecter également notre [Code de conduite](./CODE_OF_CONDUCT.md).
