# Sports Cards Inventory — AI & Developer Guide

## Purpose of This Document

This document explains the **intent, architecture, and roadmap** of the _Sports Cards Inventory_ project.

It is designed to help:

- AI agents (ChatGPT, Copilot, etc.)
- New contributors
- Future maintainers (including future me)

understand **what the project does**, **how data flows**, and **how to extend it safely**.

## Project Goal

The goal of this project is to:

- Centralize a personal sports cards collection stored in **Google Sheets**
- Analyze the collection using **Python and pandas**
- Produce **statistics, insights, and visualizations**
- Expose the results through a **simple web application**

This is an **analysis-first project**, not a data-entry tool.

## High-Level Architecture

```
Google Sheets
↓
gspread API
↓
pandas DataFrame
↓
Data cleaning & normalization
↓
Statistical analysis
↓
Flask web application
↓
Charts & dashboards
```

## Step 1 — Google Sheet Integration

### Objective

Load card inventory data from Google Sheets into Python.

### Tools

- `gspread`
- Google Service Account
- Google Sheets API

### Key Notes

- Authentication is done using a **service account JSON file**
- Credentials and Sheet ID are stored in environment variables
- The Google Sheet is the **single source of truth**

### Environment Variables

```env
GOOGLE_SHEET_ID=xxxxxxxxxxxxxxxxxxxxxxxx
GOOGLE_API_CREDENTIALS_FILE=/absolute/path/to/credentials.json
```

### Expected Output

A pandas DataFrame containing all rows from the main worksheet.

## Step 2 — Data Processing with Pandas

### Objective

Clean and normalize raw Google Sheets data for analysis.

### Common Transformations

- Normalize column names:
  - lowercase
  - snake_case
  - no accents
- Convert numeric fields:
  - prices
  - years
  - quantities
- Parse dates
- Handle missing or empty values

### Guiding Principles

- Never mutate the Google Sheet directly
- All transformations happen in pandas
- Prefer explicit conversions over implicit behavior

## Step 3 — Statistical Analysis

### Core Metrics

- Total number of cards
- Breakdown by:
  - sport
  - brand
  - collection
  - year
  - player

### Financial Metrics

- Total investment
- Total current value
- Gain / loss (absolute and percentage)
- Average, min, max prices

### Card Attributes

- Rookie cards count
- Graded cards count
- Numbered cards count
- Parallel / special editions

### Rankings

- Top players by:
  - total value
  - total investment
  - gain / loss
- Best-performing brands and years

### Philosophy

- Calculations should be pure functions
- Analysis code should be reusable outside the web app

## Step 4 — Web Application (Flask)

### Objective

- Expose insights via a lightweight web interface.

### Tools

- Flask
- Jinja2 templates
- Plotting library:
  - Matplotlib (static)
  - or Plotly (interactive)

### Responsibilities

- Display key statistics
- Render charts and tables
- No business logic in templates

### Non-Goals

- No authentication
- No write-back to Google Sheets (for now)
- No real-time updates required

## Project Structure (Suggested)

```
sports-cards-inventory/
│
├── data_loader.py        # Google Sheets → DataFrame
├── data_cleaning.py      # Normalization & cleaning
├── analysis.py           # Statistics & aggregations
├── app.py                # Flask app entry point
│
├── templates/            # Jinja2 HTML templates
├── static/               # CSS / JS / images
│
├── config.py             # Environment configuration
├── .env                  # Environment variables (not committed)
│
├── data/                 # Optional cached CSV / SQLite
│
└── AI_GUIDE.md           # ← this document
```

## Design Rules (Important)

- Do **not** hardcode credentials or IDs
- Do **not** assume column order
- Always handle missing or malformed data
- Prefer readability over cleverness
- Favor deterministic outputs (important for AI agents)

## How AI Agents Should Help

AI agents are expected to:

- Add new analysis functions
- Improve data normalization
- Create new visualizations
- Refactor code for clarity
- Suggest performance improvements

AI agents should **not**:

- Change Google Sheet structure without instruction
- Introduce breaking API changes
- Embed secrets or credentials

## Future Extensions (Optional)

- SQLite database backend
- Streamlit dashboard
- Write-back annotations to Google Sheets
- Card value tracking over time
- External price source integration
- CSV / PDF exports
