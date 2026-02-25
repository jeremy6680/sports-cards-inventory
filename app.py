from flask import Flask, render_template, jsonify, request, Response
import plotly
import plotly.graph_objs as go
import json
import functools
import os
from data_loader import load_data_from_google_sheet
from data_cleaning import clean_dataframe, get_column_mapping
from analysis import get_complete_analysis
from config import APP_USERNAME, APP_PASSWORD

app = Flask(__name__)

def require_auth(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if APP_USERNAME and APP_PASSWORD:
            auth = request.authorization
            if not auth or auth.username != APP_USERNAME or auth.password != APP_PASSWORD:
                return Response(
                    'Authentication required',
                    401,
                    {'WWW-Authenticate': 'Basic realm="Sports Cards Inventory"'}
                )
        return f(*args, **kwargs)
    return decorated

@app.route('/health')
def health():
    return 'ok', 200

@app.route('/')
@require_auth
def index():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return render_template('error.html', message="Failed to load data from Google Sheets")

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)
        analysis = get_complete_analysis(cleaned_df, column_mapping)

        return render_template('index.html', analysis=analysis)

    except Exception as e:
        return render_template('error.html', message=f"Error: {str(e)}")

@app.route('/api/data')
@require_auth
def api_data():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'Failed to load data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)
        analysis = get_complete_analysis(cleaned_df, column_mapping)
        for player in analysis.get('top_players_by_gain', []):
            player['price_key'] = next((k for k in player.keys() if 'price' in k), None)
            player['value_key'] = next((k for k in player.keys() if 'value' in k), None)
        return jsonify(analysis)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/charts/sport')
@require_auth
def chart_sport():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('sport'):
            return jsonify({'error': 'Sport column not found'}), 404

        sport_counts = cleaned_df[column_mapping['sport']].value_counts()

        fig = go.Figure(data=[go.Pie(
            labels=sport_counts.index.tolist(),
            values=sport_counts.values.tolist(),
            hole=0.3
        )])

        fig.update_layout(
            title='Cards by Sport',
            showlegend=True
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/charts/player')
@require_auth
def chart_player():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('player'):
            return jsonify({'error': 'Player column not found'}), 404

        player_counts = cleaned_df[column_mapping['player']].value_counts().head(10)

        fig = go.Figure(data=[go.Bar(
            x=player_counts.values.tolist(),
            y=player_counts.index.tolist(),
            orientation='h'
        )])

        fig.update_layout(
            title='Top 10 Players by Number of Cards',
            xaxis_title='Number of Cards',
            yaxis_title='Player',
            height=500
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/charts/year')
@require_auth
def chart_year():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('year'):
            return jsonify({'error': 'Year column not found'}), 404

        year_counts = cleaned_df[column_mapping['year']].value_counts().sort_index()

        fig = go.Figure(data=[go.Scatter(
            x=year_counts.index.tolist(),
            y=year_counts.values.tolist(),
            mode='lines+markers',
            line=dict(width=2),
            marker=dict(size=8)
        )])

        fig.update_layout(
            title='Cards by Year',
            xaxis_title='Year',
            yaxis_title='Number of Cards',
            height=400
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/charts/value-distribution')
@require_auth
def chart_value_distribution():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('value'):
            return jsonify({'error': 'Value column not found'}), 404

        values = cleaned_df[column_mapping['value']].dropna()

        # Filter extreme outliers using the IQR method (Q3 + 3*IQR threshold)
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1
        upper_bound = q3 + 3 * iqr
        filtered_values = values[values <= upper_bound]
        excluded_count = len(values) - len(filtered_values)

        title = 'Card Value Distribution'
        if excluded_count > 0:
            title += f' ({excluded_count} outlier{"s" if excluded_count > 1 else ""} excluded)'

        fig = go.Figure(data=[go.Histogram(
            x=filtered_values,
            nbinsx=30
        )])

        fig.update_layout(
            title=title,
            xaxis_title='Value ($)',
            yaxis_title='Count',
            height=400
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/debug/top-values')
@require_auth
def debug_top_values():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('value'):
            return jsonify({'error': 'Value column not found'}), 404

        value_col = column_mapping['value']
        player_col = column_mapping.get('player')

        top = (
            cleaned_df[[col for col in [player_col, value_col] if col]]
            .dropna(subset=[value_col])
            .sort_values(value_col, ascending=False)
            .head(10)
        )

        return jsonify({
            'value_column': value_col,
            'player_column': player_col,
            'top_10': top.to_dict('records'),
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=5001)
