import gspread
import pandas as pd
import os
from dotenv import load_dotenv
from config import GOOGLE_SHEET_ID, GOOGLE_API_CREDENTIALS_FILE

# Load environment variables from .env file
load_dotenv()

def load_data_from_google_sheet():
    """Loads data from the Google Sheet into a pandas DataFrame."""
    try:
        # Authenticate with Google
        gc = gspread.service_account(filename=GOOGLE_API_CREDENTIALS_FILE)

        # Open the spreadsheet by ID
        spreadsheet = gc.open_by_id(GOOGLE_SHEET_ID)

        # Select the first worksheet
        worksheet = spreadsheet.worksheet("Feuille 1") # Assuming the sheet name is 'Feuille 1'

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