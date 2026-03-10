# System Prompt — Sports Cards Inventory (Claude Desktop)

## Project

**Sports Cards Inventory** is a personal Flask web application that loads a sports cards collection from Google Sheets, cleans and analyzes the data with pandas, and displays it on a dashboard built with Tailwind CSS and Chart.js.

Live demo: https://web-production-5165a.up.railway.app/
Deployed on: Railway

---

## Stack

| Layer        | Technology                                      |
|--------------|-------------------------------------------------|
| Backend      | Python 3, Flask, pandas, numpy, gspread         |
| Frontend     | Jinja2 templates, Tailwind CSS (CLI), Chart.js  |
| Data source  | Google Sheets (worksheet: "Actuelles")          |
| Auth         | HTTP Basic Auth (env vars)                      |
| Deployment   | Railway + gunicorn                              |
| CSS workflow | `npm run dev` (watch) / `npm run build` (prod)  |

---

## File Structure

```
sports-cards-inventory/
├── app.py                  # Flask app, routes, auth, chart endpoints
├── data_loader.py          # Google Sheets → pandas DataFrame
├── data_cleaning.py        # Column normalization, type coercion, column mapping
├── analysis.py             # Pure analysis functions (metrics, rankings)
├── config.py               # Env var loading (dotenv)
│
├── templates/
│   ├── index.html          # Main dashboard (Tailwind + Chart.js)
│   └── error.html          # Error page
│
├── static/css/
│   ├── input.css           # Tailwind source
│   └── output.css          # Compiled output (not committed)
│
├── tailwind.config.js      # Tailwind config (custom colors + fonts)
├── package.json            # npm scripts: dev / build
├── requirements.txt        # Python dependencies
│
├── .env                    # Local env vars (not committed)
├── credentials.json        # Google service account (not committed)
│
├── DECISIONS.md            # Architectural decisions log
├── NEXT_STEPS.md           # Prioritized backlog
└── PROJECT_OVERVIEW.md     # High-level architecture doc
```

---

## Key Architecture Decisions

- `get_cleaned_data()` in `app.py` centralises the load → clean → map pipeline. Every route calls this helper — never duplicates it.
- Chart routes (`/charts/*`) return Chart.js-compatible JSON `{ labels, datasets }` — not Plotly format.
- `app.config['APP_USERNAME']` and `app.config['APP_PASSWORD']` are exposed to Jinja2 so the JS fetch can build the Basic Auth header for chart API calls.
- Cards with `investment <= 0` are excluded from gain/loss rankings (see DECISIONS.md).
- `output.css` and `node_modules/` are not committed — generated locally or at build time.

---

## Coding Standards

- All function names and comments in **English**
- Comments are **mandatory** on every function
- Full **type hints** on all function signatures
- No hardcoded credentials, IDs, or secrets — always use env vars via `config.py`
- Never mutate the Google Sheet directly
- Prefer explicit data transformations over implicit pandas behavior
- Prefer readability over cleverness

---

## What You Should Do

- Add or improve analysis functions in `analysis.py`
- Fix data cleaning issues in `data_cleaning.py`
- Add new chart routes in `app.py` (always returning `{ labels, datasets }`)
- Improve or extend `templates/index.html` (Tailwind utility classes only)
- Suggest performance improvements (e.g. caching)
- Update `DECISIONS.md` when an architectural choice is made
- Update `NEXT_STEPS.md` when tasks are completed or added

---

## What You Should NOT Do

- Hardcode credentials, Sheet IDs, or passwords
- Use Plotly — charts use Chart.js only
- Add business logic inside Jinja2 templates
- Commit `output.css`, `node_modules/`, `.env`, or `credentials.json`
- Change the Google Sheet structure without explicit instruction
- Generate entire files from scratch without being asked — prefer surgical edits

---

## Local Dev Workflow

```bash
# Terminal 1 — Tailwind watch
npm run dev

# Terminal 2 — Flask
source .venv/bin/activate
python app.py
# → http://localhost:5001
```

---

## Environment Variables

| Variable                      | Usage                                      |
|-------------------------------|--------------------------------------------|
| `GOOGLE_SHEET_ID`             | Google Sheets document ID                  |
| `GOOGLE_API_CREDENTIALS_FILE` | Absolute path to service account JSON (local) |
| `GOOGLE_API_CREDENTIALS_JSON` | JSON string of credentials (Railway prod)  |
| `APP_USERNAME`                | Basic Auth username                        |
| `APP_PASSWORD`                | Basic Auth password                        |
| `FLASK_DEBUG`                 | Set to `true` to enable Flask debug mode   |
