import os
from dotenv import load_dotenv

load_dotenv() 

GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
GOOGLE_API_CREDENTIALS_FILE = os.getenv("GOOGLE_API_CREDENTIALS_FILE")