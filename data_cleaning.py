import pandas as pd
import re
from typing import Optional, Any


# ─────────────────────────────────────────────────────────────────────────────
# COLUMN MAPPING — single source of truth
#
# Maps semantic keys to the exact normalized column names produced by
# normalize_column_name() from the French Google Sheet headers.
#
# If you rename a column in the sheet, update the right-hand value here.
# ─────────────────────────────────────────────────────────────────────────────

COLUMN_MAP: dict[str, str] = {
    # Identity
    "player":          "joueur",
    "sport":           "sport",
    "brand":           "marque",
    "year":            "annee",
    "collection":      "collection",
    "subset":          "subset",
    "card_number":     "numero",

    # Card attributes
    "rookie":          "rookie_card",
    "grading":         "grading",          # raw value: "PSA 10", "BGS 9.5", "Raw", ...
    "numbered":        "serie_numerotee",  # raw value: "087/499", "1/1", "" ...

    # Financials (EUR -- preferred currency)
    "investment":      "investissement",   # total cost incl. grading fees
    "value_eur":       "valeur_eur",       # current market value in EUR
    "value_usd":       "valeur_usd",       # current market value in USD
    "gain_loss":       "plus_value_estimee",
    "purchase_eur":    "prix_dachat_eur",  # purchase price only (no grading)
    "grading_fee":     "tarif_grading_eur",
    "sale_price":      "prix_vente",
    "sale_tx":         "prix_transaction",

    # Provenance & dates
    "purchase_venue":  "lieu_achat",
    "date_purchase":   "date_achat",
    "date_listed":     "date_mise_en_vente",
    "date_sold":       "date_vente",
    "platform":        "plateforme",
    "in_collectibles": "repertorie_dans_collectibles",
    "notes":           "notes",
}


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def normalize_column_name(col_name: str) -> str:
    """Convert a raw Google Sheet header to a safe snake_case identifier.

    Steps:
    1. Lowercase
    2. Replace spaces / hyphens with underscores
    3. Transliterate accented characters to ASCII
    4. Strip non-alphanumeric characters (parentheses, currency symbols...)
    5. Collapse consecutive underscores
    6. Strip leading / trailing underscores
    """
    col_name = col_name.lower()
    col_name = col_name.replace(' ', '_').replace('-', '_')
    col_name = re.sub(r'[àáâãäå]', 'a', col_name)
    col_name = re.sub(r'[èéêë]',   'e', col_name)
    col_name = re.sub(r'[ìíîï]',   'i', col_name)
    col_name = re.sub(r'[òóôõö]',  'o', col_name)
    col_name = re.sub(r'[ùúûü]',   'u', col_name)
    col_name = re.sub(r'[ýÿ]',     'y', col_name)
    col_name = re.sub(r'[^a-z0-9_]', '', col_name)
    col_name = re.sub(r'_+', '_', col_name)
    return col_name.strip('_')


def parse_numeric(value: Any) -> Optional[float]:
    """Parse a European-formatted numeric string to float.

    Handles:
    - Currency symbols and spaces ("$", "EUR", non-breaking spaces)
    - European decimal comma: "1,50" -> 1.5
    - Thousands separators: "1.234,56" or "1,234.56"
    - Empty strings and NaN -> None
    """
    if pd.isna(value):
        return None
    s = str(value).strip()
    if not s:
        return None
    s = re.sub(r'[^\d,.-]', '', s)
    s = s.replace('\xa0', '')
    if not s or s in ('.', ',', '-'):
        return None
    if s.count(',') == 1 and s.count('.') == 0:
        s = s.replace(',', '.')
    else:
        s = s.replace(',', '')
    try:
        return float(s)
    except ValueError:
        return None


def _resolve_grading(value: Any) -> tuple:
    """Split a raw grading string into (grader, grade).

    Examples:
        'PSA 10'  -> ('PSA', '10')
        'BGS 9.5' -> ('BGS', '9.5')
        'Raw'     -> ('Raw', None)
        ''        -> (None, None)
    """
    if not value or pd.isna(value) or str(value).strip() == '':
        return (None, None)
    s = str(value).strip()
    match = re.match(r'^([A-Za-z]+)\s+([\d.]+)$', s)
    if match:
        return (match.group(1).upper(), match.group(2))
    return (s, None)


def _is_rookie(value: Any) -> bool:
    """Return True only when the rookie flag is a meaningful positive value.

    The sheet uses 'RC', '-', or empty string.
    """
    if not value or pd.isna(value):
        return False
    s = str(value).strip().lower()
    return s in ('rc', 'yes', 'oui', '1', 'true')


def _is_numbered(value: Any) -> bool:
    """Return True when the card has a print-run number like '087/499'."""
    if not value or pd.isna(value):
        return False
    s = str(value).strip()
    return bool(re.search(r'\d', s)) and '/' in s


