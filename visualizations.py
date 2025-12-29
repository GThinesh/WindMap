"""
Visualization Module
Creates all wind data visualizations using Matplotlib and Seaborn
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from windrose import WindroseAxes
from matplotlib.figure import Figure
from typing import Tuple


class WindDataVisualizer:
    """Create comprehensive wind data visualizations"""

    def __init__(self, style: str = "seaborn-v0_8-darkgrid"):
        """
        Initialize visualizer with style settings

        Parameters:
        -----------
        style : str
            Matplotlib style to use
        """
        # Set style
        plt.style.use(style)
        sns.set_palette("husl")

        # Color schemes
        self.primary_color = "#2E86AB"
        self.secondary_color = "#A23B72"
        self.heatmap_cmap = "YlOrRd"

    def plot_daily_time_series(self, df: pd.DataFrame, height: str, unit: str) -> Figure:
        """
        Plot daily wind speed time series

        Parameters:
        -----------
        df : pd.DataFrame
            Daily wind data
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(14, 5))

        ax.plot(df.index, df[height], color=self.primary_color, linewidth=0.8, alpha=0.7)
        ax.fill_between(df.index, df[height], alpha=0.3, color=self.primary_color)

        ax.set_xlabel("Date", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_title(f"Daily Wind Speed at {height.replace('WS', '')} - Time Series",
                    fontsize=14, fontweight='bold', pad=20)

        ax.grid(True, alpha=0.3, linestyle='--')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return fig

    def plot_monthly_average(self, monthly_data: pd.Series, height: str, unit: str) -> Figure:
        """
        Plot monthly average wind speed

        Parameters:
        -----------
        monthly_data : pd.Series
            Monthly averaged data
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(14, 6))

        bars = ax.bar(range(len(monthly_data)), monthly_data.values,
                     color=self.primary_color, alpha=0.8, edgecolor='black', linewidth=1.2)

        # Color bars by intensity
        norm = plt.Normalize(vmin=monthly_data.min(), vmax=monthly_data.max())
        colors = plt.cm.YlOrRd(norm(monthly_data.values))
        for bar, color in zip(bars, colors):
            bar.set_facecolor(color)

        ax.set_xlabel("Month", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"Average Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_title(f"Monthly Average Wind Speed at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)

        # Format x-axis labels
        ax.set_xticks(range(len(monthly_data)))
        ax.set_xticklabels([date.strftime('%Y-%m') for date in monthly_data.index],
                          rotation=45, ha='right')

        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        plt.tight_layout()

        return fig

    def plot_yearly_average(self, yearly_data: pd.Series, height: str, unit: str) -> Figure:
        """
        Plot yearly average wind speed

        Parameters:
        -----------
        yearly_data : pd.Series
            Yearly averaged data
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        bars = ax.bar(range(len(yearly_data)), yearly_data.values,
                     color=self.secondary_color, alpha=0.8, edgecolor='black', linewidth=1.2)

        # Add value labels on bars
        for i, (bar, value) in enumerate(zip(bars, yearly_data.values)):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                   f'{value:.2f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax.set_xlabel("Year", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"Average Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_title(f"Yearly Average Wind Speed at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)

        ax.set_xticks(range(len(yearly_data)))
        ax.set_xticklabels([date.year for date in yearly_data.index], rotation=45, ha='right')

        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        plt.tight_layout()

        return fig

    def plot_annual_mean_comparison(self, annual_data: pd.Series, height: str, unit: str) -> Figure:
        """
        Plot annual mean comparison (multi-year)

        Parameters:
        -----------
        annual_data : pd.Series
            Annual mean data by year
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Line plot with markers
        ax.plot(annual_data.index, annual_data.values,
               marker='o', markersize=10, linewidth=2.5,
               color=self.primary_color, markerfacecolor=self.secondary_color,
               markeredgecolor='black', markeredgewidth=1.5)

        # Add horizontal mean line
        overall_mean = annual_data.mean()
        ax.axhline(overall_mean, color='red', linestyle='--', linewidth=2, alpha=0.7,
                  label=f'Overall Mean: {overall_mean:.2f} {unit}')

        ax.set_xlabel("Year", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"Mean Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_title(f"Annual Mean Wind Speed Comparison at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)

        ax.grid(True, alpha=0.3, linestyle='--')
        ax.legend(loc='best', fontsize=11, framealpha=0.9)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return fig

    def plot_distribution(self, wind_speed_data: pd.Series, height: str, unit: str) -> Figure:
        """
        Plot wind speed distribution (histogram + KDE)

        Parameters:
        -----------
        wind_speed_data : pd.Series
            Wind speed data
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Histogram
        n, bins, patches = ax.hist(wind_speed_data, bins=50, alpha=0.6,
                                   color=self.primary_color, edgecolor='black',
                                   density=True, label='Histogram')

        # Color bars by height
        norm = plt.Normalize(vmin=bins.min(), vmax=bins.max())
        colors = plt.cm.YlOrRd(norm(bins[:-1]))
        for patch, color in zip(patches, colors):
            patch.set_facecolor(color)

        # KDE overlay
        ax2 = ax.twinx()
        wind_speed_data.plot.kde(ax=ax2, linewidth=3, color='darkred',
                                label='KDE', alpha=0.8)
        ax2.set_ylabel("Density (KDE)", fontsize=12, fontweight='bold')

        ax.set_xlabel(f"Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_ylabel("Frequency (Normalized)", fontsize=12, fontweight='bold')
        ax.set_title(f"Wind Speed Distribution at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)

        # Combine legends
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=11)

        ax.grid(True, alpha=0.3, axis='y', linestyle='--')
        plt.tight_layout()

        return fig

    def plot_heatmap(self, heatmap_data: pd.DataFrame, height: str, unit: str) -> Figure:
        """
        Plot month vs year heatmap

        Parameters:
        -----------
        heatmap_data : pd.DataFrame
            Pivot table with months x years
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(14, 8))

        # Create heatmap
        sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap=self.heatmap_cmap,
                   cbar_kws={'label': f'Wind Speed ({unit})'}, linewidths=0.5,
                   linecolor='gray', ax=ax)

        ax.set_xlabel("Year", fontsize=12, fontweight='bold')
        ax.set_ylabel("Month", fontsize=12, fontweight='bold')
        ax.set_title(f"Wind Speed Heatmap (Month vs Year) at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)

        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()

        return fig

    def plot_wind_rose(self, wind_speed: np.ndarray, wind_direction: np.ndarray,
                      height: str, unit: str) -> Figure:
        """
        Plot wind rose diagram

        Parameters:
        -----------
        wind_speed : np.ndarray
            Wind speed values
        wind_direction : np.ndarray
            Wind direction values (degrees)
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig = plt.figure(figsize=(10, 10))
        ax = WindroseAxes.from_ax(fig=fig)

        ax.bar(wind_direction, wind_speed, normed=True, opening=0.8, edgecolor='white',
              bins=np.arange(0, wind_speed.max() + 2, 2), cmap=plt.cm.YlOrRd)

        ax.set_title(f"Wind Rose Diagram at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_legend(title=f"Wind Speed ({unit})", loc='best', fontsize=10)

        plt.tight_layout()

        return fig

    def plot_statistics_summary(self, stats: dict, height: str, unit: str) -> Figure:
        """
        Plot summary statistics as a visual panel

        Parameters:
        -----------
        stats : dict
            Dictionary with statistical measures
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.axis('off')

        # Create text summary
        summary_text = f"""
        Wind Speed Statistics at {height.replace('WS', '')}
        {'='*50}

        Mean:           {stats['mean']:.2f} {unit}
        Median:         {stats['median']:.2f} {unit}
        Std Deviation:  {stats['std']:.2f} {unit}

        Minimum:        {stats['min']:.2f} {unit}
        Maximum:        {stats['max']:.2f} {unit}

        25th Percentile: {stats['q25']:.2f} {unit}
        75th Percentile: {stats['q75']:.2f} {unit}
        """

        ax.text(0.1, 0.5, summary_text, fontsize=14, family='monospace',
               verticalalignment='center', bbox=dict(boxstyle='round',
               facecolor='wheat', alpha=0.5))

        plt.tight_layout()

        return fig

    def plot_boxplot_year_month(self, df: pd.DataFrame, height: str, unit: str) -> Figure:
        """
        Plot box plot for daily data showing distribution by year-month combination

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data with datetime index
        height : str
            Wind height parameter
        unit : str
            Unit label

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(18, 6))

        # Prepare data
        df_copy = df.copy()
        df_copy['Year'] = df_copy.index.year
        df_copy['Month'] = df_copy.index.month
        df_copy['YearMonth'] = df_copy.index.to_period('M')

        # Get unique year-month combinations sorted
        year_months = sorted(df_copy['YearMonth'].unique())

        # Prepare data for box plot
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        boxplot_data = []
        labels = []
        for ym in year_months:
            data = df_copy[df_copy['YearMonth'] == ym][height].dropna()
            if len(data) > 0:
                boxplot_data.append(data)
                # Format as "YYYY-Mon"
                year = ym.year
                month = ym.month
                labels.append(f"{year}-{month_names[month-1]}")

        # Create box plot
        bp = ax.boxplot(boxplot_data, labels=labels, patch_artist=True,
                       boxprops=dict(facecolor=self.primary_color, alpha=0.7),
                       medianprops=dict(color='red', linewidth=2),
                       whiskerprops=dict(linewidth=1.5),
                       capprops=dict(linewidth=1.5))

        ax.set_xlabel("Year-Month", fontsize=12, fontweight='bold')
        ax.set_ylabel(f"Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.set_title(f"Wind Speed Distribution by Year-Month at {height.replace('WS', '')}",
                    fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')

        # Rotate labels and adjust frequency based on data size
        n_labels = len(labels)
        if n_labels > 24:
            # Show every 3rd label if more than 24 months
            tick_positions = range(0, n_labels, 3)
            ax.set_xticks([i+1 for i in tick_positions])
            ax.set_xticklabels([labels[i] for i in tick_positions], rotation=45, ha='right')
        else:
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

        plt.tight_layout()
        return fig

    def plot_boxplot_month_hour(self, df: pd.DataFrame, height: str, unit: str, selected_month: int = None) -> Figure:
        """
        Plot box plot for hourly data showing distribution by month-hour combination

        Parameters:
        -----------
        df : pd.DataFrame
            Wind data with datetime index
        height : str
            Wind height parameter
        unit : str
            Unit label
        selected_month : int, optional
            Specific month (1-12) to filter, None for all months

        Returns:
        --------
        Figure
            Matplotlib figure
        """
        # Prepare data
        df_copy = df.copy()
        df_copy['Month'] = df_copy.index.month
        df_copy['Hour'] = df_copy.index.hour

        # Get unique month-hour combinations
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        # Filter by selected month if specified
        if selected_month is not None:
            df_copy = df_copy[df_copy['Month'] == selected_month]
            months = [selected_month]
            fig, ax = plt.subplots(figsize=(14, 6))
        else:
            months = sorted(df_copy['Month'].unique())
            fig, ax = plt.subplots(figsize=(20, 6))

        hours = sorted(df_copy['Hour'].unique())

        boxplot_data = []
        labels = []

        for month in months:
            for hour in hours:
                data = df_copy[(df_copy['Month'] == month) & (df_copy['Hour'] == hour)][height].dropna()
                if len(data) > 0:
                    boxplot_data.append(data)
                    # Format as "Mon-HHh" or just "HHh" if single month
                    if selected_month is not None:
                        labels.append(f"{hour:02d}h")
                    else:
                        labels.append(f"{month_names[month-1]}-{hour:02d}h")

        # Create box plot
        bp = ax.boxplot(boxplot_data, labels=labels, patch_artist=True,
                       boxprops=dict(facecolor=self.primary_color, alpha=0.7),
                       medianprops=dict(color='red', linewidth=2),
                       whiskerprops=dict(linewidth=1.5),
                       capprops=dict(linewidth=1.5))

        # Set labels and title based on filter
        if selected_month is not None:
            ax.set_xlabel("Hour of Day", fontsize=12, fontweight='bold')
            ax.set_title(f"Wind Speed Distribution by Hour - {month_names[selected_month-1]} at {height.replace('WS', '')}",
                        fontsize=14, fontweight='bold', pad=20)
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=10)
        else:
            ax.set_xlabel("Month-Hour", fontsize=12, fontweight='bold')
            ax.set_title(f"Wind Speed Distribution by Month-Hour at {height.replace('WS', '')}",
                        fontsize=14, fontweight='bold', pad=20)
            # Adjust label display based on data size
            n_labels = len(labels)
            if n_labels > 50:
                # Show every 6th label (every 6 hours)
                tick_positions = range(0, n_labels, 6)
                ax.set_xticks([i+1 for i in tick_positions])
                ax.set_xticklabels([labels[i] for i in tick_positions], rotation=90, ha='right', fontsize=8)
            elif n_labels > 24:
                # Show every 3rd label
                tick_positions = range(0, n_labels, 3)
                ax.set_xticks([i+1 for i in tick_positions])
                ax.set_xticklabels([labels[i] for i in tick_positions], rotation=90, ha='right', fontsize=9)
            else:
                plt.setp(ax.xaxis.get_majorticklabels(), rotation=90, ha='right', fontsize=9)

        ax.set_ylabel(f"Wind Speed ({unit})", fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        return fig
