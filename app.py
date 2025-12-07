import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(page_title="OSSE Equity Dashboard", layout="wide")

# 2. Header & Strategic Context
st.title("🎓 OSSE Early Childhood Equity Dashboard")
st.markdown("""
**Objective:** Analyze the distribution of Child Development Centers across DC Wards to identify capacity gaps and support the 2026-2030 Strategic Plan for equitable access.
*Data Source: Open Data DC (Live API Connection)*
""")

# 3. Load Data (Cached for performance)
@st.cache_data
def load_data():
    # Direct URL to the Open Data DC "Child Development Centers" CSV
    url = "https://opendata.dc.gov/api/download/v1/items/48009ae8fbe54157b86586d3e4f10929/csv?layers=33"
    df = pd.read_csv(url)
    return df

try:
    df = load_data()
    
    # 4. Data Cleaning & Engineering
    # Rename columns for clarity if needed
    if 'WARD' in df.columns:
        df['Ward_Clean'] = df['WARD'].astype(str)
    elif 'Ward' in df.columns:
        df['Ward_Clean'] = df['Ward'].astype(str)
    else:
        st.error("Ward column not found. Check data source.")

    # Convert Capacity to numeric, coercing errors
    df['Authorized Capacity'] = pd.to_numeric(df['Authorized Capacity'], errors='coerce').fillna(0)

    # 5. Key Metrics Row
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Centers", len(df))
    col2.metric("Total Student Capacity", f"{int(df['Authorized Capacity'].sum()):,}")
    col3.metric("Avg. Capacity per Center", f"{int(df['Authorized Capacity'].mean())}")

    st.markdown("---")

    # 6. Interactive Visualizations
    
    # Left Column: Map
    col_map, col_chart = st.columns([2, 1])
    
    with col_map:
        st.subheader("📍 Facility Locations by License Type")
        # Plotly Map
        fig_map = px.scatter_mapbox(
            df,
            lat="Latitude",
            lon="Longitude",
            color="License Type", # e.g., Child Development Center vs Home
            size="Authorized Capacity",
            hover_name="Name",
            hover_data=["Address", "Ward_Clean"],
            zoom=10,
            mapbox_style="carto-positron",
            height=500,
            title="Geospatial Distribution of Facilities"
        )
        st.plotly_chart(fig_map, use_container_width=True)

    # Right Column: Analysis
    with col_chart:
        st.subheader("📊 Capacity by Ward")
        
        # Group by Ward
        ward_stats = df.groupby('Ward_Clean')['Authorized Capacity'].sum().reset_index()
        ward_stats = ward_stats.sort_values('Ward_Clean')
        
        fig_bar = px.bar(
            ward_stats,
            x='Ward_Clean',
            y='Authorized Capacity',
            color='Authorized Capacity',
            color_continuous_scale='Blues',
            title="Total Student Seats per Ward"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        st.info("""
        **Strategic Insight:**
        Notice the disparity between Wards. Wards with high capacity but lower population density may indicate over-saturation, while high-density Wards with low capacity indicate "Child Care Deserts" requiring intervention.
        """)

    # 7. Raw Data Explorer (for transparency)
    with st.expander("📂 View Raw Data Source"):
        st.dataframe(df)

except Exception as e:
    st.error(f"Error loading data: {e}")