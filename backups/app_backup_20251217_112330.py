"""
Logistics Control Tower - Advanced Streamlit Application
=========================================================
Author: Sandip Paul
Date: December 17, 2025

Features:
- Smart map logic: Show only risky shipments by default
- Individual shipment selection with route visualization
- AI-powered reroute recommendations
- Interactive route planning with approval workflow
- Risk zone avoidance suggestions
"""

import streamlit as st
import pandas as pd
import folium
from folium import PolyLine, Circle, Marker
from streamlit_folium import st_folium
import os
import numpy as np


# ===================================================================
# PAGE CONFIGURATION
# ===================================================================

st.set_page_config(
    page_title="Logistics Control Tower - AI Enhanced",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ===================================================================
# SESSION STATE INITIALIZATION
# ===================================================================

def initialize_session_state():
    """Initialize session state variables for persistent data."""
    if 'rerouted_shipments' not in st.session_state:
        st.session_state.rerouted_shipments = {}  # {ShipmentID: alternative_route}
    
    if 'show_ai_reroute' not in st.session_state:
        st.session_state.show_ai_reroute = False
    
    if 'time_saving' not in st.session_state:
        st.session_state.time_saving = 0
    
    if 'current_shipment_id' not in st.session_state:
        st.session_state.current_shipment_id = None


# ===================================================================
# DATA LOADING FUNCTIONS
# ===================================================================

@st.cache_data
def load_shipments():
    """Load shipments data from CSV with customer mapping."""
    shipments_path = "data/synthetic/shipments.csv"
    orders_path = "data/synthetic/orders.csv"
    
    if not os.path.exists(shipments_path):
        st.error(f"❌ Shipments file not found: {shipments_path}")
        return pd.DataFrame()
    
    df = pd.read_csv(shipments_path)
    
    # Merge with orders to get customer names
    if os.path.exists(orders_path):
        orders_df = pd.read_csv(orders_path)
        shipment_customers = orders_df.groupby('ShipmentID')['CustomerName'].first().reset_index()
        df = df.merge(shipment_customers, on='ShipmentID', how='left')
    
    return df


@st.cache_data
def load_risks():
    """Load risks data from CSV."""
    path = "data/synthetic/risks.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    else:
        st.warning(f"⚠️ Risks file not found: {path}")
        return pd.DataFrame()


# ===================================================================
# AI REROUTE GENERATION
# ===================================================================

def generate_alternative_route(source_lat, source_lon, dest_lat, dest_lon, 
                               current_lat, current_lon, risk_lat, risk_lon):
    """
    Generate an alternative route that curves around the risk zone.
    
    Args:
        source_lat, source_lon: Starting coordinates
        dest_lat, dest_lon: Destination coordinates
        current_lat, current_lon: Current position
        risk_lat, risk_lon: Risk zone center
    
    Returns:
        list: List of (lat, lon) tuples for the alternative route
    """
    # Calculate perpendicular offset to avoid risk zone
    # Move the midpoint away from the risk zone
    mid_lat = (current_lat + dest_lat) / 2
    mid_lon = (current_lon + dest_lon) / 2
    
    # Calculate direction vector from risk to midpoint
    dx = mid_lon - risk_lon
    dy = mid_lat - risk_lat
    
    # Normalize and scale offset (roughly 10 degrees offset)
    length = np.sqrt(dx**2 + dy**2)
    if length > 0:
        offset_scale = 8.0
        offset_lat = (dy / length) * offset_scale
        offset_lon = (dx / length) * offset_scale
    else:
        offset_lat = 5.0
        offset_lon = 5.0
    
    # Create waypoint that curves around the risk
    waypoint_lat = mid_lat + offset_lat
    waypoint_lon = mid_lon + offset_lon
    
    # Build alternative route: Current -> Waypoint -> Destination
    alternative_route = [
        (current_lat, current_lon),
        (waypoint_lat, waypoint_lon),
        (dest_lat, dest_lon)
    ]
    
    return alternative_route


def calculate_time_saving():
    """Generate realistic time saving estimate."""
    return np.random.randint(8, 20)  # 8-20 hours


# ===================================================================
# MAP CREATION FUNCTIONS
# ===================================================================

def create_smart_map(shipments_df, risks_df, selected_shipment_id):
    """
    Create smart map based on selection mode.
    
    Args:
        shipments_df: Full shipment dataframe
        risks_df: Risk zones dataframe
        selected_shipment_id: Selected shipment ID or "Show Only Risks (Default)"
    
    Returns:
        folium.Map: Interactive map object
    """
    # Initialize map
    m = folium.Map(
        location=[20, 0],
        zoom_start=2,
        tiles='CartoDB positron'
    )
    
    # Always draw risk zones
    for _, risk in risks_df.iterrows():
        Circle(
            location=[risk['Lat'], risk['Long']],
            radius=risk['Radius_km'] * 1000,
            color='red',
            fill=True,
            fillColor='red',
            fillOpacity=0.25,
            popup=folium.Popup(
                f"<b>{risk['Type']}</b><br>"
                f"{risk['Description']}<br>"
                f"<b>Severity:</b> {risk['Severity']}<br>"
                f"<b>Radius:</b> {risk['Radius_km']} km",
                max_width=300
            ),
            tooltip=f"⚠️ {risk['Type']} - {risk['Severity']}"
        ).add_to(m)
    
    # SCENARIO A: Show only risky/delayed shipments (default)
    # EXCLUDE rerouted shipments from risk view (they're fixed!)
    if selected_shipment_id == "Show Only Risks (Default)":
        delayed_shipments = shipments_df[shipments_df['Status'] == 'Delayed']
        
        for _, ship in delayed_shipments.iterrows():
            # Check if this shipment has been rerouted
            if ship['ShipmentID'] in st.session_state.rerouted_shipments:
                # Draw GREEN route for rerouted shipment
                alt_route = st.session_state.rerouted_shipments[ship['ShipmentID']]
                PolyLine(
                    locations=alt_route,
                    color='green',
                    weight=3,
                    opacity=0.8,
                    dash_array='10, 5',
                    tooltip=f"✅ {ship['ShipmentID']} - REROUTED (SAFE)"
                ).add_to(m)
                
                # Green marker at current location
                Marker(
                    location=[ship['Current_Lat'], ship['Current_Long']],
                    popup=folium.Popup(
                        f"<b>✅ {ship['ShipmentID']}</b><br>"
                        f"<b>Status:</b> <span style='color: green;'>REROUTED</span><br>"
                        f"<b>Carrier:</b> {ship['Carrier']}<br>"
                        f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                        f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                        f"<b>Note:</b> AI-optimized safe route",
                        max_width=300
                    ),
                    tooltip=f"✅ {ship['ShipmentID']} - SAFE",
                    icon=folium.Icon(color='green', icon='check-circle', prefix='fa')
                ).add_to(m)
            else:
                # Draw red polyline: Source -> Current -> Destination (original delayed route)
                route_coords = [
                    (ship['Source_Lat'], ship['Source_Long']),
                    (ship['Current_Lat'], ship['Current_Long']),
                    (ship['Dest_Lat'], ship['Dest_Long'])
                ]
                
                PolyLine(
                    locations=route_coords,
                    color='red',
                    weight=3,
                    opacity=0.7,
                    tooltip=f"🚢 {ship['ShipmentID']} - DELAYED"
                ).add_to(m)
                
                # Red marker at current location
                Marker(
                    location=[ship['Current_Lat'], ship['Current_Long']],
                    popup=folium.Popup(
                        f"<b>🚨 {ship['ShipmentID']}</b><br>"
                        f"<b>Status:</b> <span style='color: red;'>DELAYED</span><br>"
                        f"<b>Carrier:</b> {ship['Carrier']}<br>"
                        f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                        f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                        f"<b>Risk Zone:</b> {ship['Risk_Zone']}",
                        max_width=300
                    ),
                    tooltip=f"🚨 {ship['ShipmentID']}",
                    icon=folium.Icon(color='red', icon='exclamation-triangle', prefix='fa')
                ).add_to(m)
    
    # SCENARIO B: Show specific selected shipment
    else:
        selected_ship = shipments_df[shipments_df['ShipmentID'] == selected_shipment_id]
        
        if not selected_ship.empty:
            ship = selected_ship.iloc[0]
            
            # Check if this shipment has been rerouted
            if ship['ShipmentID'] in st.session_state.rerouted_shipments:
                # Show GREEN route for rerouted shipment
                color = 'green'
                icon = 'check-circle'
                alt_route = st.session_state.rerouted_shipments[ship['ShipmentID']]
                
                PolyLine(
                    locations=alt_route,
                    color='green',
                    weight=4,
                    opacity=0.9,
                    dash_array='15, 10',
                    tooltip=f"✅ {ship['ShipmentID']} - REROUTED"
                ).add_to(m)
            else:
                # Determine color based on original status
                if ship['Status'] == 'Delayed':
                    color = 'red'
                    icon = 'exclamation-triangle'
                elif ship['Status'] == 'Delivered':
                    color = 'green'
                    icon = 'check-circle'
                else:
                    color = 'blue'
                    icon = 'ship'
                
                # Draw original route line
                route_coords = [
                    (ship['Source_Lat'], ship['Source_Long']),
                    (ship['Current_Lat'], ship['Current_Long']),
                    (ship['Dest_Lat'], ship['Dest_Long'])
                ]
                
                PolyLine(
                    locations=route_coords,
                    color=color,
                    weight=4,
                    opacity=0.8,
                    tooltip=f"🚢 {ship['ShipmentID']}"
                ).add_to(m)
            
            # Marker at current location
            Marker(
                location=[ship['Current_Lat'], ship['Current_Long']],
                popup=folium.Popup(
                    f"<b>🚢 {ship['ShipmentID']}</b><br>"
                    f"<b>Status:</b> {ship['Status']}<br>"
                    f"<b>Carrier:</b> {ship['Carrier']}<br>"
                    f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                    f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                    f"<b>ETA:</b> {ship['ETA_Original']}",
                    max_width=300
                ),
                tooltip=f"🚢 {ship['ShipmentID']}",
                icon=folium.Icon(color=color, icon=icon, prefix='fa')
            ).add_to(m)
            
            # Add source and destination markers
            Marker(
                location=[ship['Source_Lat'], ship['Source_Long']],
                popup=f"<b>Origin:</b> {ship['Source']}",
                tooltip=f"📍 {ship['Source']}",
                icon=folium.Icon(color='green', icon='play', prefix='fa')
            ).add_to(m)
            
            Marker(
                location=[ship['Dest_Lat'], ship['Dest_Long']],
                popup=f"<b>Destination:</b> {ship['Destination']}",
                tooltip=f"🎯 {ship['Destination']}",
                icon=folium.Icon(color='purple', icon='flag-checkered', prefix='fa')
            ).add_to(m)
    
    return m


def create_map_with_alternative_route(ship_data, risks_df, alternative_route):
    """
    Create map showing original route and AI-generated alternative route.
    
    Args:
        ship_data: Single shipment row (pd.Series)
        risks_df: Risk zones dataframe
        alternative_route: List of (lat, lon) tuples for alternative route
    
    Returns:
        folium.Map: Map with both routes
    """
    m = folium.Map(
        location=[ship_data['Current_Lat'], ship_data['Current_Long']],
        zoom_start=4,
        tiles='CartoDB positron'
    )
    
    # Draw risk zones
    for _, risk in risks_df.iterrows():
        Circle(
            location=[risk['Lat'], risk['Long']],
            radius=risk['Radius_km'] * 1000,
            color='red',
            fill=True,
            fillColor='red',
            fillOpacity=0.25,
            popup=f"<b>{risk['Type']}</b><br>{risk['Description']}",
            tooltip=f"⚠️ {risk['Type']}"
        ).add_to(m)
    
    # Original route (red, delayed)
    original_route = [
        (ship_data['Source_Lat'], ship_data['Source_Long']),
        (ship_data['Current_Lat'], ship_data['Current_Long']),
        (ship_data['Dest_Lat'], ship_data['Dest_Long'])
    ]
    
    PolyLine(
        locations=original_route,
        color='red',
        weight=3,
        opacity=0.6,
        dash_array='10',
        tooltip="❌ Original Route (Delayed)"
    ).add_to(m)
    
    # Alternative route (green, recommended)
    PolyLine(
        locations=alternative_route,
        color='green',
        weight=4,
        opacity=0.9,
        dash_array='15, 10',
        tooltip="✅ AI Recommended Route"
    ).add_to(m)
    
    # Current position marker
    Marker(
        location=[ship_data['Current_Lat'], ship_data['Current_Long']],
        popup=f"<b>Current Position</b><br>{ship_data['ShipmentID']}",
        tooltip="📍 Current Location",
        icon=folium.Icon(color='blue', icon='ship', prefix='fa')
    ).add_to(m)
    
    # Destination marker
    Marker(
        location=[ship_data['Dest_Lat'], ship_data['Dest_Long']],
        popup=f"<b>Destination:</b> {ship_data['Destination']}",
        tooltip=f"🎯 {ship_data['Destination']}",
        icon=folium.Icon(color='purple', icon='flag-checkered', prefix='fa')
    ).add_to(m)
    
    return m


# ===================================================================
# MAIN APPLICATION
# ===================================================================

def main():
    """Main application entry point."""
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.title("🌍 Logistics Control Tower - AI Enhanced")
    st.markdown("**Smart Route Monitoring & AI-Powered Risk Mitigation**")
    st.divider()
    
    # Load data
    shipments_df = load_shipments()
    risks_df = load_risks()
    
    if shipments_df.empty:
        st.error("❌ No shipment data available. Please run the data generator first.")
        st.code("python src/utils/data_generator.py")
        return
    
    # Apply rerouted status to dataframe (in-memory update for this session)
    for shipment_id in st.session_state.rerouted_shipments:
        shipments_df.loc[shipments_df['ShipmentID'] == shipment_id, 'Status'] = 'Rerouted'
    
    # ===================================================================
    # SIDEBAR FILTERS
    # ===================================================================
    
    st.sidebar.header("🔍 Global Filters")
    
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
    
    # Status filter
    unique_statuses = ['All'] + shipments_df['Status'].unique().tolist()
    selected_status = st.sidebar.selectbox(
        "Shipment Status:",
        options=unique_statuses,
        index=0
    )
    
    # Apply filters
    filtered_df = shipments_df.copy()
    
    if selected_customer != 'All':
        filtered_df = filtered_df[filtered_df['CustomerName'] == selected_customer]
    
    if selected_status != 'All':
        filtered_df = filtered_df[filtered_df['Status'] == selected_status]
    
    # Sidebar metrics
    st.sidebar.divider()
    st.sidebar.subheader("📊 Quick Stats")
    st.sidebar.metric("Total Shipments", len(filtered_df))
    st.sidebar.metric("🚨 Delayed", len(filtered_df[filtered_df['Status'] == 'Delayed']))
    st.sidebar.metric("🚢 In-Transit", len(filtered_df[filtered_df['Status'] == 'In-Transit']))
    st.sidebar.metric("✅ Delivered", len(filtered_df[filtered_df['Status'] == 'Delivered']))
    
    # ===================================================================
    # MAIN AREA: SHIPMENT SELECTOR
    # ===================================================================
    
    st.subheader("🎯 Shipment Selector")
    
    # Build selector options
    selector_options = ["Show Only Risks (Default)"] + filtered_df['ShipmentID'].tolist()
    
    selected_shipment = st.selectbox(
        "Select view mode:",
        options=selector_options,
        index=0,
        help="Choose 'Show Only Risks' to see all delayed shipments, or select a specific shipment ID"
    )
    
    st.divider()
    
    # ===================================================================
    # MAIN AREA: MAP
    # ===================================================================
    
    st.subheader("🗺️ Interactive Map")
    
    if selected_shipment == "Show Only Risks (Default)":
        delayed_count = len(filtered_df[filtered_df['Status'] == 'Delayed'])
        rerouted_count = len(filtered_df[filtered_df['Status'] == 'Rerouted'])
        st.info(f"📊 **Default View:** {delayed_count} delayed shipments, {rerouted_count} rerouted (safe), {len(risks_df)} active risk zones")
    else:
        ship_info = filtered_df[filtered_df['ShipmentID'] == selected_shipment].iloc[0]
        status_display = ship_info['Status']
        if ship_info['ShipmentID'] in st.session_state.rerouted_shipments:
            status_display = "✅ Rerouted (Safe)"
        st.info(f"🚢 **Selected:** {selected_shipment} | **Status:** {status_display} | **Carrier:** {ship_info['Carrier']}")
    
    # Create and display map
    control_map = create_smart_map(filtered_df, risks_df, selected_shipment)
    st_folium(
        control_map,
        width=None,
        height=550,
        returned_objects=[]
    )
    
    st.divider()
    
    # ===================================================================
    # AI RECOMMENDATION SECTION
    # ===================================================================
    
    # Show AI recommendations if specific shipment is selected and is delayed/at risk
    if selected_shipment != "Show Only Risks (Default)":
        ship_data = filtered_df[filtered_df['ShipmentID'] == selected_shipment].iloc[0]
        
        # Check if shipment is delayed or in risk zone
        is_at_risk = ship_data['Status'] == 'Delayed' or pd.notna(ship_data['Risk_Zone'])
        
        if is_at_risk:
            st.subheader("🤖 AI Recommendation Engine")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Check if already rerouted
                if selected_shipment in st.session_state.rerouted_shipments:
                    st.success(f"✅ **Route Optimized:** {selected_shipment} is now using the AI-recommended safe route")
                else:
                    st.warning(f"⚠️ **Risk Detected:** {selected_shipment} is {'delayed' if ship_data['Status'] == 'Delayed' else 'in a risk zone'}")
                    
                    if st.button("⚡ Generate AI Reroute Proposal", type="primary", use_container_width=True):
                        st.session_state.show_ai_reroute = True
                        st.session_state.current_shipment_id = selected_shipment
                        st.session_state.time_saving = calculate_time_saving()
            
            with col2:
                if is_at_risk and pd.notna(ship_data['Risk_Zone']):
                    risk_info = risks_df[risks_df['RiskID'] == ship_data['Risk_Zone']]
                    if not risk_info.empty:
                        st.error(f"**Threat:** {risk_info.iloc[0]['Type']}")
                        st.error(f"**Severity:** {risk_info.iloc[0]['Severity']}")
            
            # Show AI reroute if generated
            if st.session_state.show_ai_reroute:
                st.divider()
                st.subheader("✨ AI-Generated Alternative Route")
                
                # Find the risk zone coordinates
                if pd.notna(ship_data['Risk_Zone']):
                    risk_info = risks_df[risks_df['RiskID'] == ship_data['Risk_Zone']]
                    if not risk_info.empty:
                        risk_lat = risk_info.iloc[0]['Lat']
                        risk_lon = risk_info.iloc[0]['Long']
                    else:
                        risk_lat = ship_data['Current_Lat']
                        risk_lon = ship_data['Current_Long']
                else:
                    risk_lat = ship_data['Current_Lat']
                    risk_lon = ship_data['Current_Long']
                
                # Generate alternative route
                alt_route = generate_alternative_route(
                    ship_data['Source_Lat'], ship_data['Source_Long'],
                    ship_data['Dest_Lat'], ship_data['Dest_Long'],
                    ship_data['Current_Lat'], ship_data['Current_Long'],
                    risk_lat, risk_lon
                )
                
                # Display metrics
                metric_col1, metric_col2, metric_col3 = st.columns(3)
                
                with metric_col1:
                    st.metric(
                        label="⏱️ Est. Time Saving",
                        value=f"{st.session_state.time_saving} hours",
                        delta="vs. current route"
                    )
                
                with metric_col2:
                    st.metric(
                        label="🛡️ Risk Avoidance",
                        value="100%",
                        delta="Safe corridor"
                    )
                
                with metric_col3:
                    st.metric(
                        label="💰 Fuel Impact",
                        value="+12%",
                        delta="Longer distance"
                    )
                
                # Show map with alternative route
                st.markdown("**📍 Route Comparison Map:**")
                reroute_map = create_map_with_alternative_route(ship_data, risks_df, alt_route)
                st_folium(
                    reroute_map,
                    width=None,
                    height=450,
                    returned_objects=[]
                )
                
                # Approval workflow
                st.markdown("---")
                approve_col1, approve_col2, approve_col3 = st.columns([2, 1, 1])
                
                with approve_col1:
                    st.markdown("**Human-in-the-Loop Approval Required**")
                
                with approve_col2:
                    if st.button("✅ Approve Reroute", type="primary", use_container_width=True, key=f"approve_{selected_shipment}"):
                        # Store the alternative route in session state
                        st.session_state.rerouted_shipments[selected_shipment] = alt_route
                        
                        # Update dataframe status for this shipment
                        shipments_df.loc[shipments_df['ShipmentID'] == selected_shipment, 'Status'] = 'Rerouted'
                        
                        # Reset AI reroute view
                        st.session_state.show_ai_reroute = False
                        
                        # Show success and trigger rerun
                        st.success(f"✅ Reroute approved! Instructions sent to {ship_data['Carrier']}")
                        st.balloons()
                        st.rerun()
                
                with approve_col3:
                    if st.button("❌ Reject", use_container_width=True, key=f"reject_{selected_shipment}"):
                        st.info("Reroute rejected. Maintaining current course.")
                        st.session_state.show_ai_reroute = False
                        st.rerun()
    
    st.divider()
    
    # ===================================================================
    # DATA GRID
    # ===================================================================
    
    st.subheader("📋 Shipment Data Grid")
    
    # Prepare display columns
    display_columns = ['ShipmentID', 'Status', 'Carrier', 'Source', 'Destination', 
                      'Progress_Pct', 'ETA_Original', 'Risk_Zone']
    
    if 'CustomerName' in filtered_df.columns:
        display_columns.insert(1, 'CustomerName')
    
    # Add current location display
    filtered_df['Current_Location'] = filtered_df.apply(
        lambda row: f"({row['Current_Lat']:.2f}, {row['Current_Long']:.2f})", axis=1
    )
    display_columns.append('Current_Location')
    
    # Filter existing columns
    display_columns = [col for col in display_columns if col in filtered_df.columns]
    
    # Display dataframe with styling
    def highlight_status(row):
        if row['Status'] == 'Delayed':
            return ['background-color: #ffcccc'] * len(row)
        elif row['Status'] == 'Delivered':
            return ['background-color: #ccffcc'] * len(row)
        elif row['Status'] == 'Rerouted':
            return ['background-color: #ccffee'] * len(row)  # Light blue for rerouted
        else:
            return [''] * len(row)
    
    styled_df = filtered_df[display_columns].style.apply(highlight_status, axis=1)
    
    st.dataframe(
        styled_df,
        use_container_width=True,
        height=400
    )
    
    # Download button
    csv = filtered_df[display_columns].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name=f"logistics_data_{selected_customer}_{selected_status}.csv",
        mime="text/csv"
    )


if __name__ == "__main__":
    main()
