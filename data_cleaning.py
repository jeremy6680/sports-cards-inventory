import pandas as pd
import re
from typing import Optional, Any

# ---------------------------
# Helper to parse numeric values
# ---------------------------
def parse_numeric(value: Any) -> Optional[float]:
    if pd.isna(value):
        return None
    s = str(value).strip()
    # Remove currency symbols and spaces
    s = re.sub(r'[^\d,.-]', '', s)
    # Replace non-breaking spaces
    s = s.replace('\xa0', '')
    # Handle European decimal comma
    if s.count(',') == 1 and s.count('.') == 0:
        s = s.replace(',', '.')
    # Remove remaining thousands separators
    s = s.replace(',', '')
    try:
        return float(s)
    except ValueError:
        return None

def normalize_column_name(col_name: str) -> str:
    col_name = col_name.lower()
    col_name = col_name.replace(' ', '_')
    col_name = col_name.replace('-', '_')
    col_name = re.sub(r'[àáâãäå]', 'a', col_name)
    col_name = re.sub(r'[èéêë]', 'e', col_name)
    col_name = re.sub(r'[ìíîï]', 'i', col_name)
    col_name = re.sub(r'[òóôõö]', 'o', col_name)
    col_name = re.sub(r'[ùúûü]', 'u', col_name)
    col_name = re.sub(r'[ýÿ]', 'y', col_name)
    col_name = re.sub(r'[^a-z0-9_]', '', col_name)
    col_name = re.sub(r'_+', '_', col_name)
    col_name = col_name.strip('_')
    return col_name

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return df

    df = df.copy()

    # 1️⃣ Normalize column names
    df.columns = [normalize_column_name(str(col)) for col in df.columns]

    # 2️⃣ REMOVE DUPLICATE COLUMNS (CRITICAL)
    df = df.loc[:, ~df.columns.duplicated()]

    numeric_columns = [
        'price', 'cost', 'value', 'current_value', 'purchase_price',
        'year', 'quantity', 'qty', 'count', 'number', 'serial_number',
        'investiss', 'valeur', 'prix', 'tarif',
    ]

    # 3️⃣ Numeric coercion
    for col in df.columns:
        if any(keyword in col for keyword in numeric_columns):
            df[col] = df[col].apply(parse_numeric)


    for col in df.columns:
        if any(keyword in col for keyword in numeric_columns):
            df[col] = pd.to_numeric(df[col], errors='coerce')

    date_columns = ['date', 'purchase_date', 'acquisition_date', 'created_at']
    for col in df.columns:
        if any(keyword in col for keyword in date_columns):
            df[col] = pd.to_datetime(df[col], errors='coerce')

    object_columns = df.select_dtypes(include=['object']).columns.tolist()
    for col in object_columns:
        try:
            df[col] = df[col].fillna('').astype(str).str.strip()
            df[col] = df[col].replace('', None)
        except (AttributeError, TypeError):
            pass

    # Identify columns that should retain NaN if they failed numeric conversion (financial metrics)
    # This relies on the normalized column names containing 'price' or 'value'
    financial_cols_to_keep_nan = [
        col for col in df.columns
        if any(keyword in col for keyword in ['price', 'value', 'cost', 'current_value', 'purchase_price', 'valeur', 'prix', 'investiss', 'tarif'])
    ]

    # Fill NaN values with 0 for numeric columns, *unless* they are identified as financial columns
    for col in df.select_dtypes(include=['number']).columns:
        if col not in financial_cols_to_keep_nan:
            df[col] = df[col].fillna(0)

    return df


def get_column_mapping(df: pd.DataFrame) -> dict:
    # Use normalized column names (df.columns are already normalized)
    columns = df.columns.tolist()
    mapping = {
        'player': None,
        'sport': None,
        'brand': None,
        'year': None,
        'price': None,
        'value': None,
        'rookie': None,
        'graded': None,
        'numbered': None,
        'collection': None,
        'subset': None,
        'card_number': None,
    }

    for col in columns:
        col_lower = col.lower()
        if mapping['player'] is None and ('player' in col_lower or 'joueur' in col_lower or 'nom' in col_lower):
            mapping['player'] = col
        if mapping['sport'] is None and 'sport' in col_lower:
            mapping['sport'] = col
        if mapping['brand'] is None and ('brand' in col_lower or 'marque' in col_lower):
            mapping['brand'] = col
        if mapping['year'] is None and ('year' in col_lower or 'anne' in col_lower):
            mapping['year'] = col
        if mapping['rookie'] is None and ('rookie' in col_lower or 'recrue' in col_lower):
            mapping['rookie'] = col
        if mapping['graded'] is None and 'grad' in col_lower:
            mapping['graded'] = col
        if mapping['numbered'] is None and ('numb' in col_lower or 'numrot' in col_lower):
            mapping['numbered'] = col
        if mapping['collection'] is None and ('collection' in col_lower or 'set' in col_lower):
            mapping['collection'] = col
        if mapping['subset'] is None and ('subset' in col_lower or 'serie' in col_lower or
                                          'parallel' in col_lower or 'parallele' in col_lower or
                                          'variante' in col_lower or 'insert' in col_lower):
            mapping['subset'] = col
        if mapping['card_number'] is None and ('card_no' in col_lower or 'card_number' in col_lower or
                                               'num_carte' in col_lower or
                                               ('numero' in col_lower and 'numrot' not in col_lower)):
            mapping['card_number'] = col

    # Price/investment: prefer total investment column over individual purchase price,
    # and exclude sale-related columns (prix_vente, prix_transaction).
    price_priority = [
        lambda c: 'investiss' in c,
        lambda c: 'prix_dachat' in c or 'purchase' in c or 'prix_achat' in c,
        lambda c: ('price' in c or 'cost' in c or 'prix' in c) and 'vente' not in c and 'transaction' not in c,
    ]
    for check in price_priority:
        for col in columns:
            if check(col.lower()):
                mapping['price'] = col
                break
        if mapping['price']:
            break

    # Current value: prefer explicit valeur_usd/eur over generic valeur,
    # and exclude plus_value (gain/loss) columns.
    value_priority = [
        lambda c: 'valeur_usd' in c or 'valeur_eur' in c or 'current_value' in c,
        lambda c: ('valeur' in c or 'value' in c) and 'plus' not in c,
    ]
    for check in value_priority:
        for col in columns:
            if check(col.lower()):
                mapping['value'] = col
                break
        if mapping['value']:
            break

    return mapping

if __name__ == "__main__":
    from data_loader import load_data_from_google_sheet

    df = load_data_from_google_sheet()
    if df is not None:
        print("Original columns:", df.columns.tolist())

        cleaned_df = clean_dataframe(df)
        print("\nCleaned columns:", cleaned_df.columns.tolist())

        print("\nColumn mapping:")
        mapping = get_column_mapping(cleaned_df)
        for key, value in mapping.items():
            print(f"  {key}: {value}")

        print(f"\nData shape: {cleaned_df.shape}")
        print("\nFirst few rows:")
        print(cleaned_df.head())
