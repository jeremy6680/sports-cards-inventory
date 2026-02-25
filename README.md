# Sports Cards Inventory

A Python-based web application for analyzing and visualizing a personal sports cards collection stored in Google Sheets.

## Live Demo

The app is deployed on Railway: https://web-production-5165a.up.railway.app/

- **Username:** Jeremy
- **Password:** sports-cards

## Features

- **Google Sheets Integration**: Automatically loads inventory data from Google Sheets
- **Data Analysis**: Comprehensive statistical analysis using pandas
- **Financial Tracking**: Monitor investment, current value, and gain/loss
- **Interactive Visualizations**: Charts and graphs using Plotly
- **Web Dashboard**: Clean, modern interface built with Flask

## Project Structure

```
sports-cards-inventory/
│
├── app.py                    # Flask web application
├── data_loader.py            # Google Sheets data loader
├── data_cleaning.py          # Data normalization and cleaning
├── analysis.py               # Statistical analysis functions
├── config.py                 # Configuration management
│
├── templates/                # HTML templates
│   ├── index.html
│   └── error.html
│
├── static/                   # Static assets
│   └── css/
│       └── style.css
│
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (not committed)
├── .env.example              # Example environment configuration
│
├── test_setup.py             # Setup verification script
├── PROJECT_OVERVIEW.md       # Detailed project documentation
├── SETUP_GUIDE.md            # Quick setup guide
└── README.md                 # This file
```

## Prerequisites

- Python 3.8 or higher
- Google Cloud Project with Sheets API enabled
- Google Service Account with JSON credentials
- Google Sheet with sports cards inventory

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API
4. Create a Service Account:
   - Go to "IAM & Admin" > "Service Accounts"
   - Click "Create Service Account"
   - Give it a name and description
   - Click "Create and Continue"
   - Skip the optional steps
   - Click "Done"
5. Create credentials:
   - Click on the service account you just created
   - Go to the "Keys" tab
   - Click "Add Key" > "Create New Key"
   - Choose "JSON" format
   - Save the JSON file securely
6. Share your Google Sheet with the service account email

### 3. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and set your values:

```env
GOOGLE_SHEET_ID=your_google_sheet_id_here
GOOGLE_API_CREDENTIALS_FILE=/absolute/path/to/credentials.json
```

To find your Google Sheet ID:

- Open your Google Sheet
- Look at the URL: `https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`
- Copy the part between `/d/` and `/edit`

### 4. Prepare Your Google Sheet

Your Google Sheet should have a worksheet named "Actuelles" with columns for:

- Player name
- Sport
- Brand
- Year
- Price/Cost
- Current Value
- Rookie status
- Graded status
- Numbered status
- Collection/Set

The column names can be in any language, and the application will automatically map them.

## Running the Application

### Test Data Loading

First, test if data loading works:

```bash
python data_loader.py
```

### Test Data Cleaning

Test the data cleaning pipeline:

```bash
python data_cleaning.py
```

### Test Analysis

Test the statistical analysis:

```bash
python analysis.py
```

### Start the Web Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

Once the application is running:

1. Visit `http://localhost:5000` in your web browser
2. The dashboard will display:
   - Collection overview statistics
   - Financial metrics
   - Interactive charts
   - Top cards rankings
   - Best performing brands and years

## API Endpoints

- `GET /` - Main dashboard
- `GET /api/data` - JSON API for all analysis data
- `GET /charts/sport` - Sports distribution chart
- `GET /charts/player` - Player distribution chart
- `GET /charts/year` - Year distribution chart
- `GET /charts/value-distribution` - Value distribution histogram

## Analysis Features

### Collection Metrics

- Total number of cards
- Breakdown by sport, brand, year
- Rookie cards count
- Graded cards count
- Numbered cards count

### Financial Metrics

- Total investment
- Total current value
- Total gain/loss (absolute and percentage)
- Average, minimum, and maximum values

### Rankings

- Top cards by total value
- Top cards by gain/loss
- Best performing brands
- Best performing years

## Troubleshooting

### "Failed to load data from Google Sheets"

- Verify your Google Sheet ID is correct in `.env`
- Check that the service account has access to the sheet
- Ensure the credentials JSON file path is correct
- Verify the worksheet name is "Actuelles"

### "Column not found" errors

- Check that your Google Sheet has the required columns
- The application uses flexible column matching, but essential columns are needed:
  - Player name
  - Price/Cost
  - Current Value

### Module import errors

- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're using Python 3.8 or higher

## Development

To extend the application:

1. Add new analysis functions in `analysis.py`
2. Create new visualization endpoints in `app.py`
3. Update templates in `templates/` for new views
4. Follow the design principles in `PROJECT_OVERVIEW.md`

## Security Notes

- Never commit `.env` file or credentials JSON to version control
- Keep your service account credentials secure
- The application is intended for personal use, not production deployment
- No authentication is implemented by default

## License

This is a personal project. Use it as you wish.

## Future Enhancements

- SQLite database backend for caching
- Card value tracking over time
- External price source integration
- CSV/PDF export functionality
- Write-back capabilities to Google Sheets
- Streamlit alternative dashboard
