# 📊 Advertising Dashboard

> Integrated dashboard system that consolidates data from Notion and Google Sheets

[한국어 가이드는 여기를 클릭하세요 (Click here for Korean guide)](README_KR.md)

## Features

- 📊 **KPI Dashboard**: Real-time monitoring of subscription fees, pending amounts, and ad spending
- 📈 **Weekly/Monthly Analytics**: Trend analysis with interactive charts
- 🎯 **Goal Tracking**: Achievement rate visualization with gauge charts
- 📋 **Data Tables**: Filterable and sortable data views with CSV export
- 🔄 **Auto Refresh**: Automated data synchronization from Notion and Google Sheets

## Tech Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **APIs**: Notion API, Google Sheets API

## Quick Start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup API credentials**
   - Copy `.env.example` to `.env`
   - Add your Notion API token and database ID
   - Add your Google Sheets API credentials

3. **Run the dashboard**
   ```bash
   streamlit run dashboard.py
   ```
   Or double-click `run.bat` (Windows)

## Documentation

For detailed setup instructions, see [README_KR.md](README_KR.md) (Korean)

## Project Structure

```
ad-dashboard/
├── dashboard.py          # Main Streamlit dashboard
├── fetch_data.py        # Data collection from Notion & Google Sheets
├── utils.py             # Utility functions
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
└── README_KR.md       # Detailed Korean guide
```

## Requirements

- Python 3.8+
- Notion account with API access
- Google Cloud project with Sheets API enabled

## License

Educational and personal use