def _rename_colliding_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Disambiguate columns that collide after normalisation.

    "Prix d'achat ($)" and "Prix d'achat (EUR)" both normalise to
    'prix_dachat'. We rename them to 'prix_dachat_usd' / 'prix_dachat_eur'
    before de-duplication so neither is silently dropped.
    Same applies to 'Tarif grading'.
    """
    seen: dict = {}
    new_names: list = []

    suffix_map = {
        'prix_dachat':   ['prix_dachat_usd', 'prix_dachat_eur'],
        'tarif_grading': ['tarif_grading_usd', 'tarif_grading_eur'],
    }

    for col in df.columns:
        if col in suffix_map:
            idx = seen.get(col, 0)
            aliases = suffix_map[col]
            new_names.append(aliases[idx] if idx < len(aliases) else f"{col}_{idx}")
            seen[col] = idx + 1
        else:
            new_names.append(col)
            seen[col] = seen.get(col, 0) + 1

    df.columns = new_names
    return df


# ─────────────────────────────────────────────────────────────────────────────
# Main cleaning pipeline
# ─────────────────────────────────────────────────────────────────────────────

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Full cleaning pipeline: normalize -> deduplicate -> parse -> enrich.

    Returns a clean DataFrame with:
    - Normalised snake_case column names
    - Disambiguated collision columns (prix_dachat_eur, tarif_grading_eur)
    - Numeric types for all financial columns
    - datetime types for all date columns
    - Boolean 'is_rookie', 'is_graded', 'is_numbered' helper columns
    - Derived 'grader' and 'grade_score' columns from raw 'grading'
    - Totals row stripped (last sheet row is a SUM row, not a card)
    """
    if df is None or df.empty:
        return df

    df = df.copy()

    # -- 1. Normalize all column headers --------------------------------------
    df.columns = [normalize_column_name(str(col)) for col in df.columns]

    # -- 2. Disambiguate colliding column names BEFORE de-duplication ---------
    df = _rename_colliding_columns(df)

    # -- 3. Drop any remaining duplicate columns (safety net) -----------------
    df = df.loc[:, ~df.columns.duplicated()]

    # -- 4. Strip the totals row ----------------------------------------------
    # The last row of the Google Sheet is a SUM row with no joueur/sport.
    identity_cols = [c for c in ('joueur', 'sport') if c in df.columns]
    if identity_cols:
        mask_empty = df[identity_cols].apply(
            lambda col: col.astype(str).str.strip().isin(['', 'nan', 'None'])
        ).all(axis=1)
        df = df[~mask_empty].copy()

    # -- 5. Parse financial columns (explicit list, never keyword matching) ---
    financial_cols = [
        'investissement', 'valeur_eur', 'valeur_usd', 'plus_value_estimee',
        'prix_dachat_eur', 'prix_dachat_usd',
        'tarif_grading_eur', 'tarif_grading_usd',
        'prix_vente', 'prix_transaction',
    ]
    for col in financial_cols:
        if col in df.columns:
            df[col] = df[col].apply(parse_numeric)

    # -- 6. Parse the year as integer -----------------------------------------
    if 'annee' in df.columns:
        df['annee'] = pd.to_numeric(df['annee'], errors='coerce').astype('Int64')

    # -- 7. Parse date columns ------------------------------------------------
    date_cols = ['date_achat', 'date_mise_en_vente', 'date_vente']
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')

    # -- 8. Normalise text columns (strip whitespace, replace empty with None) -
    text_cols = df.select_dtypes(include=['object']).columns.tolist()
    for col in text_cols:
        try:
            df[col] = df[col].fillna('').astype(str).str.strip()
            df[col] = df[col].replace({'': None, 'nan': None, 'None': None})
        except (AttributeError, TypeError):
            pass

    # -- 9. Derive enriched boolean / split columns ---------------------------

    if 'rookie_card' in df.columns:
        df['is_rookie'] = df['rookie_card'].apply(_is_rookie)

    if 'serie_numerotee' in df.columns:
        df['is_numbered'] = df['serie_numerotee'].apply(_is_numbered)
        df['numbered_print_run'] = df['serie_numerotee'].apply(
            lambda v: str(v).strip() if _is_numbered(v) else None
        )

    if 'grading' in df.columns:
        grading_parsed = df['grading'].apply(_resolve_grading)
        df['grader']      = grading_parsed.apply(lambda t: t[0])
        df['grade_score'] = grading_parsed.apply(
            lambda t: float(t[1]) if t[1] is not None else None
        )
        df['is_graded'] = df['grader'].apply(
            lambda g: g is not None and str(g).lower() != 'raw'
        )

    return df


def get_column_mapping(df: pd.DataFrame) -> dict:
    """Return a semantic -> actual-column-name mapping for the cleaned DataFrame.

    Thin wrapper around COLUMN_MAP — only returns keys whose target column
    actually exists in the DataFrame. Also exposes 'price' and 'value' aliases
    expected by analysis.py and app.py.
    """
    present = df.columns.tolist()

    mapping: dict = {
        key: col if col in present else None
        for key, col in COLUMN_MAP.items()
    }

    mapping['price'] = mapping.get('investment')  # -> 'investissement'
    mapping['value'] = mapping.get('value_eur')   # -> 'valeur_eur'

    return mapping


# ─────────────────────────────────────────────────────────────────────────────
# CLI helper -- run as `python data_cleaning.py` to inspect pipeline output
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    from data_loader import load_data_from_google_sheet

    df = load_data_from_google_sheet()
    if df is not None:
        print("Original columns:", df.columns.tolist())

        cleaned_df = clean_dataframe(df)
        print("\nCleaned columns:", cleaned_df.columns.tolist())
        print(f"\nRows after cleaning: {len(cleaned_df)} (totals row stripped)")

        print("\nColumn mapping:")
        mapping = get_column_mapping(cleaned_df)
        for key, val in mapping.items():
            status = 'OK' if val and val in cleaned_df.columns else 'MISSING'
            print(f"  {key:20s} -> {str(val or 'None'):30s} [{status}]")

        print("\nDerived columns sample:")
        derived = ['is_rookie', 'is_numbered', 'numbered_print_run',
                   'grader', 'grade_score', 'is_graded']
        for col in derived:
            if col in cleaned_df.columns:
                print(f"  {col}: {cleaned_df[col].value_counts().to_dict()}")

        print("\nFirst 3 rows (financial columns):")
        fin_cols = ['joueur', 'investissement', 'valeur_eur', 'plus_value_estimee']
        print(cleaned_df[[c for c in fin_cols if c in cleaned_df.columns]].head(3))