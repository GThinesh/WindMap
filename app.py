"""
Wind Data Visualization Dashboard
Interactive web application for exploring NASA POWER wind data
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import folium
import folium.plugins
from streamlit_folium import st_folium
import matplotlib.pyplot as plt

from api_client import NASAPowerAPIClient
from data_processor import WindDataProcessor
from visualizations import WindDataVisualizer


# Page configuration
st.set_page_config(
    page_title="Wind Analytics Dashboard",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E86AB;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'raw_data' not in st.session_state:
        st.session_state.raw_data = None
    if 'latitude' not in st.session_state:
        st.session_state.latitude = 9.6615  # Jaffna, Sri Lanka
    if 'longitude' not in st.session_state:
        st.session_state.longitude = 80.0255  # Jaffna, Sri Lanka
    if 'temporal_resolution' not in st.session_state:
        st.session_state.temporal_resolution = "daily"


def render_header():
    """Render application header"""
    st.markdown('<h1 class="main-header">🌬️ Wind Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Advanced Wind Data Visualization using NASA POWER API</p>',
               unsafe_allow_html=True)


def render_location_selector():
    """Render location selection interface"""
    st.sidebar.header("📍 Location Selection")

    # Location input method
    input_method = st.sidebar.radio(
        "Select input method:",
        ["Interactive Map", "Manual Coordinates"],
        index=0
    )

    if input_method == "Interactive Map":
        st.sidebar.info("🗺️ Click anywhere on the map to select a location")

        # Map tile selection
        tile_option = st.sidebar.selectbox(
            "Map Style:",
            ["OpenStreetMap", "Satellite", "Terrain", "Dark Mode"],
            index=0
        )

        # Map tile URLs
        tile_mapping = {
            "OpenStreetMap": "OpenStreetMap",
            "Satellite": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "Terrain": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
            "Dark Mode": "https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.png"
        }

        # Tile attribution
        tile_attr = {
            "OpenStreetMap": "OpenStreetMap",
            "Satellite": "Esri",
            "Terrain": "Esri",
            "Dark Mode": "Stadia Maps"
        }

        # Create folium map centered on current location
        if tile_option == "OpenStreetMap":
            m = folium.Map(
                location=[st.session_state.latitude, st.session_state.longitude],
                zoom_start=8,
                tiles=tile_mapping[tile_option]
            )
        else:
            m = folium.Map(
                location=[st.session_state.latitude, st.session_state.longitude],
                zoom_start=8,
                tiles=tile_mapping[tile_option],
                attr=tile_attr[tile_option]
            )

        # Add fullscreen button
        folium.plugins.Fullscreen(
            position='topleft',
            title='Fullscreen',
            title_cancel='Exit fullscreen',
            force_separate_button=True
        ).add_to(m)

        # Add measure control
        folium.plugins.MeasureControl(
            position='bottomleft',
            primary_length_unit='kilometers',
            secondary_length_unit='miles',
            primary_area_unit='sqkilometers',
            secondary_area_unit='acres'
        ).add_to(m)

        # Add minimap
        minimap = folium.plugins.MiniMap(toggle_display=True)
        m.add_child(minimap)

        # Add mouse position display
        folium.plugins.MousePosition(
            position='bottomright',
            separator=' | ',
            prefix='Coordinates: ',
            lat_first=True,
            num_digits=4
        ).add_to(m)

        # Add click functionality
        m.add_child(folium.LatLngPopup())

        # Add current location marker with custom icon
        folium.Marker(
            [st.session_state.latitude, st.session_state.longitude],
            popup=folium.Popup(
                f"""<div style='width: 200px'>
                <b>Selected Location</b><br>
                Latitude: {st.session_state.latitude:.4f}°<br>
                Longitude: {st.session_state.longitude:.4f}°<br>
                <i>Click anywhere to change</i>
                </div>""",
                max_width=250
            ),
            tooltip=f"📍 Current: ({st.session_state.latitude:.4f}, {st.session_state.longitude:.4f})",
            icon=folium.Icon(color='red', icon='map-pin', prefix='fa')
        ).add_to(m)

        # Add circle around selected location
        folium.Circle(
            location=[st.session_state.latitude, st.session_state.longitude],
            radius=5000,  # 5km radius
            color='red',
            fill=True,
            fillColor='red',
            fillOpacity=0.1,
            popup='5km radius'
        ).add_to(m)

        # Render map in sidebar with larger height
        with st.sidebar:
            map_data = st_folium(m, width=300, height=350, key="location_map")

        # Update coordinates from map click
        if map_data and map_data.get('last_clicked'):
            st.session_state.latitude = map_data['last_clicked']['lat']
            st.session_state.longitude = map_data['last_clicked']['lng']
            st.rerun()

    else:
        # Manual coordinate input
        st.session_state.latitude = st.sidebar.number_input(
            "Latitude:",
            min_value=-90.0,
            max_value=90.0,
            value=st.session_state.latitude,
            step=0.1,
            format="%.4f"
        )

        st.session_state.longitude = st.sidebar.number_input(
            "Longitude:",
            min_value=-180.0,
            max_value=180.0,
            value=st.session_state.longitude,
            step=0.1,
            format="%.4f"
        )

    # Display current coordinates
    st.sidebar.success(f"**Current Location:**\nLat: {st.session_state.latitude:.4f}\nLon: {st.session_state.longitude:.4f}")


def render_data_controls():
    """Render data fetching controls"""
    st.sidebar.header("📅 Data Parameters")

    # Temporal resolution toggle
    st.sidebar.subheader("⏱️ Temporal Resolution")
    temporal_resolution = st.sidebar.radio(
        "Select data resolution:",
        ["Daily", "Hourly"],
        index=0,
        help="Daily: Aggregated daily averages (1981-present)\nHourly: Hourly measurements (2001-present, limited range recommended)"
    )
    st.session_state.temporal_resolution = temporal_resolution.lower()

    # Adjust default dates based on resolution
    if st.session_state.temporal_resolution == "hourly":
        default_start = datetime.now() - timedelta(days=30)  # Last 30 days for hourly
        min_date = datetime(2001, 1, 1)
        st.sidebar.info("⚠️ Hourly data: Use shorter date ranges (< 3 months recommended)")
    else:
        default_start = datetime(2020, 1, 1)
        min_date = datetime(1981, 1, 1)

    default_end = datetime.now()

    # Date range selection
    start_date = st.sidebar.date_input(
        "Start Date:",
        value=default_start,
        min_value=min_date,
        max_value=default_end
    )

    end_date = st.sidebar.date_input(
        "End Date:",
        value=default_end,
        min_value=start_date,
        max_value=datetime.now()
    )

    # Fetch data button
    if st.sidebar.button("🔄 Fetch Wind Data", type="primary", use_container_width=True):
        with st.spinner(f"Fetching {st.session_state.temporal_resolution} data from NASA POWER API..."):
            try:
                api_client = NASAPowerAPIClient()
                df = api_client.fetch_wind_data(
                    latitude=st.session_state.latitude,
                    longitude=st.session_state.longitude,
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                    temporal_resolution=st.session_state.temporal_resolution
                )

                if df is not None and not df.empty:
                    st.session_state.raw_data = df
                    st.session_state.data_loaded = True
                    st.sidebar.success("✅ Data loaded successfully!")

                    # Show data quality metrics
                    quality = api_client.validate_data_quality(df)
                    with st.sidebar.expander("📊 Data Quality Report"):
                        st.write(f"**Total Records:** {quality['total_records']}")
                        st.write(f"**Date Range:** {quality['date_range']}")
                        for param, stats in quality['parameters'].items():
                            st.write(f"**{param}:** {stats['valid_count']} valid, {stats['missing_count']} missing ({stats['missing_percentage']:.1f}%)")
                else:
                    st.sidebar.error("❌ Failed to load data")

            except Exception as e:
                st.sidebar.error(f"❌ Error: {str(e)}")


def render_visualization_controls():
    """Render visualization controls"""
    if not st.session_state.data_loaded:
        return None, None, None, None

    st.sidebar.header("🎨 Visualization Controls")

    # Wind height selection
    height = st.sidebar.selectbox(
        "Wind Height:",
        ["WS10M", "WS50M"],
        format_func=lambda x: f"{x.replace('WS', '')} (10 meters)" if "10" in x else f"{x.replace('WS', '')} (50 meters)"
    )

    # Unit selection
    unit = st.sidebar.selectbox(
        "Wind Speed Unit:",
        ["m/s", "km/h"]
    )

    # Date range filter
    df = st.session_state.raw_data
    min_date = df.index.min().date()
    max_date = df.index.max().date()

    date_range = st.sidebar.date_input(
        "Filter Date Range:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Wind direction overlay toggle
    show_direction = st.sidebar.checkbox("Show Wind Direction Data", value=True)

    return height, unit, date_range, show_direction


def render_visualizations(height, unit, date_range, show_direction):
    """Render all visualizations"""
    if not st.session_state.data_loaded:
        st.info("👈 Select a location and fetch wind data to begin analysis")
        return

    # Process data
    processor = WindDataProcessor(
        st.session_state.raw_data,
        temporal_resolution=st.session_state.temporal_resolution
    )

    # Apply date filter
    if len(date_range) == 2:
        filtered_df = processor.filter_date_range(
            pd.Timestamp(date_range[0]),
            pd.Timestamp(date_range[1])
        )
    else:
        filtered_df = st.session_state.raw_data.copy()

    # Convert units
    filtered_df = processor.convert_units(filtered_df, unit)

    # Check if data is available
    if filtered_df.empty:
        st.warning("No data available for the selected date range")
        return

    # Initialize visualizer
    viz = WindDataVisualizer()

    # Show data info badge
    resolution_emoji = "📅" if st.session_state.temporal_resolution == "daily" else "⏰"
    st.info(f"{resolution_emoji} **Data Resolution:** {st.session_state.temporal_resolution.title()} | **Records:** {len(filtered_df):,} | **Date Range:** {filtered_df.index.min().date()} to {filtered_df.index.max().date()}")

    # Create tabs for different visualizations
    if st.session_state.temporal_resolution == "hourly":
        # For hourly data, show more relevant visualizations
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
            "📈 Time Series",
            "📊 Hourly Patterns",
            "🔥 Month-Hour Heatmap",
            "📦 Box Plot (Month-Hour)",
            "📅 Daily Aggregates",
            "📉 Distribution",
            "🌹 Wind Rose",
            "📋 Statistics"
        ])
    else:
        # For daily data, show all visualizations
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
            "📈 Daily Time Series",
            "📊 Monthly Average",
            "📅 Yearly Average",
            "🔄 Annual Comparison",
            "📦 Box Plot (Year-Month)",
            "📉 Distribution",
            "🔥 Heatmap",
            "🌹 Wind Rose",
            "📋 Statistics"
        ])

    # Render based on temporal resolution
    if st.session_state.temporal_resolution == "hourly":
        # Hourly data visualizations
        with tab1:
            st.subheader("Hourly Wind Speed Time Series")
            daily_data = processor.calculate_daily_stats(filtered_df, height)
            fig = viz.plot_daily_time_series(daily_data, height, unit)
            st.pyplot(fig)

        with tab2:
            st.subheader("Hourly Patterns (Diurnal Cycle)")
            # Group by hour of day
            hourly_pattern = filtered_df.groupby(filtered_df.index.hour)[height].mean()
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.plot(hourly_pattern.index, hourly_pattern.values, marker='o', linewidth=2, markersize=8)
            ax.set_xlabel("Hour of Day", fontsize=12, fontweight='bold')
            ax.set_ylabel(f"Average Wind Speed ({unit})", fontsize=12, fontweight='bold')
            ax.set_title(f"Average Hourly Wind Pattern at {height.replace('WS', '')}", fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.set_xticks(range(0, 24))
            plt.tight_layout()
            st.pyplot(fig)

        with tab3:
            st.subheader("Month-Hour Heatmap (Average Wind Speed)")
            # Create month-hour heatmap
            import seaborn as sns
            import numpy as np

            df_copy = filtered_df.copy()
            df_copy['Month'] = df_copy.index.month
            df_copy['Hour'] = df_copy.index.hour

            # Create pivot table: rows=hours, columns=months
            heatmap_data = df_copy.groupby(['Hour', 'Month'])[height].mean().unstack()

            # Reorder to start from hour 0-23
            heatmap_data = heatmap_data.reindex(range(24))

            # Create heatmap
            fig, ax = plt.subplots(figsize=(14, 10))
            sns.heatmap(heatmap_data, annot=True, fmt='.2f', cmap='YlOrRd',
                       cbar_kws={'label': f'Wind Speed ({unit})'},
                       linewidths=0.5, linecolor='gray', ax=ax)

            ax.set_xlabel("Month", fontsize=12, fontweight='bold')
            ax.set_ylabel("Hour of Day", fontsize=12, fontweight='bold')
            ax.set_title(f"Wind Speed Heatmap (Hour vs Month) at {height.replace('WS', '')}",
                        fontsize=14, fontweight='bold', pad=20)

            # Set month labels
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            ax.set_xticklabels([month_names[int(col)-1] if col <= 12 else ''
                               for col in heatmap_data.columns], rotation=45, ha='right')

            plt.tight_layout()
            st.pyplot(fig)

            st.info("💡 **Insight:** This heatmap reveals diurnal and seasonal patterns. Darker colors indicate higher wind speeds at specific hour-month combinations.")

        with tab4:
            st.subheader("Wind Speed Distribution by Month-Hour")

            # Month filter controls
            col1, col2 = st.columns([3, 1])
            with col1:
                month_names = ['All Months', 'January', 'February', 'March', 'April', 'May', 'June',
                              'July', 'August', 'September', 'October', 'November', 'December']
                selected_month_name = st.selectbox(
                    "Filter by Month:",
                    month_names,
                    index=0,
                    key="month_filter_boxplot"
                )

            with col2:
                if st.button("🔄 Reset", key="reset_month_boxplot", use_container_width=True):
                    st.session_state.month_filter_boxplot = 'All Months'
                    st.rerun()

            # Determine selected month number (None for all months)
            selected_month = None if selected_month_name == 'All Months' else month_names.index(selected_month_name)

            # Generate plot
            fig = viz.plot_boxplot_month_hour(filtered_df, height, unit, selected_month)
            st.pyplot(fig)

            if selected_month is None:
                st.info("📊 **Reading the plot:** Each box represents wind speed distribution for a specific month-hour combination (e.g., Jan-00h, Jan-01h). Box shows Q1-Q3 range, red line is median.")
            else:
                st.info(f"📊 **Viewing:** {selected_month_name} hourly wind patterns. Each box shows distribution for that hour across all {selected_month_name} days in the dataset.")

        with tab5:
            st.subheader("Daily Aggregates")
            daily_agg = filtered_df.resample('D')[height].agg(['mean', 'min', 'max'])
            fig, ax = plt.subplots(figsize=(14, 6))
            ax.plot(daily_agg.index, daily_agg['mean'], label='Daily Mean', linewidth=2)
            ax.fill_between(daily_agg.index, daily_agg['min'], daily_agg['max'], alpha=0.3, label='Min-Max Range')
            ax.set_xlabel("Date", fontsize=12, fontweight='bold')
            ax.set_ylabel(f"Wind Speed ({unit})", fontsize=12, fontweight='bold')
            ax.set_title(f"Daily Aggregated Wind Speed at {height.replace('WS', '')}", fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            st.pyplot(fig)

        with tab6:
            st.subheader("Wind Speed Distribution")
            distribution_data = processor.get_distribution_data(filtered_df, height)
            fig = viz.plot_distribution(distribution_data, height, unit)
            st.pyplot(fig)

        with tab7:
            st.subheader("Wind Rose Diagram")
            wind_speed, wind_direction = processor.prepare_wind_rose_data(filtered_df, height)
            if len(wind_speed) > 0:
                fig = viz.plot_wind_rose(wind_speed, wind_direction, height, unit)
                st.pyplot(fig)
            else:
                st.warning("Insufficient data for wind rose diagram")

    else:
        # Daily data visualizations
        with tab1:
            st.subheader("Daily Wind Speed Time Series")
            daily_data = processor.calculate_daily_stats(filtered_df, height)
            fig = viz.plot_daily_time_series(daily_data, height, unit)
            st.pyplot(fig)

            if show_direction and 'WD10M' in filtered_df.columns:
                with st.expander("📍 View Wind Direction Data"):
                    direction_df = filtered_df[['WD10M']].dropna()
                    st.line_chart(direction_df)

        with tab2:
            st.subheader("Monthly Average Wind Speed")
            monthly_data = processor.calculate_monthly_average(filtered_df, height)
            fig = viz.plot_monthly_average(monthly_data, height, unit)
            st.pyplot(fig)

        with tab3:
            st.subheader("Yearly Average Wind Speed")
            yearly_data = processor.calculate_yearly_average(filtered_df, height)
            fig = viz.plot_yearly_average(yearly_data, height, unit)
            st.pyplot(fig)

        with tab4:
            st.subheader("Annual Mean Wind Speed Comparison")
            annual_data = processor.calculate_annual_mean(filtered_df, height)
            fig = viz.plot_annual_mean_comparison(annual_data, height, unit)
            st.pyplot(fig)

        with tab5:
            st.subheader("Wind Speed Distribution by Year-Month")
            fig = viz.plot_boxplot_year_month(filtered_df, height, unit)
            st.pyplot(fig)
            st.info("📊 **Reading the plot:** Each box represents wind speed distribution for a specific year-month combination (e.g., 2020-Jan, 2020-Feb). Box shows Q1-Q3 range, red line is median.")

        with tab6:
            st.subheader("Wind Speed Distribution")
            distribution_data = processor.get_distribution_data(filtered_df, height)
            fig = viz.plot_distribution(distribution_data, height, unit)
            st.pyplot(fig)

        with tab7:
            st.subheader("Wind Speed Heatmap (Month vs Year)")
            heatmap_data = processor.prepare_heatmap_data(filtered_df, height)
            fig = viz.plot_heatmap(heatmap_data, height, unit)
            st.pyplot(fig)

        with tab8:
            st.subheader("Wind Rose Diagram")
            wind_speed, wind_direction = processor.prepare_wind_rose_data(filtered_df, height)

            if len(wind_speed) > 0:
                fig = viz.plot_wind_rose(wind_speed, wind_direction, height, unit)
                st.pyplot(fig)
            else:
                st.warning("Insufficient data for wind rose diagram")

        with tab9:
            st.subheader("Statistical Summary")
            stats = processor.calculate_statistics(filtered_df, height)
            fig = viz.plot_statistics_summary(stats, height, unit)
            st.pyplot(fig)

            # Display raw statistics in columns
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Mean Wind Speed", f"{stats['mean']:.2f} {unit}")
                st.metric("Std Deviation", f"{stats['std']:.2f} {unit}")
            with col2:
                st.metric("Median Wind Speed", f"{stats['median']:.2f} {unit}")
                st.metric("Min Wind Speed", f"{stats['min']:.2f} {unit}")
            with col3:
                st.metric("Max Wind Speed", f"{stats['max']:.2f} {unit}")
                st.metric("IQR", f"{stats['q75'] - stats['q25']:.2f} {unit}")


def main():
    """Main application function"""
    # Initialize
    initialize_session_state()

    # Render header
    render_header()

    # Render sidebar controls
    render_location_selector()
    render_data_controls()
    height, unit, date_range, show_direction = render_visualization_controls()

    # Render main content
    render_visualizations(height, unit, date_range, show_direction)

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Data Source:** NASA POWER API")
    st.sidebar.markdown("**Built with:** Streamlit, Pandas, Matplotlib")


if __name__ == "__main__":
    main()
