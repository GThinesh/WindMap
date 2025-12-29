"""
NASA POWER API Client Module
Handles data fetching with caching and error handling
"""

import requests
import pandas as pd
from io import StringIO
from datetime import datetime
import streamlit as st
from typing import Tuple, Optional


class NASAPowerAPIClient:
    """Client for fetching wind data from NASA POWER API"""

    DAILY_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    HOURLY_URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"
    PARAMETERS = ["WS10M", "WS50M", "WD10M"]

    def __init__(self):
        self.session = requests.Session()

    @st.cache_data(ttl=3600, show_spinner="Fetching wind data from NASA POWER API...")
    def fetch_wind_data(_self, latitude: float, longitude: float,
                       start_date: str = "20100101",
                       end_date: str = None,
                       temporal_resolution: str = "daily") -> Optional[pd.DataFrame]:
        """
        Fetch wind data from NASA POWER API

        Parameters:
        -----------
        latitude : float
            Latitude coordinate (-90 to 90)
        longitude : float
            Longitude coordinate (-180 to 180)
        start_date : str
            Start date in YYYYMMDD format
        end_date : str
            End date in YYYYMMDD format (defaults to today)
        temporal_resolution : str
            'daily' or 'hourly' data resolution

        Returns:
        --------
        pd.DataFrame or None
            DataFrame with datetime index and wind parameters
        """

        # Validate coordinates
        if not (-90 <= latitude <= 90):
            raise ValueError(f"Latitude must be between -90 and 90, got {latitude}")
        if not (-180 <= longitude <= 180):
            raise ValueError(f"Longitude must be between -180 and 180, got {longitude}")

        # Default end date to today
        if end_date is None:
            end_date = datetime.now().strftime("%Y%m%d")

        # Select API URL based on temporal resolution
        base_url = _self.HOURLY_URL if temporal_resolution == "hourly" else _self.DAILY_URL

        # Build API request
        params = {
            "parameters": ",".join(_self.PARAMETERS),
            "community": "RE",
            "longitude": longitude,
            "latitude": latitude,
            "start": start_date,
            "end": end_date,
            "format": "CSV"
        }

        try:
            response = _self.session.get(base_url, params=params, timeout=30)
            response.raise_for_status()

            # Parse CSV response
            csv_data = response.text

            # Skip metadata lines (NASA POWER API includes header comments)
            lines = csv_data.split('\n')
            data_start = 0
            for i, line in enumerate(lines):
                if line.startswith('YEAR'):
                    data_start = i
                    break

            # Parse CSV from data start
            csv_content = '\n'.join(lines[data_start:])
            df = pd.read_csv(StringIO(csv_content))

            # Construct datetime index based on temporal resolution
            if temporal_resolution == "hourly":
                # Hourly data has YEAR, MO, DY, HR columns
                df['DATE'] = pd.to_datetime(
                    df[['YEAR', 'MO', 'DY', 'HR']].rename(
                        columns={'YEAR': 'year', 'MO': 'month', 'DY': 'day', 'HR': 'hour'}
                    )
                )
                df.set_index('DATE', inplace=True)
                df.drop(['YEAR', 'MO', 'DY', 'HR'], axis=1, inplace=True)
            else:
                # Daily data has YEAR, MO, DY columns
                df['DATE'] = pd.to_datetime(
                    df[['YEAR', 'MO', 'DY']].rename(columns={'YEAR': 'year', 'MO': 'month', 'DY': 'day'})
                )
                df.set_index('DATE', inplace=True)
                df.drop(['YEAR', 'MO', 'DY'], axis=1, inplace=True)

            # Replace missing values (-999) with NaN
            df.replace(-999, pd.NA, inplace=True)

            # Convert to numeric (handles any string values)
            for col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            return df

        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {str(e)}")
            return None
        except Exception as e:
            st.error(f"Data processing error: {str(e)}")
            return None

    def validate_data_quality(self, df: pd.DataFrame) -> dict:
        """
        Validate data quality and return statistics

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data DataFrame

        Returns:
        --------
        dict
            Dictionary with data quality metrics
        """
        if df is None or df.empty:
            return {"status": "empty", "message": "No data available"}

        total_records = len(df)
        quality_stats = {
            "total_records": total_records,
            "date_range": f"{df.index.min().date()} to {df.index.max().date()}",
            "parameters": {}
        }

        for param in df.columns:
            missing = df[param].isna().sum()
            missing_pct = (missing / total_records) * 100
            quality_stats["parameters"][param] = {
                "missing_count": int(missing),
                "missing_percentage": round(missing_pct, 2),
                "valid_count": int(total_records - missing)
            }

        return quality_stats
