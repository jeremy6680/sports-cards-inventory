import json
import functools
import os
import numpy as np

from flask import Flask, render_template, jsonify, request, Response

from data_loader import load_data_from_google_sheet
from data_cleaning import clean_dataframe, get_column_mapping
from analysis import get_complete_analysis
from config import APP_USERNAME, APP_PASSWORD

app = Flask(__name__)

# Expose auth config to Jinja2 templates so the JS fetch
# can build the Basic Auth header for chart API calls.
app.config['APP_USERNAME'] = APP_USERNAME or ''
app.config['APP_PASSWORD'] = APP_PASSWORD or ''


# ─────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────

def require_auth(f):
    """HTTP Basic Auth decorator — only enforced when credentials are set in env."""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if APP_USERNAME and APP_PASSWORD:
            auth = request.authorization
            if not auth or auth.username != APP_USERNAME or auth.password != APP_PASSWORD:
                return Response(
                    'Authentication required',
                    401,
                    {'WWW-Authenticate': 'Basic realm="Card Vault"'},
                )
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────────
# Data helper
# ─────────────────────────────────────────────

def get_cleaned_data():
    """
    Load, clean, and map the Google Sheet data.
    Returns (cleaned_df, column_mapping) or raises on failure.
    Centralises the pipeline so every route stays DRY.
    """
    df = load_data_from_google_sheet()
    if df is None or df.empty:
        raise ValueError("Failed to load data from Google Sheets")
    cleaned_df = clean_dataframe(df)
    column_mapping = get_column_mapping(cleaned_df)
    return cleaned_df, column_mapping


# ─────────────────────────────────────────────
# Pages
# ─────────────────────────────────────────────

@app.route('/health')
def health():
    """Railway / uptime health-check endpoint."""
    return 'ok', 200


@app.route('/')
@require_auth
def index():
    """Main dashboard page."""
    try:
        cleaned_df, column_mapping = get_cleaned_data()
        analysis = get_complete_analysis(cleaned_df, column_mapping)
        return render_template('index.html', analysis=analysis)
    except Exception as e:
        return render_template('error.html', message=str(e))


@app.route('/api/data')
@require_auth
def api_data():
    """Full analysis payload as JSON (useful for debugging / external consumers)."""
    try:
        cleaned_df, column_mapping = get_cleaned_data()
        analysis = get_complete_analysis(cleaned_df, column_mapping)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# Chart routes — Chart.js-compatible JSON
#
# Each route returns a lightweight dict:
#   { labels: [...], datasets: [{ data: [...], ... }] }
#
# The frontend (index.html) consumes these directly
# via new Chart(ctx, { type, data: <response> }).
# ─────────────────────────────────────────────

@app.route('/charts/sport')
@require_auth
def chart_sport():
    """
    Doughnut — number of cards per sport.
    Returns: { labels, datasets }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        sport_col = column_mapping.get('sport')
        if not sport_col:
            return jsonify({'error': 'Sport column not found'}), 404

        counts = cleaned_df[sport_col].value_counts()

        return jsonify({
            'labels':   counts.index.tolist(),
            'datasets': [{'data': counts.values.tolist()}],
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/player')
@require_auth
def chart_player():
    """
    Horizontal bar — top 10 players by number of cards.
    Returns: { labels, datasets }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        player_col = column_mapping.get('player')
        if not player_col:
            return jsonify({'error': 'Player column not found'}), 404

        counts = cleaned_df[player_col].value_counts().head(10)

        # Reversed so the highest bar appears at the top of a horizontal chart
        return jsonify({
            'labels':   counts.index.tolist()[::-1],
            'datasets': [{'data': counts.values.tolist()[::-1]}],
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/year')
@require_auth
def chart_year():
    """
    Line — number of cards per release year.
    Returns: { labels, datasets }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        year_col = column_mapping.get('year')
        if not year_col:
            return jsonify({'error': 'Year column not found'}), 404

        counts = cleaned_df[year_col].value_counts().sort_index()

        return jsonify({
            'labels':   [str(y) for y in counts.index.tolist()],
            'datasets': [{'data': counts.values.tolist()}],
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/value-distribution')
@require_auth
def chart_value_distribution():
    """
    Bar histogram — distribution of card values (outliers filtered via IQR).
    Returns: { labels, datasets, excluded_count }

    Bins are computed server-side with numpy so the frontend
    receives pre-aggregated (bin_label, count) pairs — no raw
    individual values needed.
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        value_col = column_mapping.get('value')
        if not value_col:
            return jsonify({'error': 'Value column not found'}), 404

        values = cleaned_df[value_col].dropna()

        # ── Outlier filtering (Q3 + 3 × IQR) ──
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        upper_bound = q3 + 3 * (q3 - q1)
        filtered = values[values <= upper_bound]
        excluded_count = int(len(values) - len(filtered))

        # ── Build histogram bins with numpy ──
        counts, bin_edges = np.histogram(filtered, bins=30)
        # Label each bin by its left edge, formatted as "$N"
        labels = [f"${edge:.0f}" for edge in bin_edges[:-1]]

        return jsonify({
            'labels':        labels,
            'datasets':      [{'data': counts.tolist()}],
            'excluded_count': excluded_count,
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=5001)
