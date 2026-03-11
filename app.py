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


@app.route('/charts/grading')
@require_auth
def chart_grading():
    """
    Doughnut — breakdown of cards by grading organisation + raw.
    Uses the derived 'grader' column produced by clean_dataframe().
    Returns: { labels, datasets, insight }
    insight: human-readable summary sentence for the frontend.
    """
    try:
        cleaned_df, _ = get_cleaned_data()

        if 'grader' not in cleaned_df.columns:
            return jsonify({'error': 'grader column not found'}), 404

        # Replace None with 'Ungraded' for display
        counts = (
            cleaned_df['grader']
            .fillna('Ungraded')
            .value_counts()
        )

        total = int(counts.sum())
        top_grader = counts.index[0]
        top_count  = int(counts.iloc[0])
        pct        = round(top_count / total * 100) if total else 0

        # Separate graded vs raw for the insight
        graded_count = int(cleaned_df.get('is_graded', cleaned_df['grader'].notna()).sum())

        return jsonify({
            'labels':   counts.index.tolist(),
            'datasets': [{'data': counts.values.tolist()}],
            'insight':  (
                f"{graded_count} of {total} cards are professionally graded. "
                f"{top_grader} is the most used grading service ({pct}\u00a0%)."
            ),
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/investment-by-sport')
@require_auth
def chart_investment_by_sport():
    """
    Doughnut — total EUR investment broken down by sport.
    Returns: { labels, datasets, insight }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        sport_col = column_mapping.get('sport')
        price_col = column_mapping.get('price')  # 'investissement'

        if not sport_col or not price_col:
            return jsonify({'error': 'Required columns not found'}), 404

        totals = (
            cleaned_df
            .groupby(sport_col)[price_col]
            .sum()
            .dropna()
            .sort_values(ascending=False)
        )

        grand_total = float(totals.sum())
        top_sport   = totals.index[0]
        top_pct     = round(float(totals.iloc[0]) / grand_total * 100) if grand_total else 0

        return jsonify({
            'labels':   totals.index.tolist(),
            'datasets': [{'data': [round(v, 2) for v in totals.values.tolist()]}],
            'insight':  (
                f"Total collection investment: \u20ac{grand_total:,.0f}. "
                f"{top_sport} cards represent {top_pct}\u00a0% of the total invested."
            ),
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/roi-by-venue')
@require_auth
def chart_roi_by_venue():
    """
    Horizontal bar — average ROI (%) per purchase venue.
    Only includes venues with at least 2 cards and a known investment.
    Returns: { labels, datasets, insight }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        venue_col = column_mapping.get('purchase_venue')  # 'lieu_achat'
        price_col = column_mapping.get('price')           # 'investissement'
        value_col = column_mapping.get('value')           # 'valeur_eur'

        if not all([venue_col, price_col, value_col]):
            return jsonify({'error': 'Required columns not found'}), 404

        df = cleaned_df[[venue_col, price_col, value_col]].copy()
        df = df.dropna(subset=[venue_col, price_col, value_col])
        df = df[df[price_col] > 0]
        df['roi'] = (df[value_col] - df[price_col]) / df[price_col] * 100

        grouped = (
            df.groupby(venue_col)
            .agg(avg_roi=('roi', 'mean'), card_count=(price_col, 'count'))
            .query('card_count >= 2')
            .sort_values('avg_roi', ascending=True)  # ascending for horizontal bar readability
        )

        if grouped.empty:
            return jsonify({'error': 'Not enough data per venue'}), 404

        best_venue = grouped['avg_roi'].idxmax()
        best_roi   = round(float(grouped.loc[best_venue, 'avg_roi']), 1)

        return jsonify({
            'labels':   grouped.index.tolist(),
            'datasets': [{'data': [round(v, 1) for v in grouped['avg_roi'].tolist()]}],
            'insight':  (
                f"Best ROI by purchase venue: {best_venue} "
                f"with an average return of {'+' if best_roi >= 0 else ''}{best_roi}\u00a0%."
            ),
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/charts/pnl-status')
@require_auth
def chart_pnl_status():
    """
    Grouped bar — realised P&L (sold cards) vs unrealised P&L (held cards),
    broken down by sport.
    A card is considered sold when 'prix_transaction' has a numeric value > 0.
    Returns: { labels, datasets, insight }
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        sport_col  = column_mapping.get('sport')
        price_col  = column_mapping.get('price')   # investissement
        value_col  = column_mapping.get('value')   # valeur_eur
        sale_col   = column_mapping.get('sale_tx') # prix_transaction

        if not all([sport_col, price_col, value_col, sale_col]):
            return jsonify({'error': 'Required columns not found'}), 404

        df = cleaned_df[[sport_col, price_col, value_col, sale_col]].copy()
        df = df.dropna(subset=[sport_col, price_col])
        df[price_col] = df[price_col].fillna(0)

        # A card is "sold" when prix_transaction is a positive number
        df['is_sold'] = df[sale_col].apply(
            lambda v: isinstance(v, (int, float)) and v > 0
        )

        # Realised P&L: sold cards — gain = transaction price - investment
        sold = df[df['is_sold']].copy()
        sold['pnl'] = sold[sale_col] - sold[price_col]

        # Unrealised P&L: held cards — gain = current value - investment
        held = df[~df['is_sold']].copy()
        held = held.dropna(subset=[value_col])
        held['pnl'] = held[value_col] - held[price_col]

        sports = sorted(df[sport_col].dropna().unique().tolist())

        realised   = [round(float(sold[sold[sport_col] == s]['pnl'].sum()), 2) for s in sports]
        unrealised = [round(float(held[held[sport_col] == s]['pnl'].sum()), 2) for s in sports]

        total_realised   = round(sum(realised), 2)
        total_unrealised = round(sum(unrealised), 2)
        sold_count       = int(df['is_sold'].sum())
        held_count       = int((~df['is_sold']).sum())

        return jsonify({
            'labels': sports,
            'datasets': [
                {'label': 'Realised P&L',   'data': realised},
                {'label': 'Unrealised P&L', 'data': unrealised},
            ],
            'insight': (
                f"{sold_count} cards sold (realised P&L: "
                f"{'+'if total_realised >= 0 else ''}\u20ac{total_realised:,.0f}). "
                f"{held_count} cards still held (unrealised: "
                f"{'+'if total_unrealised >= 0 else ''}\u20ac{total_unrealised:,.0f})."
            ),
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/cards')
@require_auth
def api_cards():
    """
    Returns the full card collection as a JSON array for the interactive table.
    Each object contains all display fields, pre-formatted for the frontend.
    Fields with no value are returned as null.
    """
    try:
        cleaned_df, column_mapping = get_cleaned_data()

        col = column_mapping  # shorthand

        def safe_get(row, key, default=None):
            """Safely retrieve a mapped column value from a row."""
            c = col.get(key)
            if not c or c not in row.index:
                return default
            val = row[c]
            # Treat pandas NA / NaN / None as null
            try:
                if val is None or (isinstance(val, float) and val != val):
                    return default
            except Exception:
                pass
            return val

        cards = []
        for _, row in cleaned_df.iterrows():
            investment  = safe_get(row, 'price')   # investissement
            value       = safe_get(row, 'value')   # valeur_eur
            sale_tx     = safe_get(row, 'sale_tx') # prix_transaction

            # Use sale price if card was sold, otherwise current value
            effective_value = None
            if isinstance(sale_tx, (int, float)) and sale_tx > 0:
                effective_value = float(sale_tx)
            elif isinstance(value, (int, float)):
                effective_value = float(value)

            gain_loss     = None
            gain_loss_pct = None
            if investment and investment > 0 and effective_value is not None:
                gain_loss     = round(effective_value - float(investment), 2)
                gain_loss_pct = round(gain_loss / float(investment) * 100, 1)

            # Grade display: e.g. "PSA 10" or "Raw"
            grader      = row.get('grader')      if 'grader'      in row.index else None
            grade_score = row.get('grade_score') if 'grade_score' in row.index else None
            if grader and grader not in ('Raw', 'Ungraded', None) and grade_score:
                grade_display = f"{grader} {grade_score:.0f}"
            elif grader:
                grade_display = grader
            else:
                grade_display = None

            # Numbered display: e.g. "47/65"
            numbered_run = row.get('numbered_print_run') if 'numbered_print_run' in row.index else None

            cards.append({
                'player':       safe_get(row, 'player'),
                'sport':        safe_get(row, 'sport'),
                'brand':        safe_get(row, 'brand'),
                'year':         safe_get(row, 'year'),
                'collection':   safe_get(row, 'collection'),
                'subset':       safe_get(row, 'subset'),
                'card_number':  safe_get(row, 'card_number'),
                'is_rookie':    bool(row.get('is_rookie'))   if 'is_rookie'   in row.index else False,
                'is_numbered':  bool(row.get('is_numbered')) if 'is_numbered' in row.index else False,
                'numbered_run': str(numbered_run) if numbered_run else None,
                'grade':        grade_display,
                'investment':   round(float(investment), 2)    if investment    is not None else None,
                'value':        round(effective_value, 2)       if effective_value is not None else None,
                'gain_loss':    gain_loss,
                'gain_loss_pct': gain_loss_pct,
                'is_sold':      isinstance(sale_tx, (int, float)) and sale_tx > 0,
            })

        return jsonify(cards)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=5001)
