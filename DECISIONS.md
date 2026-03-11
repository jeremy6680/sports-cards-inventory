# DECISIONS.md — Sports Cards Inventory

> Architectural and technical decisions log.
> Each entry documents a choice made, its rationale, and the alternatives considered.

---

## Decision Log

### [2026-03-10] — Exclure les cartes sans prix d'achat des calculs gain/loss

**Context:**
La vue "Biggest Losses" affichait une entrée aberrante à -$2977.46 correspondant à une carte dont le prix d'achat est à 0 (ou non renseigné). Le calcul `gain_loss = current_value - investment` produisait donc une perte fictive égale à la valeur actuelle de la carte.

**Decision:**
Dans `top_cards_by_gain()`, filtrer les lignes où `investment <= 0` avant tout calcul de gain/loss.

**Rationale:**
Une carte sans prix d'achat renseigné ne peut pas avoir de gain ou perte significatif. L'inclure fausse le classement et nuit à la lisibilité du dashboard.

**Alternatives considered:**
- Remplacer les prix manquants par une valeur par défaut (ex. 0.01) — rejeté, car cela reste une donnée inventée
- Afficher ces cartes avec un indicateur "prix manquant" — pertinent à terme, mais hors scope pour l'instant

**Consequences:**
Les cartes sans prix d'achat sont silencieusement exclues des classements gain/loss. À surveiller si des cartes légitimes se retrouvent exclues à tort (problème de data cleaning en amont).

---

---

### [2026-03-11] — Refactor data_cleaning.py : COLUMN_MAP statique + colonnes dérivées

**Context:**
L'ancienne `get_column_mapping()` utilisait un heuristic matching fragile sur les noms de colonnes normalisés (ex. `'investiss' in col`). Cette approche provoquait plusieurs bugs silencieux :
- `Prix d'achat ($)` et `Prix d'achat (€)` produisaient tous les deux `prix_dachat` après normalisation → la colonne EUR était silencieusement écrasée par la colonne USD via `df.loc[:, ~df.columns.duplicated()]`
- `Plus-value estimée` → `plus_value_estimee` contient `value` → tentative de conversion numérique via keyword matching au lieu du parsing explicite
- `count_card_attributes()` comptait `notna()` indépendamment de la valeur, incluant des cellules vides ou avec un tiret

**Decision:**
1. Remplacer le heuristic matching par un `COLUMN_MAP` statique (dict `clé sémantique → nom normalisé exact`)
2. Ajouter `_rename_colliding_columns()` pour résoudre les collisions $ / € avant la déduplication
3. Parser les colonnes financières via une liste explicite, jamais via keyword matching
4. Ajouter `_rename_colliding_columns()` qui renomme `prix_dachat` en `prix_dachat_usd` / `prix_dachat_eur`
5. Ajouter des colonnes dérivées : `is_rookie` (bool), `is_graded` (bool), `is_numbered` (bool), `grader` (str), `grade_score` (float)
6. Supprimer la ligne de totaux (dernière ligne du Google Sheet) en filtrant les lignes sans `joueur` ni `sport`
7. Corriger `count_card_attributes()` pour utiliser `is_rookie`, `is_graded`, `is_numbered`

**Rationale:**
Un mapping explicite est déterministe, testable, et documenté. Si le nom d'une colonne change dans le sheet, on modifie une seule ligne dans `COLUMN_MAP`. Les colonnes dérivées enrichissent l'analyse sans ambiguïté sur la sémantique des données brutes.

**Alternatives considered:**
- Garder le heuristic matching et corriger les cas au cas par cas — rejeté, trop fragile à long terme
- Utiliser un schema de validation (Pandera, pydantic) — pertinent à terme, hors scope maintenant

**Consequences:**
- `get_column_mapping()` ne retourne plus `None` pour les clés connues dont la colonne existe dans le sheet
- `app.py` et `analysis.py` n'ont pas besoin d'être modifiés : les alias `price` et `value` sont maintenus
- Toute future colonne ajoutée au sheet doit être déclarée dans `COLUMN_MAP`

---

### [2026-03-11] — Suppression du filtre IQR dans top_cards_by_value()

**Context:**
`top_cards_by_value()` appliquait un filtre outliers `Q3 + 3×IQR` avant de classer les cartes par valeur. Ce filtre excluait exactement les cartes à forte valeur (PSA 10 rookies, T206, etc.) qu'on veut précisément afficher.

**Decision:**
Supprimer le filtre IQR. Filtrer uniquement les lignes avec `valeur_eur > 0` et non nulles.

**Rationale:**
Le filtre IQR est pertinent pour un histogramme de distribution (éviter qu'une carte à $500 écrase la lisibilité). Il n'a aucun sens pour un classement Top N — le but est d'afficher les meilleures cartes, pas de les masquer.

**Alternatives considered:**
- Garder le filtre IQR uniquement pour `/charts/value-distribution` (histogramme) — retenu, ce route garde son filtre
- Paramétrer le filtre IQR — rejeté, inutile dans ce contexte

**Consequences:**
Le Top 10 par valeur affiche maintenant les vraies meilleures cartes. Le filtre IQR reste en place dans `/charts/value-distribution` pour la lisibilité de l'histogramme.

---

## Entry Template

```
### [YYYY-MM-DD] — Title of the decision

**Context:**
Why this decision needed to be made.

**Decision:**
What was chosen.

**Rationale:**
Why this option was preferred over alternatives.

**Alternatives considered:**
- Option A — why it was rejected
- Option B — why it was rejected

**Consequences:**
What this decision implies going forward.
```
