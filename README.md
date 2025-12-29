# 🌬️ Wind Analytics Dashboard

An interactive web application for advanced wind data visualization using NASA POWER API data.

## Features

### 🎯 Core Capabilities
- **Interactive Location Selection**: Click-to-select map interface or manual coordinate input
- **Real-time Data Fetching**: Direct integration with NASA POWER API
- **Multi-scale Temporal Analysis**: Daily, monthly, yearly, and multi-year comparisons
- **Dual Height Analysis**: Compare wind patterns at 10m and 50m heights
- **Unit Conversion**: Toggle between m/s and km/h
- **Date Range Filtering**: Focus on specific time periods

### 📊 Visualizations

1. **Daily Time Series**: Track wind speed variations over time with trend visualization
2. **Monthly Averages**: Identify seasonal patterns with color-coded intensity bars
3. **Yearly Averages**: Compare annual wind resources with value annotations
4. **Annual Mean Comparison**: Multi-year trend analysis with overall mean reference
5. **Distribution Analysis**: Histogram + KDE for statistical wind speed distribution
6. **Heatmap**: Month vs Year matrix showing wind intensity patterns
7. **Wind Rose Diagram**: Directional analysis showing wind speed by direction
8. **Statistical Summary**: Comprehensive statistical measures (mean, median, std, quartiles)

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download this repository**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:
```bash
streamlit run app.py
```

4. **Access the dashboard**:
Open your browser to `http://localhost:8501`

## Usage Guide

### 1. Select Location
- **Interactive Map**: Click anywhere on the map to select coordinates
- **Manual Input**: Enter latitude (-90 to 90) and longitude (-180 to 180)

### 2. Configure Data Parameters
- Set start and end dates (data available from 1981 to present)
- Click "Fetch Wind Data" to retrieve data from NASA POWER API
- Review data quality report to check completeness

### 3. Customize Visualizations
- **Wind Height**: Choose between 10m or 50m measurements
- **Units**: Switch between m/s and km/h
- **Date Filter**: Narrow analysis to specific date ranges
- **Direction Toggle**: Show/hide wind direction overlays

### 4. Explore Visualizations
Navigate through 8 comprehensive tabs to analyze wind patterns from multiple perspectives.

## Architecture

### Modular Design

```
WindMap/
├── app.py                 # Main Streamlit application
├── api_client.py          # NASA POWER API client with caching
├── data_processor.py      # Data transformation and analysis
├── visualizations.py      # Matplotlib plotting functions
└── requirements.txt       # Python dependencies
```

### Key Components

**`NASAPowerAPIClient`**
- Handles API requests with automatic caching (1 hour TTL)
- Validates coordinates and date ranges
- Processes CSV responses into clean DataFrames
- Replaces missing values (-999) with NaN

**`WindDataProcessor`**
- Date range filtering
- Unit conversions (m/s ↔ km/h)
- Temporal aggregations (daily, monthly, yearly, annual)
- Heatmap and wind rose data preparation
- Statistical calculations

**`WindDataVisualizer`**
- Generates 8 different plot types
- Consistent styling with Seaborn color palettes
- Publication-quality figures with clear labels
- Color-coded intensity visualization

## Data Source

**NASA POWER API**
- Parameters: WS10M, WS50M, WD10M
- Temporal Coverage: 1981-present
- Spatial Resolution: 0.5° x 0.5°
- Update Frequency: Daily
- Data Source: [NASA POWER Project](https://power.larc.nasa.gov/)

## Technical Highlights

✅ **Caching**: API responses cached to minimize redundant calls
✅ **Error Handling**: Graceful handling of missing data and API failures
✅ **Validation**: Coordinate and date range validation
✅ **Responsive UI**: Wide layout optimized for desktop analysis
✅ **Data Quality**: Built-in quality reporting and statistics
✅ **Modular Code**: Clean separation of concerns for maintainability

## Example Use Cases

### Renewable Energy Analysis
Assess wind resource potential for wind farm site selection by analyzing multi-year average wind speeds and directional patterns.

### Climate Studies
Identify long-term wind pattern changes and seasonal variations through heatmap and annual comparison visualizations.

### Aviation Planning
Evaluate wind conditions for airport operations using daily time series and wind rose diagrams.

### Environmental Research
Study wind dynamics for air quality modeling, pollutant dispersion, or ecological studies.

## Troubleshooting

**API Request Fails**
- Check internet connection
- Verify coordinates are within valid ranges
- Ensure date range is not too large (recommend <5 years per request)

**Missing Data**
- NASA POWER data may have gaps for certain locations/dates
- Check data quality report in sidebar
- Try different date ranges

**Visualization Issues**
- Ensure sufficient data is available (minimum 30 days recommended)
- Wind rose requires both speed and direction data
- Heatmap requires at least 1 full year of data

## Future Enhancements

Potential improvements:
- Export functionality (CSV, PNG)
- Comparative analysis (multiple locations)
- Weibull distribution fitting
- Power density calculations
- Custom color scheme selection
- PDF report generation

## License

This project uses data from NASA POWER, which is freely available for use.

## Acknowledgments

- **NASA POWER Project**: For providing free access to global meteorological data
- **Streamlit**: For the excellent web app framework
- **Matplotlib/Seaborn**: For powerful visualization capabilities
