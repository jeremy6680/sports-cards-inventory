import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_API_CREDENTIALS_FILE = os.getenv("GOOGLE_API_CREDENTIALS_FILE")
GOOGLE_API_CREDENTIALS_JSON = os.getenv("GOOGLE_API_CREDENTIALS_JSON")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "Sheet1")  # Name of the worksheet to load

APP_USERNAME = os.getenv("APP_USERNAME")
APP_PASSWORD = os.getenv("APP_PASSWORD")