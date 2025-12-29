"""
Data Processing Module
Handles data transformation, filtering, and unit conversions
"""

import pandas as pd
import numpy as np
from typing import Tuple


class WindDataProcessor:
    """Process and transform wind data for analysis"""

    # Unit conversion factors
    MS_TO_KMH = 3.6

    def __init__(self, df: pd.DataFrame, temporal_resolution: str = "daily"):
        """
        Initialize processor with wind data

        Parameters:
        -----------
        df : pd.DataFrame
            Raw wind data from API
        temporal_resolution : str
            'daily' or 'hourly' data resolution
        """
        self.df = df.copy()
        self.temporal_resolution = temporal_resolution

    def filter_date_range(self, start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
        """Filter data by date range"""
        mask = (self.df.index >= start_date) & (self.df.index <= end_date)
        return self.df.loc[mask].copy()

    def convert_units(self, df: pd.DataFrame, unit: str = "m/s") -> pd.DataFrame:
        """
        Convert wind speed to specified unit

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        unit : str
            Target unit ('m/s' or 'km/h')

        Returns:
        --------
        pd.DataFrame
            Data with converted units
        """
        df_converted = df.copy()

        if unit == "km/h":
            if 'WS10M' in df_converted.columns:
                df_converted['WS10M'] = df_converted['WS10M'] * self.MS_TO_KMH
            if 'WS50M' in df_converted.columns:
                df_converted['WS50M'] = df_converted['WS50M'] * self.MS_TO_KMH

        return df_converted

    def calculate_daily_stats(self, df: pd.DataFrame, height: str = "WS10M") -> pd.DataFrame:
        """Return daily data for specified height"""
        return df[[height, 'WD10M']].copy()

    def calculate_monthly_average(self, df: pd.DataFrame, height: str = "WS10M") -> pd.Series:
        """
        Calculate monthly average wind speed

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        pd.Series
            Monthly average wind speeds
        """
        monthly = df[height].resample('ME').mean()
        return monthly

    def calculate_yearly_average(self, df: pd.DataFrame, height: str = "WS10M") -> pd.Series:
        """
        Calculate yearly average wind speed

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        pd.Series
            Yearly average wind speeds
        """
        yearly = df[height].resample('YE').mean()
        return yearly

    def calculate_annual_mean(self, df: pd.DataFrame, height: str = "WS10M") -> pd.Series:
        """
        Calculate mean wind speed by year (for multi-year comparison)

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        pd.Series
            Mean wind speed per year
        """
        annual = df.groupby(df.index.year)[height].mean()
        annual.index.name = 'Year'
        return annual

    def prepare_heatmap_data(self, df: pd.DataFrame, height: str = "WS10M") -> pd.DataFrame:
        """
        Prepare data for month vs year heatmap

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        pd.DataFrame
            Pivot table with months as rows and years as columns
        """
        df_copy = df.copy()
        df_copy['Year'] = df_copy.index.year
        df_copy['Month'] = df_copy.index.month

        # Calculate mean wind speed for each month-year combination
        heatmap_data = df_copy.groupby(['Month', 'Year'])[height].mean().unstack()

        # Ensure months are in correct order
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        heatmap_data.index = [month_names[i-1] for i in heatmap_data.index]

        return heatmap_data

    def prepare_wind_rose_data(self, df: pd.DataFrame, height: str = "WS10M") -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare data for wind rose diagram

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        tuple
            (wind_speed, wind_direction) arrays
        """
        # Remove NaN values
        valid_data = df[[height, 'WD10M']].dropna()

        wind_speed = valid_data[height].values
        wind_direction = valid_data['WD10M'].values

        return wind_speed, wind_direction

    def get_distribution_data(self, df: pd.DataFrame, height: str = "WS10M") -> pd.Series:
        """
        Get wind speed distribution data

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        pd.Series
            Wind speed data without NaN values
        """
        return df[height].dropna()

    def calculate_statistics(self, df: pd.DataFrame, height: str = "WS10M") -> dict:
        """
        Calculate summary statistics

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data
        height : str
            Wind height parameter ('WS10M' or 'WS50M')

        Returns:
        --------
        dict
            Dictionary with statistical measures
        """
        data = df[height].dropna()

        return {
            "mean": data.mean(),
            "median": data.median(),
            "std": data.std(),
            "min": data.min(),
            "max": data.max(),
            "q25": data.quantile(0.25),
            "q75": data.quantile(0.75)
        }
