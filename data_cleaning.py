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
        'year', 'quantity', 'qty', 'count', 'number', 'serial_number'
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
        if any(keyword in col for keyword in ['price', 'value', 'cost', 'current_value', 'purchase_price'])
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
    }

    for col in columns:
        col_lower = col.lower()
        if 'player' in col_lower or 'joueur' in col_lower or 'nom' in col_lower:
            mapping['player'] = col
        elif 'sport' in col_lower:
            mapping['sport'] = col
        elif 'brand' in col_lower or 'marque' in col_lower:
            mapping['brand'] = col
        elif 'year' in col_lower or 'anne' in col_lower:
            mapping['year'] = col
        elif 'price' in col_lower or 'cost' in col_lower or 'prix' in col_lower or 'cot' in col_lower or 'investment' in col_lower:
            mapping['price'] = col
        elif 'value' in col_lower or 'valeur' in col_lower or 'current_value' in col_lower:
            mapping['value'] = col
        elif 'rookie' in col_lower or 'recrue' in col_lower:
            mapping['rookie'] = col
        elif 'grad' in col_lower:
            mapping['graded'] = col
        elif 'numb' in col_lower or 'numrot' in col_lower:
            mapping['numbered'] = col
        elif 'collection' in col_lower or 'set' in col_lower:
            mapping['collection'] = col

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
