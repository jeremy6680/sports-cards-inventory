import pandas as pd
from typing import Dict, Any, Optional

def calculate_total_cards(df: pd.DataFrame, quantity_col: str = None) -> int:
    if df is None or df.empty:
        return 0

    if quantity_col and quantity_col in df.columns:
        total = df[quantity_col].sum()
        return int(float(total)) if pd.notna(total) else 0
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
        metrics['total_investment'] = float(total_investment) if pd.notna(total_investment) else 0.0
        avg_inv = df[price_col].mean()
        metrics['average_investment'] = float(avg_inv) if pd.notna(avg_inv) else 0.0
        min_inv = df[price_col].min()
        metrics['min_investment'] = float(min_inv) if pd.notna(min_inv) else 0.0
        max_inv = df[price_col].max()
        metrics['max_investment'] = float(max_inv) if pd.notna(max_inv) else 0.0

    if value_col in df.columns:
        total_value = df[value_col].sum()
        metrics['total_current_value'] = float(total_value) if pd.notna(total_value) else 0.0
        avg_val = df[value_col].mean()
        metrics['average_value'] = float(avg_val) if pd.notna(avg_val) else 0.0
        min_val = df[value_col].min()
        metrics['min_value'] = float(min_val) if pd.notna(min_val) else 0.0
        max_val = df[value_col].max()
        metrics['max_value'] = float(max_val) if pd.notna(max_val) else 0.0

    if price_col in df.columns and value_col in df.columns:
        metrics['total_gain_loss'] = metrics['total_current_value'] - metrics['total_investment']
        if metrics['total_investment'] > 0:
            metrics['gain_loss_percentage'] = (metrics['total_gain_loss'] / metrics['total_investment']) * 100

    return metrics

def count_card_attributes(df: pd.DataFrame, rookie_col: str = None,
                          graded_col: str = None, numbered_col: str = None) -> Dict[str, int]:
    """Count rookie, graded, and numbered cards using reliable boolean columns.

    Prefers the derived boolean columns produced by clean_dataframe()
    ('is_rookie', 'is_graded', 'is_numbered') over the raw string columns,
    which would incorrectly count any non-null cell regardless of its value.

    Falls back to the raw columns only when the boolean helpers are absent.
    """
    counts = {
        'rookie_cards': 0,
        'graded_cards': 0,
        'numbered_cards': 0,
    }

    if df is None or df.empty:
        return counts

    # -- Rookie cards --
    if 'is_rookie' in df.columns:
        counts['rookie_cards'] = int(df['is_rookie'].sum())
    elif rookie_col and rookie_col in df.columns:
        # Fallback: count non-null, non-empty, non-dash values
        counts['rookie_cards'] = int(
            df[rookie_col].apply(
                lambda v: bool(v) and str(v).strip() not in ('', '-', 'nan', 'None')
            ).sum()
        )

    # -- Graded cards --
    if 'is_graded' in df.columns:
        counts['graded_cards'] = int(df['is_graded'].sum())
    elif graded_col and graded_col in df.columns:
        counts['graded_cards'] = int(
            df[graded_col].apply(
                lambda v: bool(v) and str(v).strip().lower() not in ('', 'raw', '-', 'nan', 'None')
            ).sum()
        )

    # -- Numbered cards --
    if 'is_numbered' in df.columns:
        counts['numbered_cards'] = int(df['is_numbered'].sum())
    elif numbered_col and numbered_col in df.columns:
        counts['numbered_cards'] = int(
            df[numbered_col].apply(
                lambda v: bool(v) and '/' in str(v)
            ).sum()
        )

    return counts

