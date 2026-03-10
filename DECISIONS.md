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
