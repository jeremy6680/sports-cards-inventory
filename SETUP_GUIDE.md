# Quick Setup Guide

## Installation Steps

### 1. Create a Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Google Sheets Access

1. **Create a Google Cloud Project**
   - Visit: https://console.cloud.google.com/
   - Click "Create Project"
   - Give it a name like "Sports Cards Inventory"

2. **Enable Google Sheets API**
   - In your project, go to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

3. **Create Service Account Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Name it (e.g., "sports-cards-reader")
   - Skip optional steps, click "Done"
   - Click on the service account you created
   - Go to "Keys" tab
   - Click "Add Key" > "Create New Key"
   - Choose "JSON" and download the file
   - Save it securely (e.g., `credentials.json`)

4. **Share Your Google Sheet**
   - Open the JSON credentials file
   - Find the `client_email` field
   - Copy the email address
   - Open your Google Sheet
   - Click "Share"
   - Paste the service account email
   - Give it "Viewer" access
   - Uncheck "Notify people"
   - Click "Share"

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
GOOGLE_SHEET_ID=1A2B3C4D5E6F7G8H9I0J
GOOGLE_API_CREDENTIALS_FILE=/absolute/path/to/credentials.json
```

**Finding your Sheet ID:**
- URL: `https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`
- Copy the part between `/d/` and `/edit`

### 5. Verify Setup

Test data loading:
```bash
python3 data_loader.py
```

You should see your data printed with no errors.

### 6. Run the Application

```bash
python3 app.py
```

Visit: http://localhost:5000

## Expected Google Sheet Format

Your sheet should have a worksheet named **"Actuelles"** with columns such as:

- Player/Joueur
- Sport
- Brand/Marque
- Year/Année
- Price/Prix/Cost/Coût
- Value/Valeur
- Rookie/Recrue
- Graded/Gradé
- Numbered/Numéroté
- Collection/Set

The application automatically detects column names in English or French.

## Troubleshooting

### "No module named 'dotenv'"
```bash
pip install -r requirements.txt
```

### "Failed to load data"
- Check that `.env` has correct values
- Verify the service account email has access to your sheet
- Make sure the credentials file path is absolute
- Confirm worksheet name is "Actuelles"

### "Worksheet not found"
- Open your Google Sheet
- Check the tab name at the bottom
- Update `data_loader.py` line 20 if needed:
  ```python
  worksheet = spreadsheet.worksheet("YOUR_WORKSHEET_NAME")
  ```

### Permission Denied
- Make sure you shared the sheet with the service account email
- Check that the credentials JSON file is readable

## Next Steps

Once everything works:

1. Explore the dashboard at http://localhost:5000
2. Check the various charts and statistics
3. Review the code to understand the analysis
4. Customize the analysis functions in `analysis.py`
5. Add new visualizations in `app.py`
6. Modify the templates for your needs

## Production Deployment

For production use:

1. Set `debug=False` in `app.py`
2. Use a production WSGI server (gunicorn, uwsgi)
3. Set up proper environment variable management
4. Consider adding authentication
5. Implement caching for better performance
6. Add error monitoring

Example with gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```