def top_cards_by_value(df: pd.DataFrame, value_col: str, player_col: str = None,
                       brand_col: str = None, year_col: str = None,
                       collection_col: str = None, subset_col: str = None,
                       card_number_col: str = None, rookie_col: str = None,
                       graded_col: str = None, top_n: int = 10) -> pd.DataFrame:
    """Return the top N cards ranked by current market value.

    No outlier filtering is applied — high-value cards (e.g. a PSA 10 rookie)
    are exactly the ones we want to surface, not exclude.
    The previous IQR-based filter was incorrectly removing legitimate high-value
    cards. See DECISIONS.md for context.
    """
    if df is None or df.empty or value_col not in df.columns:
        return pd.DataFrame()

    filtered_df = df[df[value_col].notna() & (df[value_col] > 0)]

    extra_cols = [player_col, collection_col, subset_col, card_number_col,
                  rookie_col, graded_col, brand_col, year_col]
    cols = [c for c in extra_cols + [value_col] if c and c in filtered_df.columns]
    result = filtered_df[cols].dropna(subset=[value_col]).sort_values(value_col, ascending=False).head(top_n).copy()

    rename_map = {value_col: 'value'}
    for src, dst in [
        (player_col, 'player_name'), (brand_col, 'brand'), (year_col, 'year'),
        (collection_col, 'collection'), (subset_col, 'subset'),
        (card_number_col, 'card_number'), (rookie_col, 'rookie'), (graded_col, 'graded'),
    ]:
        if src and src in result.columns:
            rename_map[src] = dst

    result = result.rename(columns=rename_map)
    for key in ('player_name', 'brand', 'year', 'collection', 'subset', 'card_number', 'rookie', 'graded'):
        if key not in result.columns:
            result[key] = None

    return result.reset_index(drop=True)

def top_cards_by_gain(df: pd.DataFrame, price_col: str, value_col: str,
                      player_col: str = None, brand_col: str = None,
                      year_col: str = None, card_number_col: str = None,
                      ascending: bool = False, top_n: int = 10) -> pd.DataFrame:
    if df is None or df.empty or price_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    extra_cols = [player_col, brand_col, year_col, card_number_col]
    cols = [c for c in extra_cols + [price_col, value_col] if c and c in df.columns]
    result = df[cols].dropna(subset=[value_col, price_col]).copy()

    # Exclude cards with no purchase price — they would produce
    # meaningless gain/loss figures (e.g. current_value - 0 = fake loss).
    result = result[result[price_col] > 0]

    result['gain_loss'] = result[value_col] - result[price_col]
    result['gain_loss_pct'] = result.apply(
        lambda row: (row['gain_loss'] / row[price_col] * 100) if pd.notna(row[price_col]) and float(row[price_col]) > 0 else 0.0,
        axis=1
    )

    result = result.sort_values('gain_loss', ascending=ascending).head(top_n)

    rename_map = {price_col: 'investment', value_col: 'current_value'}
    for src, dst in [
        (player_col, 'player_name'), (brand_col, 'brand'),
        (year_col, 'year'), (card_number_col, 'card_number'),
    ]:
        if src and src in result.columns:
            rename_map[src] = dst

    result = result.rename(columns=rename_map)
    for key in ('player_name', 'brand', 'year', 'card_number'):
        if key not in result.columns:
            result[key] = None

    return result.reset_index(drop=True)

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
    brand_stats['gain_loss_pct'] = brand_stats.apply(
        lambda row: (row['gain_loss'] / row['total_investment'] * 100) if row['total_investment'] > 0 else 0.0,
        axis=1
    )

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
    year_stats['gain_loss_pct'] = year_stats.apply(
        lambda row: (row['gain_loss'] / row['total_investment'] * 100) if row['total_investment'] > 0 else 0.0,
        axis=1
    )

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

    if column_mapping.get('value'):
        top_cards = top_cards_by_value(
            df,
            column_mapping['value'],
            player_col=column_mapping.get('player'),
            brand_col=column_mapping.get('brand'),
            year_col=column_mapping.get('year'),
            collection_col=column_mapping.get('collection'),
            subset_col=column_mapping.get('subset'),
            card_number_col=column_mapping.get('card_number'),
            rookie_col=column_mapping.get('rookie'),
            graded_col=column_mapping.get('graded'),
        )
        if not top_cards.empty:
            analysis['top_cards_by_value'] = top_cards.to_dict('records')

    if column_mapping.get('price') and column_mapping.get('value'):
        gain_kwargs = dict(
            player_col=column_mapping.get('player'),
            brand_col=column_mapping.get('brand'),
            year_col=column_mapping.get('year'),
            card_number_col=column_mapping.get('card_number'),
        )
        top_gainers = top_cards_by_gain(df, column_mapping['price'], column_mapping['value'],
                                        ascending=False, **gain_kwargs)
        if not top_gainers.empty:
            analysis['top_cards_by_gain'] = top_gainers.to_dict('records')

        top_losers = top_cards_by_gain(df, column_mapping['price'], column_mapping['value'],
                                       ascending=True, **gain_kwargs)
        if not top_losers.empty:
            analysis['bottom_cards_by_gain'] = top_losers.to_dict('records')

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
