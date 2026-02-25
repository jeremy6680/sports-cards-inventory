from flask import Flask, render_template, jsonify
import plotly
import plotly.graph_objs as go
import json
from data_loader import load_data_from_google_sheet
from data_cleaning import clean_dataframe, get_column_mapping
from analysis import get_complete_analysis

app = Flask(__name__)

@app.route('/')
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

@app.route('/charts/brand')
def chart_brand():
    try:
        df = load_data_from_google_sheet()
        if df is None or df.empty:
            return jsonify({'error': 'No data'}), 500

        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        if not column_mapping.get('brand'):
            return jsonify({'error': 'Brand column not found'}), 404

        brand_counts = cleaned_df[column_mapping['brand']].value_counts().head(10)

        fig = go.Figure(data=[go.Bar(
            x=brand_counts.values.tolist(),
            y=brand_counts.index.tolist(),
            orientation='h'
        )])

        fig.update_layout(
            title='Top 10 Brands',
            xaxis_title='Number of Cards',
            yaxis_title='Brand',
            height=500
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/charts/year')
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

        fig = go.Figure(data=[go.Histogram(
            x=values,
            nbinsx=30
        )])

        fig.update_layout(
            title='Card Value Distribution',
            xaxis_title='Value ($)',
            yaxis_title='Count',
            height=400
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/debug/top-values')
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
    app.run(debug=True, host='0.0.0.0', port=5001)
