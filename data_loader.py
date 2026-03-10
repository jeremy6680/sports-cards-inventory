import gspread
import pandas as pd
import json

from config import GOOGLE_SHEET_ID, GOOGLE_API_CREDENTIALS_FILE, GOOGLE_API_CREDENTIALS_JSON, GOOGLE_SHEET_NAME


def load_data_from_google_sheet():
    """Loads data from the Google Sheet into a pandas DataFrame."""
    try:
        # Authenticate with Google — prefer JSON env var (production), fall back to file (local)
        if GOOGLE_API_CREDENTIALS_JSON:
            gc = gspread.service_account_from_dict(json.loads(GOOGLE_API_CREDENTIALS_JSON))
        else:
            gc = gspread.service_account(filename=GOOGLE_API_CREDENTIALS_FILE)

        # Open the spreadsheet by ID
        spreadsheet = gc.open_by_key(GOOGLE_SHEET_ID)

        # Select the worksheet by name (configured via GOOGLE_SHEET_NAME env var)
        worksheet = spreadsheet.worksheet(GOOGLE_SHEET_NAME)

        # Get all records as a list of dictionaries
        records = worksheet.get_all_records()

        # Convert to pandas DataFrame
        df = pd.DataFrame(records)

        return df

    except Exception as e:
        print(f"Error loading data from Google Sheet: {e}")
        return None

if __name__ == "__main__":
    df = load_data_from_google_sheet()
    if df is not None:
        print("Data loaded successfully:")
        print(df.head())
        print(f"Total rows: {len(df)}")
    else:
        print("Failed to load data.")