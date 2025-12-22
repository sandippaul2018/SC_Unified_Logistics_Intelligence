"""
Logistics Control Tower - Main Streamlit Application
====================================================
Author: Sandip Paul
Date: December 16, 2025

Interactive dashboard for logistics operations with:
- Real-time shipment tracking on world map
- Risk zone visualization
- Customer filtering and status monitoring
- AI copilot integration (coming soon)
"""

import streamlit as st
import pandas as pd
import folium
from folium import Circle, Marker
from streamlit_folium import st_folium
import os


# ===================================================================
# PAGE CONFIGURATION
# ===================================================================

st.set_page_config(
    page_title="Logistics Control Tower",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ===================================================================
# DATA LOADING FUNCTIONS
# ===================================================================

@st.cache_data
def load_shipments():
    """Load shipments data from CSV."""
    path = "data/synthetic/shipments.csv"
    if os.path.exists(path):
        df = pd.read_csv(path)
        return df
    else:
        st.error(f"❌ Shipments file not found: {path}")
        return pd.DataFrame()


@st.cache_data
def load_orders():
    """Load orders data from CSV."""
    path = "data/synthetic/orders.csv"
    if os.path.exists(path):
        df = pd.read_csv(path)
        return df
    else:
        st.error(f"❌ Orders file not found: {path}")
        return pd.DataFrame()


@st.cache_data
def load_risks():
    """Load risk zones data from CSV."""
    path = "data/synthetic/risks.csv"
    if os.path.exists(path):
        df = pd.read_csv(path)
        return df
    else:
        st.error(f"❌ Risks file not found: {path}")
        return pd.DataFrame()


# ===================================================================
# MAP VISUALIZATION FUNCTIONS
# ===================================================================

def create_control_tower_map(shipments_df, risks_df):
    """
    Create an interactive Folium map with risk zones and shipment markers.
    
    Args:
        shipments_df: Filtered shipments dataframe
        risks_df: Risk zones dataframe
    
    Returns:
        folium.Map: Interactive map object
    """
    # Initialize map centered on Atlantic Ocean (to show global routes)
    m = folium.Map(
        location=[30, -30],
        zoom_start=3,
        tiles="OpenStreetMap"
    )
    
    # Step 1: Draw Risk Zones (Red Circles)
    for _, risk in risks_df.iterrows():
        Circle(
            location=[risk['Lat'], risk['Long']],
            radius=risk['Radius_km'] * 1000,  # Convert km to meters
            color='red',
            fill=True,
            fillColor='red',
            fillOpacity=0.2,
            popup=folium.Popup(
                f"<b>{risk['Type']}</b><br>"
                f"{risk['Description']}<br>"
                f"<b>Severity:</b> {risk['Severity']}<br>"
                f"<b>Radius:</b> {risk['Radius_km']} km",
                max_width=300
            ),
            tooltip=f"⚠️ {risk['Type']} - {risk['Severity']}"
        ).add_to(m)
    
    # Step 2: Plot Shipment Markers
    for _, ship in shipments_df.iterrows():
        # Determine marker color based on status
        if ship['Status'] == 'Delayed':
            color = 'red'
            icon = 'exclamation-triangle'
        elif ship['Status'] == 'Delivered':
            color = 'green'
            icon = 'check-circle'
        else:  # In-Transit
            color = 'blue'
            icon = 'ship'
        
        # Create tooltip content
        tooltip_text = f"🚢 {ship['ShipmentID']}"
        
        # Create popup content with detailed information
        popup_html = f"""
        <div style="font-family: Arial; font-size: 12px;">
            <b>Shipment ID:</b> {ship['ShipmentID']}<br>
            <b>Status:</b> <span style="color: {color};">{ship['Status']}</span><br>
            <b>Carrier:</b> {ship['Carrier']}<br>
            <b>Route:</b> {ship['Source']} → {ship['Destination']}<br>
            <b>Progress:</b> {ship['Progress_Pct']}%<br>
            <b>Current Position:</b> ({ship['Current_Lat']:.4f}, {ship['Current_Long']:.4f})<br>
            <b>ETA:</b> {ship['ETA_Original']}<br>
            {f"<b style='color: red;'>⚠️ Risk Zone:</b> {ship['Risk_Zone']}<br>" if pd.notna(ship['Risk_Zone']) else ""}
        </div>
        """
        
        # Add marker to map
        Marker(
            location=[ship['Current_Lat'], ship['Current_Long']],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=tooltip_text,
            icon=folium.Icon(color=color, icon=icon, prefix='fa')
        ).add_to(m)
    
    return m


def highlight_delayed(row):
    """
    Highlight delayed shipments in red in the dataframe.
    
    Args:
        row: Dataframe row
    
    Returns:
        list: CSS styles for each cell
    """
    if row['Status'] == 'Delayed':
        return ['background-color: #ffcccc'] * len(row)
    else:
        return [''] * len(row)


# ===================================================================
# MAIN APPLICATION
# ===================================================================

def main():
    """Main application entry point."""
    
    # Header
    st.title("🌍 Logistics Control Tower")
    st.markdown("**Real-Time Global Shipment Monitoring & Risk Intelligence**")
    st.divider()
    
    # Load data
    shipments_df = load_shipments()
    orders_df = load_orders()
    risks_df = load_risks()
    
    if shipments_df.empty:
        st.warning("⚠️ No shipment data available. Please run the data generator first.")
        st.code("python src/utils/data_generator.py")
        return
    
    # Merge shipments with orders to get customer names
    if not orders_df.empty:
        shipment_customers = orders_df.groupby('ShipmentID')['CustomerName'].first().reset_index()
        shipments_df = shipments_df.merge(shipment_customers, on='ShipmentID', how='left')
    
    # ===================================================================
    # SIDEBAR FILTERS
    # ===================================================================
    
    st.sidebar.header("🔍 Filters")
    
    # Customer filter
    if 'CustomerName' in shipments_df.columns:
        unique_customers = ['All'] + sorted(shipments_df['CustomerName'].dropna().unique().tolist())
        selected_customer = st.sidebar.selectbox(
            "Customer Name:",
            options=unique_customers,
            index=0
        )
    else:
        selected_customer = 'All'
    
    # Status filter (multiselect)
    unique_statuses = shipments_df['Status'].unique().tolist()
    selected_statuses = st.sidebar.multiselect(
        "Shipment Status:",
        options=unique_statuses,
        default=unique_statuses
    )
    
    # Apply filters
    filtered_df = shipments_df.copy()
    
    if selected_customer != 'All':
        filtered_df = filtered_df[filtered_df['CustomerName'] == selected_customer]
    
    if selected_statuses:
        filtered_df = filtered_df[filtered_df['Status'].isin(selected_statuses)]
    
    # Sidebar metrics
    st.sidebar.divider()
    st.sidebar.subheader("📊 Quick Stats")
    st.sidebar.metric("Total Shipments", len(filtered_df))
    st.sidebar.metric("Delayed", len(filtered_df[filtered_df['Status'] == 'Delayed']))
    st.sidebar.metric("In-Transit", len(filtered_df[filtered_df['Status'] == 'In-Transit']))
    st.sidebar.metric("Delivered", len(filtered_df[filtered_df['Status'] == 'Delivered']))
    
    if not orders_df.empty and 'CustomerName' in filtered_df.columns:
        # Calculate total value for filtered shipments
        filtered_orders = orders_df[orders_df['ShipmentID'].isin(filtered_df['ShipmentID'])]
        total_value = filtered_orders['Value_USD'].sum()
        st.sidebar.metric("Total Cargo Value", f"${total_value:,.0f}")
    
    # ===================================================================
    # TABS
    # ===================================================================
    
    tab1, tab2 = st.tabs(["🗺️ Control Tower", "🤖 AI Copilot"])
    
    # -------------------------------------------------------------------
    # TAB 1: CONTROL TOWER (Map + Data Grid)
    # -------------------------------------------------------------------
    
    with tab1:
        if filtered_df.empty:
            st.warning("⚠️ No shipments match the selected filters.")
        else:
            # Map section
            st.subheader("🌍 Global Shipment Map")
            st.markdown(f"**Showing {len(filtered_df)} shipments** | {len(risks_df)} active risk zones")
            
            # Create and display map
            control_tower_map = create_control_tower_map(filtered_df, risks_df)
            st_folium(
                control_tower_map,
                width=None,
                height=500,
                returned_objects=[]
            )
            
            st.divider()
            
            # Data grid section
            st.subheader("📋 Shipment Details")
            
            # Select columns to display
            display_columns = [
                'ShipmentID', 'Status', 'Carrier', 
                'Source', 'Destination', 'Progress_Pct',
                'Current_Lat', 'Current_Long', 'ETA_Original', 'Risk_Zone'
            ]
            
            if 'CustomerName' in filtered_df.columns:
                display_columns.insert(1, 'CustomerName')
            
            # Filter columns that exist in the dataframe
            display_columns = [col for col in display_columns if col in filtered_df.columns]
            
            # Apply styling to highlight delayed shipments
            styled_df = filtered_df[display_columns].style.apply(highlight_delayed, axis=1)
            
            st.dataframe(
                styled_df,
                width='stretch',
                height=400
            )
            
            # Download button
            csv = filtered_df[display_columns].to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Filtered Data as CSV",
                data=csv,
                file_name=f"shipments_filtered_{selected_customer.replace(' ', '_')}.csv",
                mime="text/csv"
            )
            
            # Risk zone summary
            if not risks_df.empty and 'Risk_Zone' in filtered_df.columns:
                st.divider()
                st.subheader("⚠️ Risk Zone Impact Summary")
                
                col1, col2, col3 = st.columns(3)
                
                for idx, (_, risk) in enumerate(risks_df.iterrows()):
                    affected = filtered_df[filtered_df['Risk_Zone'] == risk['RiskID']]
                    
                    with [col1, col2, col3][idx % 3]:
                        st.metric(
                            label=f"{risk['Type']} ({risk['Severity']})",
                            value=f"{len(affected)} shipments",
                            delta=f"{risk['Description'][:40]}..."
                        )
    
    # -------------------------------------------------------------------
    # TAB 2: AI COPILOT (Placeholder)
    # -------------------------------------------------------------------
    
    with tab2:
        st.subheader("🤖 AI Copilot")
        st.info("💬 **Chat Interface Coming Soon**")
        st.markdown("""
        The AI Copilot will provide:
        - Natural language queries about shipments
        - Predictive delay analysis
        - Risk mitigation recommendations
        - Automated customer notifications
        - Route optimization suggestions
        
        **Status:** Under Development 🚧
        """)


if __name__ == "__main__":
    main()
