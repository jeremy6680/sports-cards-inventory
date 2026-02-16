import pandas as pd
from typing import Dict, Any, Optional

def calculate_total_cards(df: pd.DataFrame, quantity_col: str = None) -> int:
    if df is None or df.empty:
        return 0

    if quantity_col and quantity_col in df.columns:
        return int(df[quantity_col].sum())
    return len(df)

def breakdown_by_column(df: pd.DataFrame, column: str) -> pd.Series:
    if df is None or df.empty or column not in df.columns:
        return pd.Series(dtype=int)

    return df[column].value_counts().sort_values(ascending=False)

def calculate_financial_metrics(df: pd.DataFrame, price_col: str, value_col: str) -> Dict[str, Any]:
    metrics = {
        'total_investment': 0.0,
        'total_current_value': 0.0,
        'total_gain_loss': 0.0,
        'gain_loss_percentage': 0.0,
        'average_investment': 0.0,
        'average_value': 0.0,
        'min_investment': 0.0,
        'max_investment': 0.0,
        'min_value': 0.0,
        'max_value': 0.0,
    }

    if df is None or df.empty:
        return metrics

    if price_col in df.columns:
        total_investment = df[price_col].sum()
        metrics['total_investment'] = float(total_investment)
        metrics['average_investment'] = float(df[price_col].mean())
        metrics['min_investment'] = float(df[price_col].min())
        metrics['max_investment'] = float(df[price_col].max())

    if value_col in df.columns:
        total_value = df[value_col].sum()
        metrics['total_current_value'] = float(total_value)
        metrics['average_value'] = float(df[value_col].mean())
        metrics['min_value'] = float(df[value_col].min())
        metrics['max_value'] = float(df[value_col].max())

    if price_col in df.columns and value_col in df.columns:
        metrics['total_gain_loss'] = metrics['total_current_value'] - metrics['total_investment']
        if metrics['total_investment'] > 0:
            metrics['gain_loss_percentage'] = (metrics['total_gain_loss'] / metrics['total_investment']) * 100

    return metrics

def count_card_attributes(df: pd.DataFrame, rookie_col: str = None,
                          graded_col: str = None, numbered_col: str = None) -> Dict[str, int]:
    counts = {
        'rookie_cards': 0,
        'graded_cards': 0,
        'numbered_cards': 0,
    }

    if df is None or df.empty:
        return counts

    if rookie_col and rookie_col in df.columns:
        counts['rookie_cards'] = int(df[rookie_col].notna().sum())

    if graded_col and graded_col in df.columns:
        counts['graded_cards'] = int(df[graded_col].notna().sum())

    if numbered_col and numbered_col in df.columns:
        counts['numbered_cards'] = int(df[numbered_col].notna().sum())

    return counts

