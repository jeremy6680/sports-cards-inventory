# DECISIONS.md — Sports Cards Inventory

> Architectural and technical decisions log.
> Each entry documents a choice made, its rationale, and the alternatives considered.

---

## Decision Log

### [2026-03-11] — Extract dashboard JS into a dedicated static file

**Context:**
All JavaScript (Chart.js rendering, the interactive table IIFE, gain/loss toggle) lives
inside a single `<script>` block in `templates/index.html`. Prettier, configured to
format on save, reformats this block and corrupts it in two ways:
1. It breaks Jinja2 expressions split across lines (e.g. `{{ "%.2f"|format(...)\n}}`).
2. It reintroduces bugs in variable names containing special characters (e.g. `fmt€`).

**Decision:**
Extract all JavaScript into `static/js/dashboard.js`. The template will only keep a
small inline `<script>` to expose Jinja2 server-side values as `window.*` globals
(e.g. `window.AUTH_HEADER`, `window.ANALYSIS_DATA`), which the external file consumes.

**Rationale:**
- Prettier no longer touches JS (it's outside the Jinja2 template).
- The JS file can be linted and tested independently.
- Cleaner separation of concerns: Jinja2 renders data, JS handles interactivity.

**Alternatives considered:**
- Add `templates/` to `.prettierignore` — done as a short-term workaround, but doesn't
  address the underlying architecture issue.
- Disable Prettier format-on-save for `.html` files — fragile, not portable across
  team members or editors.

**Consequences:**
- `static/js/dashboard.js` becomes a required asset; must be included in Railway deploy.
- The inline `<script>` in `index.html` is limited to `window.*` assignments only —
  no logic, no Chart.js calls.

---

### [2026-03-11] — Expose AUTH_HEADER on window for cross-scope access

**Context:**
`AUTH_HEADER` was declared as `const` inside the main `<script>` block. The interactive
table IIFE (async arrow function) ran in a separate execution context and could not
access it, causing a `ReferenceError: AUTH_HEADER is not defined` at runtime.
All `/charts/*` and `/api/cards` fetch calls were silently failing.

**Decision:**
Declare `window.AUTH_HEADER` instead of `const AUTH_HEADER` so it is accessible
globally across all script blocks and async IIFEs on the page.

**Rationale:**
`const` declarations in a `<script>` block are scoped to that block's module-like
context. `window.*` assignments are the standard pattern for sharing values between
separate scripts in a non-module HTML page.

**Alternatives considered:**
- Consolidate all scripts into one block — viable, but still fragile under Prettier.
- Use `var` instead of `const` — `var` hoists to global scope, but is discouraged in
  modern JS and unclear in intent.

**Consequences:**
`window.AUTH_HEADER` is now a global. Acceptable given this is a single-user,
auth-protected internal dashboard with no untrusted third-party scripts.

---

### [2026-03-11] — Rename `fmt€` variable to `fmtEur`

**Context:**
The render helper for EUR-formatted values was named `fmt€`. The `€` character in a JS
identifier caused the Jinja2 template engine to misparse the line as an unterminated
template expression, producing a `SyntaxError: Missing initializer in const declaration`
that blocked the entire script block from executing.

**Decision:**
Rename `fmt€` to `fmtEur` throughout `index.html`.

**Rationale:**
While `€` is technically valid in a JS identifier (Unicode letters are allowed), it
triggers false positives in Jinja2's `{{ }}` scanner. Using ASCII-only identifiers
inside `<script>` blocks in Jinja2 templates is the safe, portable choice.

**Alternatives considered:**
- Escape the character — not straightforward in this context.
- Move JS out of the template — correct long-term solution, tracked in NEXT_STEPS.md.

**Consequences:**
ASCII-only identifiers must be used in all `<script>` blocks inside Jinja2 templates.

---

### [2026-03-10] — Exclude cards with no purchase price from gain/loss calculations

**Context:**
The "Biggest Losses" view was displaying a spurious entry at -$2977.46 corresponding
to a card whose purchase price is 0 (or not set). The calculation
`gain_loss = current_value - investment` was producing a fictitious loss equal to the
card's current value.

**Decision:**
In `top_cards_by_gain()`, filter out rows where `investment <= 0` before any
gain/loss calculation.

**Rationale:**
A card with no recorded purchase price cannot have a meaningful gain or loss.
Including it skews the ranking and reduces dashboard readability.

**Alternatives considered:**
- Replace missing prices with a default value (e.g. 0.01) — rejected, as this
  introduces invented data.
- Display these cards with a "missing price" indicator — relevant for the future,
  but out of scope for now.

**Consequences:**
Cards without a purchase price are silently excluded from gain/loss rankings.
Monitor in case legitimate cards are incorrectly excluded due to upstream data
cleaning issues.

---

### [2026-02-16] — Keep config.py as a credential-free configuration layer

**Context:**
`config.py` originally contained hardcoded fallback values for `GOOGLE_SHEET_ID` and
`GOOGLE_API_CREDENTIALS_FILE`, which exposed sensitive credentials in a committable file.

**Decision:**
Remove all hardcoded defaults from `config.py`. Environment variables must come
exclusively from `.env` (local) or Railway env vars (production). If a variable is
missing, the app fails explicitly.

**Rationale:**
`.env` is the single source of truth for credentials. `config.py` acts as a clean
import layer — no secrets, no defaults. This keeps `config.py` safely committable
while enforcing proper secret management.

**Alternatives considered:**
- Delete `config.py` entirely and use `os.getenv()` directly in `data_loader.py` —
  rejected, as it would scatter env var access and risk leaking defaults into
  application code.
- Add `config.py` to `.gitignore` — rejected as unnecessarily complex; cleaner to
  just strip the hardcoded values.

**Consequences:**
The app fails clearly if required env vars are missing. A `.env.example` template
must be kept up to date for onboarding.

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
