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

# 3. Load Data
@st.cache_data
def load_data():
    # Direct URL to the Open Data DC "Child Development Centers" CSV
    url = "https://opendata.dc.gov/api/download/v1/items/48009ae8fbe54157b86586d3e4f10929/csv?layers=33"
    try:
        df = pd.read_csv(url)
        return df
    except Exception as e:
        st.error(f"Failed to download data: {e}")
        return pd.DataFrame() # Return empty if fails

df = load_data()

if not df.empty:
    # --- DEBUGGING: Uncomment the line below if you ever need to see raw column names ---
    # st.write("Available Columns:", df.columns.tolist())

    # 4. Data Cleaning & Engineering
    
    # A. Handle Column Name Variations (The Fix)
    # We look for the column that contains "Capacity" (case insensitive)
    cap_col = [c for c in df.columns if 'capacity' in c.lower()]
    
    if cap_col:
        target_col = cap_col[0] # Use the found column (e.g., 'Total Capacity' or 'CAPACITY')
    else:
        st.error("Could not find a 'Capacity' column. Check data source.")
        target_col = 'Authorized Capacity' # Fallback to prevent crash

    # B. Clean Ward Column
    # Check if 'WARD' or 'Ward' exists
    ward_col = 'WARD' if 'WARD' in df.columns else 'Ward'
    if ward_col in df.columns:
        df['Ward_Clean'] = df[ward_col].astype(str)
    else:
        st.error(f"Ward column not found. Available: {df.columns.tolist()}")

    # C. Clean Capacity Data
    df['Authorized Capacity'] = pd.to_numeric(df[target_col], errors='coerce').fillna(0)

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
        
        # Check for Latitude/Longitude columns (sometimes they are uppercase)
        lat_col = 'LATITUDE' if 'LATITUDE' in df.columns else 'Latitude'
        lon_col = 'LONGITUDE' if 'LONGITUDE' in df.columns else 'Longitude'

        if lat_col in df.columns and lon_col in df.columns:
            fig_map = px.scatter_mapbox(
                df,
                lat=lat_col,
                lon=lon_col,
                color="License Type" if "License Type" in df.columns else None,
                size="Authorized Capacity",
                hover_name="Name" if "Name" in df.columns else df.columns[0],
                hover_data=["Ward_Clean"],
                zoom=10,
                mapbox_style="carto-positron",
                height=500,
                title="Geospatial Distribution of Facilities"
            )
            st.plotly_chart(fig_map, use_container_width=True)
        else:
            st.warning("Latitude/Longitude data not found for mapping.")

    # Right Column: Analysis
    with col_chart:
        st.subheader("📊 Capacity by Ward")
        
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

    # 7. Raw Data Explorer
    with st.expander("📂 View Raw Data Source"):
        st.dataframe(df)

else:
    st.warning("Dataframe is empty. The Open Data API might be down.")