def top_players_by_value(df: pd.DataFrame, player_col: str, value_col: str, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty or player_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    player_stats = df.groupby(player_col).agg({
        value_col: 'sum'
    }).sort_values(by=value_col, ascending=False).head(top_n)

    player_stats.columns = ['total_value']
    return player_stats.reset_index()

def top_players_by_investment(df: pd.DataFrame, player_col: str, price_col: str, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty or player_col not in df.columns or price_col not in df.columns:
        return pd.DataFrame()

    player_stats = df.groupby(player_col).agg({
        price_col: 'sum'
    }).sort_values(by=price_col, ascending=False).head(top_n)

    player_stats.columns = ['total_investment']
    return player_stats.reset_index()

def top_players_by_gain(df: pd.DataFrame, player_col: str, price_col: str,
                        value_col: str, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    if player_col not in df.columns or price_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    player_stats = df.groupby(player_col).agg({
        price_col: 'sum',
        value_col: 'sum'
    })

    player_stats['gain_loss'] = player_stats[value_col] - player_stats[price_col]
    player_stats['gain_loss_pct'] = (player_stats['gain_loss'] / player_stats[price_col]) * 100

    player_stats = player_stats.sort_values(by='gain_loss', ascending=False).head(top_n)

    return player_stats.reset_index()

def best_performing_brands(df: pd.DataFrame, brand_col: str, price_col: str,
                           value_col: str, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    if brand_col not in df.columns or price_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    brand_stats = df.groupby(brand_col).agg({
        price_col: 'sum',
        value_col: 'sum',
        brand_col: 'count'
    })

    brand_stats.columns = ['total_investment', 'total_value', 'card_count']
    brand_stats['gain_loss'] = brand_stats['total_value'] - brand_stats['total_investment']
    brand_stats['gain_loss_pct'] = (brand_stats['gain_loss'] / brand_stats['total_investment']) * 100

    brand_stats = brand_stats.sort_values(by='gain_loss_pct', ascending=False).head(top_n)

    return brand_stats.reset_index()

def best_performing_years(df: pd.DataFrame, year_col: str, price_col: str,
                          value_col: str, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    if year_col not in df.columns or price_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    year_stats = df.groupby(year_col).agg({
        price_col: 'sum',
        value_col: 'sum',
        year_col: 'count'
    })

    year_stats.columns = ['total_investment', 'total_value', 'card_count']
    year_stats['gain_loss'] = year_stats['total_value'] - year_stats['total_investment']
    year_stats['gain_loss_pct'] = (year_stats['gain_loss'] / year_stats['total_investment']) * 100

    year_stats = year_stats.sort_values(by='gain_loss_pct', ascending=False).head(top_n)

    return year_stats.reset_index()

def get_complete_analysis(df: pd.DataFrame, column_mapping: Dict[str, str]) -> Dict[str, Any]:
    analysis = {}

    total_cards = calculate_total_cards(df)
    analysis['total_cards'] = total_cards

    if column_mapping.get('sport'):
        analysis['breakdown_by_sport'] = breakdown_by_column(df, column_mapping['sport']).to_dict()

    if column_mapping.get('brand'):
        analysis['breakdown_by_brand'] = breakdown_by_column(df, column_mapping['brand']).to_dict()

    if column_mapping.get('year'):
        analysis['breakdown_by_year'] = breakdown_by_column(df, column_mapping['year']).to_dict()

    if column_mapping.get('price') and column_mapping.get('value'):
        analysis['financial_metrics'] = calculate_financial_metrics(
            df, column_mapping['price'], column_mapping['value']
        )

    attributes = count_card_attributes(
        df,
        column_mapping.get('rookie'),
        column_mapping.get('graded'),
        column_mapping.get('numbered')
    )
    analysis['card_attributes'] = attributes

    if column_mapping.get('player') and column_mapping.get('value'):
        top_players = top_players_by_value(df, column_mapping['player'], column_mapping['value'])
        if not top_players.empty:
            analysis['top_players_by_value'] = top_players.to_dict('records')

    if column_mapping.get('player') and column_mapping.get('price') and column_mapping.get('value'):
        top_gainers = top_players_by_gain(
            df, column_mapping['player'], column_mapping['price'], column_mapping['value']
        )
        if not top_gainers.empty:
            analysis['top_players_by_gain'] = top_gainers.to_dict('records')

    if column_mapping.get('brand') and column_mapping.get('price') and column_mapping.get('value'):
        best_brands = best_performing_brands(
            df, column_mapping['brand'], column_mapping['price'], column_mapping['value']
        )
        if not best_brands.empty:
            analysis['best_performing_brands'] = best_brands.to_dict('records')

    if column_mapping.get('year') and column_mapping.get('price') and column_mapping.get('value'):
        best_years = best_performing_years(
            df, column_mapping['year'], column_mapping['price'], column_mapping['value']
        )
        if not best_years.empty:
            analysis['best_performing_years'] = best_years.to_dict('records')

    return analysis

if __name__ == "__main__":
    from data_loader import load_data_from_google_sheet
    from data_cleaning import clean_dataframe, get_column_mapping

    df = load_data_from_google_sheet()
    if df is not None:
        cleaned_df = clean_dataframe(df)
        column_mapping = get_column_mapping(cleaned_df)

        print("Running complete analysis...")
        analysis = get_complete_analysis(cleaned_df, column_mapping)

        print(f"\nTotal Cards: {analysis.get('total_cards', 0)}")

        if 'financial_metrics' in analysis:
            metrics = analysis['financial_metrics']
            print(f"\nFinancial Overview:")
            print(f"  Total Investment: ${metrics['total_investment']:,.2f}")
            print(f"  Total Current Value: ${metrics['total_current_value']:,.2f}")
            print(f"  Total Gain/Loss: ${metrics['total_gain_loss']:,.2f}")
            print(f"  Gain/Loss %: {metrics['gain_loss_percentage']:.2f}%")
