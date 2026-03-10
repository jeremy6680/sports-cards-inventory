# Sports Cards Inventory

A personal dashboard to track and analyze a sports cards collection — powered by Python, Flask, and Google Sheets.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-black?logo=flask)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-38bdf8?logo=tailwindcss&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4.x-FF6384?logo=chartdotjs&logoColor=white)
![Deployed on Railway](https://img.shields.io/badge/Deployed_on-Railway-6366f1?logo=railway&logoColor=white)

**[→ Live Demo](https://sports-cards-inventory.jeremymarchandeau.com/)** — Username: `demo` / Password: `demo`

---

## Overview

Google Sheets acts as the single source of truth for the collection. The app loads the data, cleans and normalizes it with pandas, computes financial metrics and rankings, and displays everything on an interactive dashboard.

No database required — just a Google Sheet and a service account.

---

## Features

- **Google Sheets integration** — loads data via the Sheets API using a service account
- **Data cleaning pipeline** — normalizes column names (English/French), coerces types, handles missing values
- **Financial tracking** — total investment, current value, gain/loss (absolute and %)
- **Rankings** — top cards by value and by gain/loss
- **Interactive charts** — sports distribution, top players, value distribution, year breakdown
- **Collection stats** — rookie cards, graded cards, numbered cards
- **Responsive dashboard** — built with Tailwind CSS and Chart.js

---

## Stack

| Layer       | Technology                              |
| ----------- | --------------------------------------- |
| Backend     | Python 3, Flask, pandas, numpy, gspread |
| Frontend    | Jinja2, Tailwind CSS, Chart.js          |
| Data source | Google Sheets                           |
| Auth        | HTTP Basic Auth (env vars)              |
| Deployment  | Railway + gunicorn                      |

---

## Project Structure

```
sports-cards-inventory/
├── app.py              # Flask app — routes, auth, chart endpoints
├── data_loader.py      # Google Sheets → pandas DataFrame
├── data_cleaning.py    # Column normalization, type coercion
├── analysis.py         # Pure analysis functions (metrics, rankings)
├── config.py           # Environment variable loading
│
├── templates/
│   ├── index.html      # Main dashboard
│   └── error.html      # Error page
│
├── static/css/
│   ├── input.css       # Tailwind source
│   └── output.css      # Compiled output (not committed)
│
├── tailwind.config.js
├── package.json        # npm scripts: dev / build
├── requirements.txt
│
├── .env.example        # Environment variable template
├── DECISIONS.md        # Architectural decisions log
└── PROJECT_OVERVIEW.md # Architecture documentation
```

---

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js (for Tailwind CSS compilation)
- A Google Cloud project with the Sheets API enabled
- A Google service account with access to your sheet

### 1. Clone the repository

```bash
git clone https://github.com/jeremy6680/sports-cards-inventory.git
cd sports-cards-inventory
```

### 2. Install Python dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Install Node dependencies

```bash
npm install
```

### 4. Configure Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the **Google Sheets API**
3. Create a **Service Account** and download its JSON credentials
4. Share your Google Sheet with the service account email (Viewer access)

### 5. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
GOOGLE_SHEET_ID=your_google_sheet_id
GOOGLE_API_CREDENTIALS_FILE=/absolute/path/to/credentials.json
APP_USERNAME=your_username
APP_PASSWORD=your_password
```

Your Sheet ID is the value between `/d/` and `/edit` in the Google Sheets URL.

### 6. Compile Tailwind CSS

```bash
npm run build
```

### 7. Run the app

```bash
python app.py
```

Visit: [http://localhost:5001](http://localhost:5001)

---

## Local Development

```bash
# Terminal 1 — Tailwind watch mode
npm run dev

# Terminal 2 — Flask dev server
source .venv/bin/activate
python app.py
```

---

## Deployment (Railway)

The app is deployed on [Railway](https://railway.app/). For production:

- Set all env vars in the Railway dashboard (no `.env` file)
- Use `GOOGLE_API_CREDENTIALS_JSON` (JSON string) instead of a file path
- Tailwind is compiled at build time via `npm run build`
- Flask is served with gunicorn: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`

---

## Google Sheet Format

The worksheet must be named **`Actuelles`** and include columns for:

| Data             | Accepted column names (EN / FR) |
| ---------------- | ------------------------------- |
| Player name      | Player, Joueur                  |
| Sport            | Sport                           |
| Brand            | Brand, Marque                   |
| Year             | Year, Année                     |
| Purchase price   | Price, Prix, Cost, Coût         |
| Current value    | Value, Valeur                   |
| Rookie card      | Rookie, Recrue                  |
| Graded card      | Graded, Gradé                   |
| Numbered card    | Numbered, Numéroté              |
| Collection / Set | Collection, Set                 |

Column names are detected automatically — no rigid order required.

---

## Security Notes

- Never commit `.env` or `credentials.json`
- Both are listed in `.gitignore`
- This app is intended for personal use — no multi-user access management

---

## License

MIT — see [LICENSE](./LICENSE)
