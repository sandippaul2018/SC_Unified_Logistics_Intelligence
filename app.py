"""
Logistics Control Tower - Advanced Streamlit Application with Time Simulation
==============================================================================
Author: Sandip Paul
Date: December 17, 2025

Features:
- Smart map logic: Show only risky shipments by default
- Individual shipment selection with route visualization
- AI-powered reroute recommendations
- Interactive route planning with approval workflow
- Risk zone avoidance suggestions
- **NEW: Time-based simulation engine**
- **NEW: Chaos Monkey - Random delay injection**
- **NEW: Dynamic shipment movement**
"""

import streamlit as st
import pandas as pd
import folium
from folium import PolyLine, Circle, Marker
from streamlit_folium import st_folium
import os
import numpy as np
from datetime import datetime, timedelta
from src.agents.graph import run_agent
import plotly.express as px
import plotly.graph_objects as go
import json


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
# TIMESTAMP PERSISTENCE FUNCTIONS
# ===================================================================

def get_timestamps_file_path():
    """Get the path to the timestamps storage file."""
    return os.path.join('data', 'synthetic', 'timestamps.json')

def load_persisted_timestamps():
    """Load timestamps from persistent storage (JSON file)."""
    timestamps_file = get_timestamps_file_path()
    
    default_timestamps = {
        'shipping_refresh': None,
        'weather_update': None,
        'risk_update': None
    }
    
    try:
        if os.path.exists(timestamps_file):
            with open(timestamps_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert string timestamps back to datetime objects
                for key in data:
                    if data[key]:
                        data[key] = datetime.fromisoformat(data[key])
                return data
    except Exception as e:
        st.warning(f"⚠️ Could not load persisted timestamps: {e}")
    
    return default_timestamps

def save_persisted_timestamps(timestamps_dict):
    """Save timestamps to persistent storage (JSON file)."""
    timestamps_file = get_timestamps_file_path()
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(timestamps_file), exist_ok=True)
        
        # Convert datetime objects to ISO format strings
        serializable_dict = {}
        for key, value in timestamps_dict.items():
            if value and isinstance(value, datetime):
                serializable_dict[key] = value.isoformat()
            else:
                serializable_dict[key] = None
        
        with open(timestamps_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_dict, f, indent=2)
            
        return True
    except Exception as e:
        st.error(f"❌ Could not save timestamps: {e}")
        return False

def update_timestamp(event_type):
    """Update a specific timestamp in persistent storage and session state."""
    timestamp = datetime.now()
    
    # Update session state
    if event_type == 'shipping_refresh':
        st.session_state.last_data_refresh = timestamp
    elif event_type == 'weather_update':
        st.session_state.last_world_weather_update = timestamp
    elif event_type == 'risk_update':
        st.session_state.last_world_risk_update = timestamp
    
    # Update and save to persistent storage
    persisted_timestamps = {
        'shipping_refresh': st.session_state.get('persisted_shipping_refresh'),
        'weather_update': st.session_state.get('persisted_weather_update'),
        'risk_update': st.session_state.get('persisted_risk_update')
    }
    
    persisted_timestamps[event_type] = timestamp
    
    # Save to file
    save_persisted_timestamps(persisted_timestamps)
    
    # Update session state with persisted values
    st.session_state.persisted_shipping_refresh = persisted_timestamps['shipping_refresh']
    st.session_state.persisted_weather_update = persisted_timestamps['weather_update']
    st.session_state.persisted_risk_update = persisted_timestamps['risk_update']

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
    
    # NEW: Simulation state
    if 'simulation_date' not in st.session_state:
        st.session_state.simulation_date = datetime.now()
    
    # NEW: Store modified shipment data in session for simulation
    if 'shipments_data' not in st.session_state:
        st.session_state.shipments_data = None
    
    # NEW: Track simulation events
    if 'simulation_log' not in st.session_state:
        st.session_state.simulation_log = []
    
    # NEW: Track last data refresh timestamp
    if 'last_data_refresh' not in st.session_state:
        st.session_state.last_data_refresh = None
    
    # NEW: Track last World Dashboard update timestamps (separate for Weather and Risk)
    if 'last_world_weather_update' not in st.session_state:
        st.session_state.last_world_weather_update = None
    
    if 'last_world_risk_update' not in st.session_state:
        st.session_state.last_world_risk_update = None
    
    # Load persisted timestamps from storage
    if 'persisted_timestamps_loaded' not in st.session_state:
        persisted = load_persisted_timestamps()
        st.session_state.persisted_shipping_refresh = persisted.get('shipping_refresh')
        st.session_state.persisted_weather_update = persisted.get('weather_update')
        st.session_state.persisted_risk_update = persisted.get('risk_update')
        st.session_state.persisted_timestamps_loaded = True
        
        # Initialize session timestamps from persisted values
        st.session_state.last_data_refresh = persisted.get('shipping_refresh')
        st.session_state.last_world_weather_update = persisted.get('weather_update')
        st.session_state.last_world_risk_update = persisted.get('risk_update')
    
    # Chat interface messages
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    # Track quotes generated for analytics
    if 'quotes_generated' not in st.session_state:
        st.session_state.quotes_generated = 0


# ===================================================================
# DATA LOADING FUNCTIONS
# ===================================================================

def load_shipments():
    """Load shipments data from CSV with customer mapping - CRITICAL FIX APPLIED."""
    shipments_path = "data/synthetic/shipments.csv"
    orders_path = "data/synthetic/orders.csv"
    risks_path = "data/synthetic/risks.csv"
    
    if not os.path.exists(shipments_path):
        st.error(f"❌ Shipments file not found: {shipments_path}")
        return pd.DataFrame()
    
    # CRITICAL FIX: Read CSV with explicit dtype for Risk_Factor_Log
    df = pd.read_csv(shipments_path, dtype={'Risk_Factor_Log': str})
    
    # CRITICAL FIX: Immediately fill NaN values in Risk_Factor_Log with "None" string
    df['Risk_Factor_Log'] = df['Risk_Factor_Log'].fillna("None")
    
    # CRITICAL FIX: Ensure Risk_Factor_Log is explicitly cast to str
    df['Risk_Factor_Log'] = df['Risk_Factor_Log'].astype(str)
    
    # CRITICAL FIX: Convert date columns to datetime objects
    date_columns = ['Start_Date', 'ETA_Original', 'ETA_Current']
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    # Merge with orders to get customer names
    if os.path.exists(orders_path):
        orders_df = pd.read_csv(orders_path)
        shipment_customers = orders_df.groupby('ShipmentID')['CustomerName'].first().reset_index()
        df = df.merge(shipment_customers, on='ShipmentID', how='left')
    
    # Merge with risks to get risk type information
    if os.path.exists(risks_path):
        risks_df = pd.read_csv(risks_path)
        # Select RiskID, Type, Severity, and Risk_Factor columns for merging
        risks_lookup = risks_df[['RiskID', 'Type', 'Severity', 'Risk_Factor']].copy()
        risks_lookup.columns = ['Risk_Zone', 'Risk_Type', 'Risk_Severity', 'Risk_Factor']
        df = df.merge(risks_lookup, on='Risk_Zone', how='left')
        # Fill NaN values for shipments without risk zones
        df['Risk_Type'] = df['Risk_Type'].fillna('No Risk')
        df['Risk_Severity'] = df['Risk_Severity'].fillna('-')
        # Update Risk_Factor_Log with Risk_Factor where Risk_Zone is not empty
        df.loc[df['Risk_Zone'].notna(), 'Risk_Factor_Log'] = df.loc[df['Risk_Zone'].notna(), 'Risk_Factor']
        df = df.drop('Risk_Factor', axis=1)  # Drop temporary Risk_Factor column
    else:
        df['Risk_Type'] = 'No Risk'
        df['Risk_Severity'] = '-'
    
    # Add formatted current location column
    df['Current_Location'] = df.apply(
        lambda row: f"({row['Current_Lat']:.4f}, {row['Current_Long']:.4f})" if pd.notna(row['Current_Lat']) and pd.notna(row['Current_Long']) else "N/A",
        axis=1
    )
    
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


@st.cache_data
def load_weather():
    """Load weather data from CSV."""
    path = "data/synthetic/weather.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    else:
        st.warning(f"⚠️ Weather file not found: {path}")
        return pd.DataFrame()


# ===================================================================
# DATA REFRESH & VALIDITY FUNCTIONS
# ===================================================================

def check_data_validity(shipments_df):
    """
    Check if the data is outdated based on ETA dates.
    
    Args:
        shipments_df: Shipments dataframe
    
    Returns:
        bool: True if data needs refresh, False otherwise
    """
    if shipments_df.empty:
        return False
    
    # Check if any ETA_Current dates are in the past (more than 7 days old)
    current_date = datetime.now()
    
    # Convert ETA_Current to datetime if not already
    eta_dates = pd.to_datetime(shipments_df['ETA_Current'], errors='coerce')
    
    # Check if most shipments have past ETAs
    past_etas = eta_dates < (current_date - timedelta(days=7))
    
    # If more than 30% of shipments have past ETAs, data needs refresh
    if past_etas.sum() / len(shipments_df) > 0.3:
        return True
    
    return False


def refresh_all_data():
    """
    Refresh shipments, orders, and risks data to current dates.
    This updates the CSV files and reloads the data.
    
    Returns:
        tuple: (shipments_df, orders_df, risks_df, refresh_summary)
    """
    current_date = datetime.now()
    refresh_summary = {
        'timestamp': current_date,
        'shipments_updated': 0,
        'orders_updated': 0,
        'risks_updated': 0,
        'new_shipments_added': 0
    }
    
    # ===== REFRESH SHIPMENTS =====
    shipments_path = "data/synthetic/shipments.csv"
    if os.path.exists(shipments_path):
        shipments_df = pd.read_csv(shipments_path, dtype={'Risk_Factor_Log': str})
        shipments_df['Risk_Factor_Log'] = shipments_df['Risk_Factor_Log'].fillna("None")
        
        # Convert date columns
        date_columns = ['Start_Date', 'ETA_Original', 'ETA_Current']
        for col in date_columns:
            if col in shipments_df.columns:
                shipments_df[col] = pd.to_datetime(shipments_df[col], errors='coerce')
        
        # Calculate the time delta needed to bring oldest shipment to ~14 days ago
        oldest_start = shipments_df['Start_Date'].min()
        time_shift = current_date - timedelta(days=14) - oldest_start
        
        # Update all date columns by the time shift
        for col in date_columns:
            if col in shipments_df.columns:
                shipments_df[col] = shipments_df[col] + time_shift
        
        # Update shipment progress and status based on current date
        for idx in shipments_df.index:
            start_date = shipments_df.at[idx, 'Start_Date']
            eta_original = shipments_df.at[idx, 'ETA_Original']
            eta_current = shipments_df.at[idx, 'ETA_Current']
            
            # Calculate expected progress based on time elapsed
            total_duration = (eta_original - start_date).total_seconds()
            elapsed_time = (current_date - start_date).total_seconds()
            
            if total_duration > 0:
                expected_progress = min(100, max(0, (elapsed_time / total_duration) * 100))
                
                # Add some variance to progress
                actual_progress = expected_progress + np.random.uniform(-10, 10)
                actual_progress = min(100, max(0, actual_progress))
                
                shipments_df.at[idx, 'Progress_Pct'] = round(actual_progress, 0)
                
                # Update status based on progress and ETA
                if actual_progress >= 100 or current_date >= eta_current:
                    if shipments_df.at[idx, 'Status'] not in ['Delayed', 'Rerouted']:
                        shipments_df.at[idx, 'Status'] = 'Delivered'
                elif shipments_df.at[idx, 'Status'] not in ['Delayed', 'Rerouted']:
                    shipments_df.at[idx, 'Status'] = 'In-Transit'
                
                # Update current location based on progress
                progress_ratio = actual_progress / 100.0
                source_lat = shipments_df.at[idx, 'Source_Lat']
                source_long = shipments_df.at[idx, 'Source_Long']
                dest_lat = shipments_df.at[idx, 'Dest_Lat']
                dest_long = shipments_df.at[idx, 'Dest_Long']
                
                shipments_df.at[idx, 'Current_Lat'] = source_lat + (dest_lat - source_lat) * progress_ratio
                shipments_df.at[idx, 'Current_Long'] = source_long + (dest_long - source_long) * progress_ratio
        
        # Save updated shipments
        shipments_df.to_csv(shipments_path, index=False)
        refresh_summary['shipments_updated'] = len(shipments_df)
    else:
        shipments_df = pd.DataFrame()
    
    # ===== REFRESH ORDERS =====
    orders_path = "data/synthetic/orders.csv"
    if os.path.exists(orders_path):
        orders_df = pd.read_csv(orders_path)
        
        if 'Order_Date' in orders_df.columns:
            orders_df['Order_Date'] = pd.to_datetime(orders_df['Order_Date'], errors='coerce')
            
            # Calculate time shift for orders (should match shipments)
            oldest_order = orders_df['Order_Date'].min()
            time_shift_orders = current_date - timedelta(days=21) - oldest_order
            
            orders_df['Order_Date'] = orders_df['Order_Date'] + time_shift_orders
            
            # Save updated orders
            orders_df.to_csv(orders_path, index=False)
            refresh_summary['orders_updated'] = len(orders_df)
    else:
        orders_df = pd.DataFrame()
    
    # ===== ADD NEW IN-TRANSIT SHIPMENTS (to maintain volume) =====
    # Count delivered shipments
    delivered_count = len(shipments_df[shipments_df['Status'] == 'Delivered'])
    
    # If more than 20% are delivered, add new shipments
    if delivered_count > len(shipments_df) * 0.2 and len(shipments_df) > 0:
        new_shipments_count = min(50, int(delivered_count * 0.5))
        
        # Sample from existing shipments to create new ones
        sample_shipments = shipments_df.sample(n=min(new_shipments_count, len(shipments_df)), replace=True)
        
        new_shipments = []
        for idx, row in sample_shipments.iterrows():
            new_ship = row.copy()
            
            # Generate new ShipmentID
            max_id = shipments_df['ShipmentID'].str.extract(r'(\d+)$')[0].astype(int).max()
            new_ship['ShipmentID'] = f"SHP-{max_id + len(new_shipments) + 1:04d}"
            
            # Set as new in-transit shipment
            new_ship['Status'] = 'In-Transit'
            new_ship['Progress_Pct'] = np.random.randint(5, 30)
            new_ship['Risk_Zone'] = np.nan
            new_ship['Risk_Factor_Log'] = 'None'
            
            # Set dates to be recent
            start_date = current_date - timedelta(days=np.random.randint(1, 7))
            new_ship['Start_Date'] = start_date
            
            # Calculate ETA based on transport mode
            if new_ship['Transport_Mode'] == 'Air':
                eta_days = np.random.randint(1, 5)
            elif new_ship['Transport_Mode'] == 'Sea':
                eta_days = np.random.randint(10, 20)
            else:  # Road
                eta_days = np.random.randint(1, 3)
            
            new_ship['ETA_Original'] = start_date + timedelta(days=eta_days)
            new_ship['ETA_Current'] = new_ship['ETA_Original']
            
            # Update current location based on progress
            progress_ratio = new_ship['Progress_Pct'] / 100.0
            new_ship['Current_Lat'] = new_ship['Source_Lat'] + (new_ship['Dest_Lat'] - new_ship['Source_Lat']) * progress_ratio
            new_ship['Current_Long'] = new_ship['Source_Long'] + (new_ship['Dest_Long'] - new_ship['Source_Long']) * progress_ratio
            
            new_shipments.append(new_ship)
        
        if new_shipments:
            new_shipments_df = pd.DataFrame(new_shipments)
            shipments_df = pd.concat([shipments_df, new_shipments_df], ignore_index=True)
            shipments_df.to_csv(shipments_path, index=False)
            refresh_summary['new_shipments_added'] = len(new_shipments)
    
    # Reload shipments with proper formatting
    shipments_df = pd.read_csv(shipments_path, dtype={'Risk_Factor_Log': str})
    shipments_df['Risk_Factor_Log'] = shipments_df['Risk_Factor_Log'].fillna("None")
    shipments_df['Risk_Factor_Log'] = shipments_df['Risk_Factor_Log'].astype(str)
    
    for col in ['Start_Date', 'ETA_Original', 'ETA_Current']:
        if col in shipments_df.columns:
            shipments_df[col] = pd.to_datetime(shipments_df[col], errors='coerce')
    
    # Merge with orders to get customer names
    if os.path.exists(orders_path):
        orders_df = pd.read_csv(orders_path)
        shipment_customers = orders_df.groupby('ShipmentID')['CustomerName'].first().reset_index()
        shipments_df = shipments_df.merge(shipment_customers, on='ShipmentID', how='left')
    
    # Load risks and sync Risk_Factor_Log with Risk_Factor
    risks_df = load_risks()
    if not risks_df.empty and 'Risk_Zone' in shipments_df.columns:
        # Create lookup of Risk_Factor by RiskID
        risk_factor_lookup = risks_df[['RiskID', 'Risk_Factor']].copy()
        risk_factor_lookup.columns = ['Risk_Zone', 'Risk_Factor']
        # Update Risk_Factor_Log where Risk_Zone exists
        shipments_df = shipments_df.merge(risk_factor_lookup, on='Risk_Zone', how='left')
        shipments_df.loc[shipments_df['Risk_Factor'].notna(), 'Risk_Factor_Log'] = shipments_df.loc[shipments_df['Risk_Factor'].notna(), 'Risk_Factor']
        shipments_df = shipments_df.drop('Risk_Factor', axis=1)
    
    return shipments_df, orders_df, risks_df, refresh_summary


# RAG engine is now handled by the multi-agent system (src.agents.graph)
# No need for separate initialization - run_agent handles everything


# ===================================================================
# SIMULATION FUNCTIONS
# ===================================================================

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate Haversine distance between two points."""
    R = 6371  # Earth radius in km
    
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    
    a = (np.sin(dlat/2)**2 + 
         np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon/2)**2)
    
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    
    return R * c


def move_shipment(ship_row, progress_increase=5):
    """
    Move a shipment along its route by increasing progress.
    
    Args:
        ship_row: Shipment data row
        progress_increase: Progress percentage increase (default 5%)
    
    Returns:
        dict: Updated shipment data
    """
    new_progress = min(ship_row['Progress_Pct'] + progress_increase, 100)
    
    # If completed, mark as delivered
    if new_progress >= 100:
        ship_row['Status'] = 'Delivered'
        ship_row['Progress_Pct'] = 100
        ship_row['Current_Lat'] = ship_row['Dest_Lat']
        ship_row['Current_Long'] = ship_row['Dest_Long']
    else:
        # Calculate new position based on progress
        progress_ratio = new_progress / 100.0
        
        ship_row['Current_Lat'] = (
            ship_row['Source_Lat'] + 
            (ship_row['Dest_Lat'] - ship_row['Source_Lat']) * progress_ratio
        )
        ship_row['Current_Long'] = (
            ship_row['Source_Long'] + 
            (ship_row['Dest_Long'] - ship_row['Source_Long']) * progress_ratio
        )
        ship_row['Progress_Pct'] = new_progress
    
    return ship_row


def inject_chaos_monkey(df, risks_df):
    """
    Chaos Monkey: Randomly inject delays into 3% of currently on-time shipments.
    
    Args:
        df: Shipments dataframe
        risks_df: Risk zones dataframe
    
    Returns:
        tuple: (updated_df, list of affected shipment IDs)
    """
    # Get on-time in-transit shipments (exclude already delayed/delivered/rerouted)
    on_time_mask = (df['Status'] == 'In-Transit') & (df['Risk_Zone'].isna())
    on_time_shipments = df[on_time_mask]
    
    if len(on_time_shipments) == 0:
        return df, []
    
    # Select 3% randomly (minimum 1, maximum 5)
    num_to_affect = max(1, min(5, int(len(on_time_shipments) * 0.03)))
    affected_indices = np.random.choice(on_time_shipments.index, size=num_to_affect, replace=False)
    
    # Unknown delay reasons
    unknown_reasons = [
        "Engine Failure",
        "Documentation Error",
        "Border Hold",
        "Mechanical Breakdown",
        "Crew Change Delay",
        "Fuel Supply Issue",
        "Weather Deviation",
        "Port Congestion"
    ]
    
    affected_ids = []
    
    for idx in affected_indices:
        # Change status to delayed
        df.at[idx, 'Status'] = 'Delayed'
        
        # Add random unknown reason
        reason = np.random.choice(unknown_reasons)
        df.at[idx, 'Risk_Factor_Log'] = reason
        
        # Push ETA by 24-48 hours
        delay_hours = np.random.randint(24, 49)
        current_eta = pd.to_datetime(df.at[idx, 'ETA_Current'])
        new_eta = current_eta + timedelta(hours=delay_hours)
        df.at[idx, 'ETA_Current'] = new_eta.strftime('%Y-%m-%d %H:%M:%S')
        
        affected_ids.append(df.at[idx, 'ShipmentID'])
    
    return df, affected_ids


def advance_time_simulation(df, risks_df):
    """
    Advance simulation by 24 hours:
    1. Move all in-transit shipments
    2. Inject random delays (chaos monkey)
    3. Update simulation date
    
    Args:
        df: Shipments dataframe
        risks_df: Risk zones dataframe
    
    Returns:
        tuple: (updated_df, simulation_log_entry)
    """
    log_entry = {
        'timestamp': st.session_state.simulation_date,
        'events': []
    }
    
    # Move all in-transit shipments
    in_transit_mask = df['Status'].isin(['In-Transit', 'Delayed'])
    moved_count = 0
    
    for idx in df[in_transit_mask].index:
        df.loc[idx] = move_shipment(df.loc[idx])
        moved_count += 1
    
    log_entry['events'].append(f"Moved {moved_count} shipments (+5% progress)")
    
    # Check for newly delivered
    newly_delivered = df[(df['Status'] == 'Delivered') & (df['Progress_Pct'] == 100)]
    if len(newly_delivered) > 0:
        log_entry['events'].append(f"✅ {len(newly_delivered)} shipments delivered")
    
    # Inject chaos monkey delays
    df, affected_ids = inject_chaos_monkey(df, risks_df)
    
    if len(affected_ids) > 0:
        log_entry['events'].append(f"🔴 Chaos Monkey: {len(affected_ids)} new delays ({', '.join(affected_ids)})")
    
    # Advance simulation date by 24 hours
    st.session_state.simulation_date += timedelta(hours=24)
    
    return df, log_entry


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


def calculate_reroute_options(ship_data, current_date):
    """
    Calculate two reroute options: Expedite (Air) vs Eco-Route (Sea).
    
    Args:
        ship_data: Single shipment row (pd.Series)
        current_date: Current simulation date
    
    Returns:
        dict: Two options with metrics (expedite, eco)
    """
    current_co2 = ship_data.get('CO2_Emissions_Kg', 10000)
    current_weight = ship_data.get('Weight_Kg', 15000)
    
    # Option 1: Expedite (Air Freight)
    expedite_option = {
        'mode': 'Air',
        'mode_emoji': '✈️',
        'eta': current_date + timedelta(days=2),
        'co2_kg': current_co2 * 50,  # Air is very carbon-intensive
        'cost_usd': 5000 + (current_weight * 0.3),  # High cost
        'time_saved_hours': 120,  # 5 days faster than original
        'label': '🚀 Expedite (Air Freight)',
        'description': 'Fastest delivery with air freight'
    }
    
    # Option 2: Eco-Route (Sea Optimization)
    eco_option = {
        'mode': 'Sea',
        'mode_emoji': '🚢',
        'eta': current_date + timedelta(days=7),
        'co2_kg': current_co2 * 1.1,  # Slightly higher due to detour
        'cost_usd': 500 + (current_weight * 0.02),  # Low cost
        'time_saved_hours': -48,  # 2 days slower than original
        'label': '🌿 Eco-Route (Sea Optimization)',
        'description': 'Lowest emissions with optimized sea route'
    }
    
    return {
        'expedite': expedite_option,
        'eco': eco_option
    }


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
                
                # Green marker at current location (FIX 2: Show ETA_Current with Updated indicator)
                mode_emoji = {'Air': '✈️', 'Sea': '🚢', 'Road': '🚛'}.get(ship.get('Transport_Mode', ''), '🚢')
                co2_info = f"<b>CO2:</b> {ship.get('CO2_Emissions_Kg', 'N/A'):.2f} kg<br>" if 'CO2_Emissions_Kg' in ship else ""
                mode_info = f"<b>Mode:</b> {mode_emoji} {ship.get('Transport_Mode', 'N/A')}<br>" if 'Transport_Mode' in ship else ""
                
                Marker(
                    location=[ship['Current_Lat'], ship['Current_Long']],
                    popup=folium.Popup(
                        f"<b>✅ {ship['ShipmentID']}</b><br>"
                        f"<b>Status:</b> <span style='color: green;'>REROUTED</span><br>"
                        f"<b>Carrier:</b> {ship['Carrier']}<br>"
                        f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                        f"{mode_info}"
                        f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                        f"<b>ETA:</b> {ship['ETA_Current']} (Updated)<br>"
                        f"{co2_info}"
                        f"<b>Note:</b> AI-optimized safe route",
                        max_width=300
                    ),
                    tooltip=f"✅ {ship['ShipmentID']} - SAFE",
                    icon=folium.Icon(color='green', icon='check-circle', prefix='fa')
                ).add_to(m)
                
                # Add source marker
                Marker(
                    location=[ship['Source_Lat'], ship['Source_Long']],
                    popup=folium.Popup(f"<b>📍 Origin:</b> {ship['Source']}<br><b>Shipment:</b> {ship['ShipmentID']}", max_width=200),
                    tooltip=f"📍 {ship['Source']}",
                    icon=folium.Icon(color='lightgreen', icon='play-circle', prefix='fa')
                ).add_to(m)
                
                # Add destination marker
                Marker(
                    location=[ship['Dest_Lat'], ship['Dest_Long']],
                    popup=folium.Popup(f"<b>🎯 Destination:</b> {ship['Destination']}<br><b>Shipment:</b> {ship['ShipmentID']}", max_width=200),
                    tooltip=f"🎯 {ship['Destination']}",
                    icon=folium.Icon(color='purple', icon='flag-checkered', prefix='fa')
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
                
                # Red marker at current location (FIX 2: Show ETA_Current)
                mode_emoji = {'Air': '✈️', 'Sea': '🚢', 'Road': '🚛'}.get(ship.get('Transport_Mode', ''), '🚢')
                co2_info = f"<b>CO2:</b> {ship.get('CO2_Emissions_Kg', 'N/A'):.2f} kg<br>" if 'CO2_Emissions_Kg' in ship else ""
                mode_info = f"<b>Mode:</b> {mode_emoji} {ship.get('Transport_Mode', 'N/A')}<br>" if 'Transport_Mode' in ship else ""
                
                Marker(
                    location=[ship['Current_Lat'], ship['Current_Long']],
                    popup=folium.Popup(
                        f"<b>🚨 {ship['ShipmentID']}</b><br>"
                        f"<b>Status:</b> <span style='color: red;'>DELAYED</span><br>"
                        f"<b>Carrier:</b> {ship['Carrier']}<br>"
                        f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                        f"{mode_info}"
                        f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                        f"<b>ETA:</b> {ship['ETA_Current']}<br>"
                        f"{co2_info}"
                        f"<b>Risk Factor:</b> {ship['Risk_Factor_Log']}",
                        max_width=300
                    ),
                    tooltip=f"🚨 {ship['ShipmentID']}",
                    icon=folium.Icon(color='red', icon='exclamation-triangle', prefix='fa')
                ).add_to(m)
                
                # Add source marker
                Marker(
                    location=[ship['Source_Lat'], ship['Source_Long']],
                    popup=folium.Popup(f"<b>📍 Origin:</b> {ship['Source']}<br><b>Shipment:</b> {ship['ShipmentID']}", max_width=200),
                    tooltip=f"📍 {ship['Source']}",
                    icon=folium.Icon(color='lightgreen', icon='play-circle', prefix='fa')
                ).add_to(m)
                
                # Add destination marker
                Marker(
                    location=[ship['Dest_Lat'], ship['Dest_Long']],
                    popup=folium.Popup(f"<b>🎯 Destination:</b> {ship['Destination']}<br><b>Shipment:</b> {ship['ShipmentID']}", max_width=200),
                    tooltip=f"🎯 {ship['Destination']}",
                    icon=folium.Icon(color='purple', icon='flag-checkered', prefix='fa')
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
            # FIX 2: Show ETA_Current instead of ETA_Original
            eta_display = ship['ETA_Current']
            if ship['Status'] == 'Rerouted':
                eta_display = f"{ship['ETA_Current']} (Updated)"
            
            mode_emoji = {'Air': '✈️', 'Sea': '🚢', 'Road': '🚛'}.get(ship.get('Transport_Mode', ''), '🚢')
            co2_info = f"<b>CO2:</b> {ship.get('CO2_Emissions_Kg', 'N/A'):.2f} kg<br>" if 'CO2_Emissions_Kg' in ship else ""
            mode_info = f"<b>Mode:</b> {mode_emoji} {ship.get('Transport_Mode', 'N/A')}<br>" if 'Transport_Mode' in ship else ""
            
            Marker(
                location=[ship['Current_Lat'], ship['Current_Long']],
                popup=folium.Popup(
                    f"<b>🚢 {ship['ShipmentID']}</b><br>"
                    f"<b>Status:</b> {ship['Status']}<br>"
                    f"<b>Carrier:</b> {ship['Carrier']}<br>"
                    f"<b>Route:</b> {ship['Source']} → {ship['Destination']}<br>"
                    f"{mode_info}"
                    f"<b>Progress:</b> {ship['Progress_Pct']}%<br>"
                    f"<b>ETA:</b> {eta_display}<br>"
                    f"{co2_info}",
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


def create_map_with_alternative_route(ship_data, risks_df, alternative_route, selected_option=None):
    """
    Create map showing original route and AI-generated alternative routes.
    
    Args:
        ship_data: Single shipment row (pd.Series)
        risks_df: Risk zones dataframe
        alternative_route: List of (lat, lon) tuples for alternative route
        selected_option: 'expedite', 'eco', or None (shows both)
    
    Returns:
        folium.Map: Map with routes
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
    
    # Show both options or selected option
    if selected_option is None or selected_option == 'expedite':
        # Air Expedite route (blue, solid line)
        PolyLine(
            locations=alternative_route,
            color='#1E90FF',  # Dodger Blue
            weight=5,
            opacity=0.9 if selected_option == 'expedite' else 0.6,
            dash_array='5, 10' if selected_option is None else None,
            tooltip="✈️ Expedite (Air) - Fast Route"
        ).add_to(m)
    
    if selected_option is None or selected_option == 'eco':
        # Eco Sea route (green, dashed line)
        PolyLine(
            locations=alternative_route,
            color='#32CD32',  # Lime Green
            weight=5,
            opacity=0.9 if selected_option == 'eco' else 0.6,
            dash_array='15, 10',
            tooltip="🌿 Eco-Route (Sea) - Sustainable Route"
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
    st.title("🌍 Logistics Control Tower")
    st.markdown("**Smart Route Monitoring, AI-Powered Risk Mitigation & Time-Based Simulation Engine**")
    st.divider()
    
    # Load data (only first time or when explicitly reloaded)
    if st.session_state.shipments_data is None:
        st.session_state.shipments_data = load_shipments()
    
    shipments_df = st.session_state.shipments_data.copy()
    risks_df = load_risks()
    
    if shipments_df.empty:
        st.error("❌ No shipment data available. Please run the data generator first.")
        st.code("python src/utils/data_generator.py")
        return
    
    # ===================================================================
    # DATA VALIDITY CHECK - Show banner if data is outdated
    # ===================================================================
    
    # Check data validity only once per session
    if 'data_validity_checked' not in st.session_state:
        st.session_state.data_validity_checked = True
        needs_refresh = check_data_validity(shipments_df)
        
        if needs_refresh:
            st.warning("""
            ⚠️ **Data Update Available**: Your shipment data appears outdated. 
            Many shipments have past ETAs. Click the **🔄 Refresh Data** button in the Shipping Dashboard tab to update all data to current dates.
            """)
    
    # Apply rerouted status to dataframe (in-memory update for this session)
    for shipment_id in st.session_state.rerouted_shipments:
        shipments_df.loc[shipments_df['ShipmentID'] == shipment_id, 'Status'] = 'Rerouted'
    
    # ===================================================================
    # TABS: Shipping Dashboard, World Dashboard, AI Copilot, Analytics & Simulations
    # ===================================================================
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ Shipping Dashboard", "🌎 World Dashboard", "🤖 AI Copilot", "📊 Analytics", "⏰ Simulations"])
    
    # ===================================================================
    # TAB 1: SHIPPING DASHBOARD (Original functionality)
    # ===================================================================
    
    with tab1:
        render_map_dashboard(shipments_df, risks_df)
    
    # ===================================================================
    # TAB 2: WORLD DASHBOARD (Global Weather & Risks)
    # ===================================================================
    
    with tab2:
        render_world_dashboard(risks_df)
    
    # ===================================================================
    # TAB 3: AI COPILOT (Chat Interface with RAG)
    # ===================================================================
    
    with tab3:
        render_ai_copilot(shipments_df, risks_df)
    
    # ===================================================================
    # TAB 4: ANALYTICS (Executive Dashboard)
    # ===================================================================
    
    with tab4:
        render_analytics_tab(shipments_df, risks_df)
    
    # ===================================================================
    # TAB 5: SIMULATIONS (Time-based Digital Twin)
    # ===================================================================
    
    with tab5:
        render_simulations_tab(shipments_df, risks_df)


def render_map_dashboard(shipments_df, risks_df):
    """Render the shipping dashboard tab."""
    
    # ===================================================================
    # SIDEBAR - PROFESSIONAL UI REDESIGN
    # ===================================================================
    
    st.sidebar.header("⚙️ Logistics Control")
    st.sidebar.markdown("**Digital Twin Command Center**")
    st.sidebar.divider()
    
    # ===================================================================
    # SECTION 1: FILTERS (Cleanly Grouped)
    # ===================================================================
    
    st.sidebar.subheader("🔍 Filters")
    
    # Customer filter with Titanium as default
    if 'CustomerName' in shipments_df.columns:
        unique_customers = sorted(shipments_df['CustomerName'].dropna().unique().tolist())
        
        # Set default to Titanium Consumer Goods if exists
        default_customer = "Titanium Consumer Goods" if "Titanium Consumer Goods" in unique_customers else unique_customers[0]
        default_index = unique_customers.index(default_customer) if default_customer in unique_customers else 0
        
        selected_customer = st.sidebar.selectbox(
            "Customer:",
            options=["All"] + unique_customers,
            index=default_index + 1 if default_customer != "All" else 0,
            help="Select customer to filter shipments"
        )
    else:
        selected_customer = 'All'
    
    # Status filter - multiselect dropdown for flexibility
    unique_statuses = shipments_df['Status'].unique().tolist()
    selected_statuses = st.sidebar.multiselect(
        "Status:",
        options=unique_statuses,
        default=unique_statuses,
        help="Select one or more statuses to display",
        placeholder="Choose status filters"
    )
    
    # 🌱 NEW: Transport Mode filter
    if 'Transport_Mode' in shipments_df.columns:
        unique_modes = sorted(shipments_df['Transport_Mode'].dropna().unique().tolist())
        selected_modes = st.sidebar.multiselect(
            "🌱 Transport Mode:",
            options=unique_modes,
            default=unique_modes,
            help="Filter by transport mode (Sea, Road, Air)",
            placeholder="Choose transport modes"
        )
    else:
        selected_modes = []
    
    st.sidebar.divider()
    
    # Apply filters
    filtered_df = shipments_df.copy()
    
    if selected_customer != 'All':
        filtered_df = filtered_df[filtered_df['CustomerName'] == selected_customer]
    
    # Apply multiselect status filter
    if selected_statuses:
        filtered_df = filtered_df[filtered_df['Status'].isin(selected_statuses)]
    
    # 🌱 NEW: Apply transport mode filter
    if 'Transport_Mode' in shipments_df.columns and selected_modes:
        filtered_df = filtered_df[filtered_df['Transport_Mode'].isin(selected_modes)]
    
    # Sidebar metrics - moved to bottom
    st.sidebar.divider()
    st.sidebar.subheader("📊 Quick Stats")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        st.metric("Total", len(filtered_df))
        st.metric("🚨 Delayed", len(filtered_df[filtered_df['Status'] == 'Delayed']))
    with col2:
        st.metric("🚢 Transit", len(filtered_df[filtered_df['Status'] == 'In-Transit']))
        st.metric("✅ Delivered", len(filtered_df[filtered_df['Status'] == 'Delivered']))
    
    # 🌱 NEW: Sustainability metrics in sidebar
    if 'CO2_Emissions_Kg' in filtered_df.columns:
        st.sidebar.divider()
        st.sidebar.subheader("🌱 Sustainability")
        
        total_co2 = filtered_df['CO2_Emissions_Kg'].sum()
        avg_co2 = filtered_df['CO2_Emissions_Kg'].mean()
        
        # Convert to tonnes if > 1000 kg
        if total_co2 > 1000:
            st.sidebar.metric("Total Carbon", f"{total_co2/1000:.2f} tonnes")
        else:
            st.sidebar.metric("Total Carbon", f"{total_co2:.2f} kg")
        
        st.sidebar.metric("Avg per Shipment", f"{avg_co2:.2f} kg")
    
    # ===================================================================
    # SIDEBAR: DOCUMENTATION LINKS
    # ===================================================================
    st.sidebar.divider()
    st.sidebar.markdown("### 📚 Documentation")
    
    # Get paths to HTML files
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_details_path = os.path.join(current_dir, "data", "project_details.html")
    technical_details_path = os.path.join(current_dir, "data", "technical_details.html")
    
    # Create two columns for the buttons
    doc_col1, doc_col2 = st.sidebar.columns(2)
    
    with doc_col1:
        if st.button("📋 Project\nDetails", key="project_btn", width="stretch", help="Open project overview"):
            # Read and display HTML content
            with open(project_details_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            # Open in a new window using JavaScript
            js_code = f"""
                <script>
                    var newWindow = window.open('', '_blank');
                    newWindow.document.write(`{html_content.replace('`', '\\`')}`);
                    newWindow.document.close();
                </script>
            """
            st.components.v1.html(js_code, height=0)
    
    with doc_col2:
        if st.button("⚙️ Technical\nDetails", key="tech_btn", width="stretch", help="Open technical architecture"):
            # Read and display HTML content
            with open(technical_details_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            # Open in a new window using JavaScript
            js_code = f"""
                <script>
                    var newWindow = window.open('', '_blank');
                    newWindow.document.write(`{html_content.replace('`', '\\`')}`);
                    newWindow.document.close();
                </script>
            """
            st.components.v1.html(js_code, height=0)
    
    st.sidebar.markdown("")  # Add spacing
    
    # ===================================================================
    # MAIN AREA: SHIPMENT SELECTOR
    # ===================================================================
    
    st.subheader("🎯 Shipment Selector")
    
    # Build selector options
    selector_options = ["Show Only Risks (Default)"] + filtered_df['ShipmentID'].tolist()
    
    # Check if shipment was selected from grid
    if 'selected_shipment_from_grid' in st.session_state and st.session_state.selected_shipment_from_grid:
        # Find index of selected shipment
        if st.session_state.selected_shipment_from_grid in selector_options:
            default_index = selector_options.index(st.session_state.selected_shipment_from_grid)
            st.session_state.selected_shipment_from_grid = None  # Reset after use
        else:
            default_index = 0
    else:
        default_index = 0
    
    selected_shipment = st.selectbox(
        "Select view mode:",
        options=selector_options,
        index=default_index,
        help="Choose 'Show Only Risks' to see all delayed shipments, or select a specific shipment ID"
    )
    
    # Store current selection in session state
    st.session_state.current_selected_shipment = selected_shipment
    
    st.divider()
    
    # ===================================================================
    # 🌱 NEW: SUSTAINABILITY METRICS (TOP OF DASHBOARD)
    # ===================================================================
    
    if 'CO2_Emissions_Kg' in filtered_df.columns:
        st.subheader("🌱 Sustainability Dashboard")
        
        # Custom CSS to reduce metric font size for better readability
        st.markdown("""
        <style>
        [data-testid="stMetricValue"] {
            font-size: 1.5rem !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        with metric_col1:
            total_co2 = filtered_df['CO2_Emissions_Kg'].sum()
            if total_co2 > 1000:
                st.metric(
                    "Total Carbon Footprint", 
                    f"{total_co2/1000:.2f} tonnes",
                    help="Total CO2 emissions for all active shipments"
                )
            else:
                st.metric(
                    "Total Carbon Footprint", 
                    f"{total_co2:.2f} kg",
                    help="Total CO2 emissions for all active shipments"
                )
        
        with metric_col2:
            avg_co2 = filtered_df['CO2_Emissions_Kg'].mean()
            st.metric(
                "Avg Emission per Shipment", 
                f"{avg_co2:.2f} kg",
                help="Average CO2 emissions per shipment"
            )
        
        with metric_col3:
            if 'Weight_Kg' in filtered_df.columns:
                total_weight = filtered_df['Weight_Kg'].sum()
                st.metric(
                    "Total Cargo Weight", 
                    f"{total_weight/1000:.2f} tonnes",
                    help="Total weight of all cargo"
                )
        
        with metric_col4:
            if 'Transport_Mode' in filtered_df.columns:
                # Calculate most eco-friendly mode percentage
                sea_count = len(filtered_df[filtered_df['Transport_Mode'] == 'Sea'])
                eco_pct = (sea_count / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
                st.metric(
                    "Eco-Friendly %", 
                    f"{eco_pct:.1f}%",
                    help="Percentage of shipments using Sea transport (most eco-friendly)"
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
    
    # Capture map clicks to enable shipment selection
    map_data = st_folium(
        control_map,
        width=None,
        height=550,
        returned_objects=["last_object_clicked"]
    )
    
    # Handle map clicks - select shipment if marker was clicked
    if map_data and map_data.get("last_object_clicked"):
        clicked_tooltip = map_data["last_object_clicked"].get("tooltip", "")
        # Extract shipment ID from tooltip (format: "🚨 SHP-XXX" or "✅ SHP-XXX - SAFE")
        import re
        match = re.search(r'SHP-[A-Z0-9\-]+', str(clicked_tooltip))
        if match:
            clicked_shipment_id = match.group(0)
            # Only change if it's a different shipment and it exists in filtered data
            if clicked_shipment_id != selected_shipment and clicked_shipment_id in filtered_df['ShipmentID'].values:
                st.session_state.selected_shipment_from_grid = clicked_shipment_id
                st.session_state.show_ai_reroute = True  # Show AI recommendations
                st.rerun()
    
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
            # Highlight section when accessed from grid
            if st.session_state.get('show_ai_reroute', False):
                st.markdown("---")
                st.markdown("### 🎯 **AI Recommendation Engine** (Activated from Grid)")
                st.markdown("*This shipment requires attention. Review AI-powered reroute options below.*")
                st.session_state.show_ai_reroute = False  # Reset flag
            else:
                st.subheader("🤖 AI Recommendation Engine")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Check if already rerouted (FIX 1: Show green banner for rerouted)
                if ship_data['Status'] == 'Rerouted' or selected_shipment in st.session_state.rerouted_shipments:
                    st.success(f"✅ **Shipment Rerouted & Optimized:** {selected_shipment} is now using the AI-recommended safe route")
                elif is_at_risk:
                    st.warning(f"⚠️ **Risk Detected:** {selected_shipment} is {'delayed' if ship_data['Status'] == 'Delayed' else 'in a risk zone'}")
                    
                    if st.button("⚡ Generate AI Reroute Proposal", type="primary", width='stretch'):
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
                st.subheader("✨ AI-Generated Green Decision Making")
                st.info("🌱 **Green Logistics:** Choose between speed and sustainability")
                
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
                
                # Generate alternative route coordinates
                alt_route = generate_alternative_route(
                    ship_data['Source_Lat'], ship_data['Source_Long'],
                    ship_data['Dest_Lat'], ship_data['Dest_Long'],
                    ship_data['Current_Lat'], ship_data['Current_Long'],
                    risk_lat, risk_lon
                )
                
                # Calculate two reroute options
                current_sim_date = st.session_state.simulation_date
                options = calculate_reroute_options(ship_data, current_sim_date)
                
                # ===================================================================
                # TWO-COLUMN LAYOUT: Expedite vs Eco-Route
                # ===================================================================
                option_col1, option_col2 = st.columns(2)
                
                # ===================================================================
                # OPTION 1: EXPEDITE (AIR FREIGHT)
                # ===================================================================
                with option_col1:
                    st.markdown("#### 🚀 Expedite (Air Freight)")
                    st.markdown("**Fast delivery, higher emissions**")
                    
                    exp_opt = options['expedite']
                    
                    exp_met1, exp_met2 = st.columns(2)
                    with exp_met1:
                        st.metric(
                            "ETA",
                            exp_opt['eta'].strftime('%m/%d %H:%M'),
                            delta="2 days",
                            delta_color="normal"
                        )
                    with exp_met2:
                        st.metric(
                            "Mode",
                            f"{exp_opt['mode_emoji']} Air",
                            delta="Fastest"
                        )
                    
                    exp_met3, exp_met4 = st.columns(2)
                    with exp_met3:
                        st.metric(
                            "CO2 Emissions",
                            f"{exp_opt['co2_kg']/1000:.1f} tonnes",
                            delta=f"+{(exp_opt['co2_kg']/ship_data.get('CO2_Emissions_Kg', 10000)*100 - 100):.0f}%",
                            delta_color="inverse"
                        )
                    with exp_met4:
                        st.metric(
                            "Estimated Cost",
                            f"${exp_opt['cost_usd']:.0f}",
                            delta="High",
                            delta_color="inverse"
                        )
                    
                    st.markdown("---")
                    if st.button(
                        "✈️ Select Expedited",
                        type="primary",
                        width='stretch',
                        key=f"expedite_{selected_shipment}"
                    ):
                        st.session_state.selected_reroute_option = 'expedite'
                        st.session_state.reroute_details = exp_opt
                        st.session_state.reroute_alternative_route = alt_route
                
                # ===================================================================
                # OPTION 2: ECO-ROUTE (SEA OPTIMIZATION)
                # ===================================================================
                with option_col2:
                    st.markdown("#### 🌿 Eco-Route (Sea Optimization)")
                    st.markdown("**Sustainable delivery, lower cost**")
                    
                    eco_opt = options['eco']
                    
                    eco_met1, eco_met2 = st.columns(2)
                    with eco_met1:
                        st.metric(
                            "ETA",
                            eco_opt['eta'].strftime('%m/%d %H:%M'),
                            delta="7 days",
                            delta_color="normal"
                        )
                    with eco_met2:
                        st.metric(
                            "Mode",
                            f"{eco_opt['mode_emoji']} Sea",
                            delta="Eco-Friendly"
                        )
                    
                    eco_met3, eco_met4 = st.columns(2)
                    with eco_met3:
                        st.metric(
                            "CO2 Emissions",
                            f"{eco_opt['co2_kg']/1000:.1f} tonnes",
                            delta=f"+{(eco_opt['co2_kg']/ship_data.get('CO2_Emissions_Kg', 10000)*100 - 100):.0f}%",
                            delta_color="normal"
                        )
                    with eco_met4:
                        st.metric(
                            "Estimated Cost",
                            f"${eco_opt['cost_usd']:.0f}",
                            delta="Low",
                            delta_color="normal"
                        )
                    
                    st.markdown("---")
                    if st.button(
                        "🌿 Select Eco-Route",
                        type="secondary",
                        width='stretch',
                        key=f"eco_{selected_shipment}"
                    ):
                        st.session_state.selected_reroute_option = 'eco'
                        st.session_state.reroute_details = eco_opt
                        st.session_state.reroute_alternative_route = alt_route
                
                # ===================================================================
                # SHOW MAP WITH ALTERNATIVE ROUTE
                # ===================================================================
                st.divider()
                st.markdown("**📍 Route Visualization:**")
                
                # Determine which option to highlight on map
                selected_map_option = None
                if hasattr(st.session_state, 'selected_reroute_option'):
                    selected_map_option = st.session_state.selected_reroute_option
                
                # Show legend
                if selected_map_option is None:
                    st.info("🗺️ **Map Legend:** ❌ Red (Delayed) | ✈️ Blue (Air Fast) | 🌿 Green (Sea Eco)")
                elif selected_map_option == 'expedite':
                    st.info("🗺️ **Selected Route:** ✈️ Blue (Air Expedite) - 2 days")
                else:
                    st.info("🗺️ **Selected Route:** 🌿 Green (Sea Eco-Route) - 7 days")
                
                reroute_map = create_map_with_alternative_route(ship_data, risks_df, alt_route, selected_map_option)
                st_folium(
                    reroute_map,
                    width=None,
                    height=450,
                    returned_objects=[]
                )
                
                # ===================================================================
                # APPROVAL WORKFLOW (After Option Selection)
                # ===================================================================
                if hasattr(st.session_state, 'selected_reroute_option'):
                    st.markdown("---")
                    st.markdown("### 🔒 Final Approval Required")
                    
                    selected_option = st.session_state.selected_reroute_option
                    reroute_details = st.session_state.reroute_details
                    
                    st.info(f"**Selected Option:** {reroute_details['label']}")
                    
                    approve_col1, approve_col2, approve_col3 = st.columns([2, 1, 1])
                    
                    with approve_col1:
                        st.markdown(f"**Mode:** {reroute_details['mode_emoji']} {reroute_details['mode']} | **ETA:** {reroute_details['eta'].strftime('%Y-%m-%d %H:%M')} | **CO2:** {reroute_details['co2_kg']:.0f} kg")
                    
                    with approve_col2:
                        if st.button("✅ Approve", type="primary", width='stretch', key=f"approve_{selected_shipment}"):
                            # Store the alternative route in session state
                            st.session_state.rerouted_shipments[selected_shipment] = st.session_state.reroute_alternative_route
                            
                            # Get selected option details
                            reroute_opt = st.session_state.reroute_details
                            option_type = st.session_state.selected_reroute_option
                            
                            # ===== GREEN REROUTE: Save to CSV with new mode and CO2 =====
                            try:
                                # Load the original CSV file
                                csv_path = "data/synthetic/shipments.csv"
                                df_disk = pd.read_csv(csv_path, dtype={'Risk_Factor_Log': str})
                                
                                # Find and update the shipment row
                                mask = df_disk['ShipmentID'] == selected_shipment
                                if mask.any():
                                    # Update Status based on option
                                    if option_type == 'expedite':
                                        df_disk.loc[mask, 'Status'] = 'Rerouted (Expedited)'
                                        df_disk.loc[mask, 'Risk_Factor_Log'] = 'Rerouted via AI - Air Expedite'
                                    else:  # eco
                                        df_disk.loc[mask, 'Status'] = 'Rerouted (Green)'
                                        df_disk.loc[mask, 'Risk_Factor_Log'] = 'Rerouted via AI - Eco Sea Route'
                                    
                                    # Update Transport Mode
                                    df_disk.loc[mask, 'Transport_Mode'] = reroute_opt['mode']
                                    
                                    # Update CO2 Emissions
                                    df_disk.loc[mask, 'CO2_Emissions_Kg'] = reroute_opt['co2_kg']
                                    
                                    # Update ETA to new calculated ETA
                                    df_disk.loc[mask, 'ETA_Current'] = reroute_opt['eta'].strftime('%Y-%m-%d %H:%M:%S')
                                    
                                    # Save back to CSV
                                    df_disk.to_csv(csv_path, index=False)
                                    
                                    # Update session state dataframe
                                    status_val = 'Rerouted (Expedited)' if option_type == 'expedite' else 'Rerouted (Green)'
                                    st.session_state.shipments_data.loc[
                                        st.session_state.shipments_data['ShipmentID'] == selected_shipment, 
                                        'Status'
                                    ] = status_val
                                    st.session_state.shipments_data.loc[
                                        st.session_state.shipments_data['ShipmentID'] == selected_shipment, 
                                        'Transport_Mode'
                                    ] = reroute_opt['mode']
                                    st.session_state.shipments_data.loc[
                                        st.session_state.shipments_data['ShipmentID'] == selected_shipment, 
                                        'CO2_Emissions_Kg'
                                    ] = reroute_opt['co2_kg']
                                    st.session_state.shipments_data.loc[
                                        st.session_state.shipments_data['ShipmentID'] == selected_shipment, 
                                        'ETA_Current'
                                    ] = reroute_opt['eta']
                                    
                                    # Reset AI reroute view
                                    st.session_state.show_ai_reroute = False
                                    del st.session_state.selected_reroute_option
                                    del st.session_state.reroute_details
                                    
                                    # Show success with toast notification
                                    st.toast(f"✅ {reroute_opt['label']} approved and saved!", icon="✅")
                                    st.success(f"✅ Reroute approved! Instructions sent to {ship_data['Carrier']}")
                                    st.balloons()
                                    st.rerun()
                                else:
                                    st.error(f"❌ Shipment {selected_shipment} not found in database")
                            except Exception as e:
                                st.error(f"❌ Failed to save reroute to database: {str(e)}")
                                # Still update session state even if file save fails
                                st.session_state.shipments_data.loc[
                                    st.session_state.shipments_data['ShipmentID'] == selected_shipment, 
                                    'Status'
                                ] = 'Rerouted'
                                st.session_state.show_ai_reroute = False
                                st.rerun()
                
                    with approve_col3:
                        if st.button("❌ Reject", width='stretch', key=f"reject_{selected_shipment}"):
                            st.info("Reroute rejected. Maintaining current course.")
                            st.session_state.show_ai_reroute = False
                            if hasattr(st.session_state, 'selected_reroute_option'):
                                del st.session_state.selected_reroute_option
                                del st.session_state.reroute_details
                            st.rerun()
                        st.rerun()
    
    st.divider()
    
    # ===================================================================
    # DATA GRID (UPDATED WITH TIME COLUMNS)
    # ===================================================================
    
    st.subheader("📋 Shipment Data Grid")
    
    # 🌱 NEW: Add transport mode emoji mapping
    def get_mode_emoji(mode):
        emoji_map = {'Air': '✈️', 'Sea': '🚢', 'Road': '🚛'}
        return emoji_map.get(mode, '🚢')
    
    # 🌱 NEW: Add Mode column with emojis
    if 'Transport_Mode' in filtered_df.columns:
        filtered_df['Mode'] = filtered_df['Transport_Mode'].apply(
            lambda x: f"{get_mode_emoji(x)} {x}" if pd.notna(x) else "N/A"
        )
    
    # Prepare display columns with NEW time columns and 🌱 green logistics columns
    display_columns = [
        'ShipmentID', 'Status', 'Carrier', 'Source', 'Destination', 
        'Progress_Pct', 'Start_Date', 'ETA_Original', 'ETA_Current', 
        'Risk_Factor_Log'
    ]
    
    if 'CustomerName' in filtered_df.columns:
        display_columns.insert(1, 'CustomerName')
    
    # 🌱 NEW: Add green logistics columns to display
    if 'Mode' in filtered_df.columns:
        display_columns.insert(6, 'Mode')
    if 'Weight_Kg' in filtered_df.columns:
        display_columns.insert(7, 'Weight_Kg')
    if 'CO2_Emissions_Kg' in filtered_df.columns:
        # Rename for better display
        filtered_df['CO2 (kg)'] = filtered_df['CO2_Emissions_Kg'].round(2)
        display_columns.insert(8, 'CO2 (kg)')
    
    # Current_Location and Risk_Type are already added in load_shipments() function
    # No need to add them again here
    
    # Filter existing columns
    display_columns = [col for col in display_columns if col in filtered_df.columns]
    
    # NEW: Calculate ETA delays for display
    filtered_df['ETA_Delay_Hours'] = 0
    for idx, row in filtered_df.iterrows():
        try:
            eta_orig = pd.to_datetime(row['ETA_Original'])
            eta_curr = pd.to_datetime(row['ETA_Current'])
            delay = (eta_curr - eta_orig).total_seconds() / 3600
            filtered_df.at[idx, 'ETA_Delay_Hours'] = int(delay)
        except:
            filtered_df.at[idx, 'ETA_Delay_Hours'] = 0
    
    # Display dataframe with styling
    def highlight_status(row):
        # Red for delayed
        if row['Status'] == 'Delayed':
            return ['background-color: #ffcccc'] * len(row)
        # Green for delivered
        elif row['Status'] == 'Delivered':
            return ['background-color: #ccffcc'] * len(row)
        # Light blue for rerouted
        elif row['Status'] == 'Rerouted':
            return ['background-color: #ccffee'] * len(row)
        else:
            return [''] * len(row)
    
    # Add interactive navigation column
    st.markdown("**📋 Shipment Grid** (Click 'View on Map' to navigate to specific shipment)")
    
    # Add view toggle
    view_col1, view_col2 = st.columns([3, 1])
    with view_col2:
        view_mode = st.radio("View Mode:", ["Table", "Detailed"], horizontal=True, label_visibility="collapsed")
    
    if view_mode == "Table":
        # Show ALL original columns plus current location and risk type
        display_cols = [
            'ShipmentID', 'CustomerName', 'Carrier', 'Status', 'Source', 'Destination',
            'Source_Lat', 'Source_Long', 'Dest_Lat', 'Dest_Long',
            'Current_Lat', 'Current_Long', 'Current_Location',
            'Progress_Pct', 'Start_Date', 'ETA_Original', 'ETA_Current',
            'Risk_Zone', 'Risk_Type', 'Risk_Severity', 'Risk_Factor_Log',
            'Transport_Mode', 'Weight_Kg', 'CO2_Emissions_Kg'
        ]
        
        # Filter to only include columns that exist in the dataframe
        display_cols = [col for col in display_cols if col in filtered_df.columns]
        
        # Apply color coding based on status
        def color_status(val):
            if val == 'Delayed':
                return 'background-color: #ffcccc'
            elif val == 'Delivered':
                return 'background-color: #ccffcc'
            elif val == 'Rerouted':
                return 'background-color: #ccffff'
            return ''
        
        # Apply color coding to Risk_Severity
        def color_risk_severity(val):
            if val == 'CRITICAL':
                return 'background-color: #ff6b6b; color: white; font-weight: bold'
            elif val == 'HIGH':
                return 'background-color: #ffa500; color: white'
            elif val == 'MEDIUM':
                return 'background-color: #ffeb3b'
            return ''
        
        # Create styled dataframe
        styled_df = filtered_df[display_cols].style.map(
            color_status, subset=['Status']
        )
        
        # Add risk severity coloring if column exists
        if 'Risk_Severity' in display_cols:
            styled_df = styled_df.map(
                color_risk_severity, subset=['Risk_Severity']
            )
        
        st.dataframe(styled_df, use_container_width=True, height=400)
        
        # Quick Actions section - Show RISK shipments with pagination
        st.subheader("⚡ Quick Actions - Risk Shipments")
        
        # Filter for risk shipments (Status = 'Delayed' or Risk_Factor_Log != 'None')
        risk_df = filtered_df[
            (filtered_df['Status'] == 'Delayed') | 
            ((filtered_df['Risk_Factor_Log'] != 'None') & (filtered_df['Risk_Factor_Log'] != 'nan'))
        ]
        
        if len(risk_df) > 0:
            st.markdown(f"*Showing {len(risk_df)} risk shipment(s) based on current filters*")
            
            # Pagination for Quick Actions - ONE ROW of 5 items
            items_per_page = 5
            total_pages = (len(risk_df) - 1) // items_per_page + 1
            
            # Initialize Quick Actions page in session state
            if 'quick_actions_page' not in st.session_state:
                st.session_state.quick_actions_page = 1
            
            # Pagination controls
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if st.button("◀ Previous", key="qa_prev", disabled=(st.session_state.quick_actions_page == 1)):
                    st.session_state.quick_actions_page -= 1
                    st.rerun()
            with col2:
                st.markdown(f"<center>Page {st.session_state.quick_actions_page} of {total_pages}</center>", unsafe_allow_html=True)
            with col3:
                if st.button("Next ▶", key="qa_next", disabled=(st.session_state.quick_actions_page == total_pages)):
                    st.session_state.quick_actions_page += 1
                    st.rerun()
            
            # Calculate start and end indices for current page
            start_idx = (st.session_state.quick_actions_page - 1) * items_per_page
            end_idx = min(start_idx + items_per_page, len(risk_df))
            page_risk_df = risk_df.iloc[start_idx:end_idx]
            
            # Display risk shipments in ONE ROW of 5
            action_cols = st.columns(5)
            for idx, (i, row) in enumerate(page_risk_df.iterrows()):
                with action_cols[idx]:
                    if st.button(f"{row['ShipmentID']}\n{row['Status']}", 
                               key=f"action_{row['ShipmentID']}_{start_idx + idx}",
                               type="primary" if row['Status'] == 'Delayed' else "secondary",
                               use_container_width=True,
                               help=f"Risk: {row['Risk_Factor_Log']}"):
                        st.session_state['selected_shipment_from_grid'] = row['ShipmentID']
                        st.session_state['show_ai_reroute'] = True
                        st.rerun()
        else:
            st.info("✅ No risk shipments found based on current filters.")
    else:
        # Display detailed expander view with PAGINATION
        st.markdown(f"**Total Shipments:** {len(filtered_df)}")
        
        # Pagination settings
        items_per_page = 20
        total_pages = (len(filtered_df) - 1) // items_per_page + 1
        
        # Initialize page number in session state
        if 'shipment_grid_page' not in st.session_state:
            st.session_state.shipment_grid_page = 1
        
        # Pagination controls
        page_col1, page_col2, page_col3 = st.columns([1, 2, 1])
        
        with page_col1:
            if st.button("⬅️ Previous", disabled=(st.session_state.shipment_grid_page <= 1)):
                st.session_state.shipment_grid_page -= 1
                st.rerun()
        
        with page_col2:
            st.markdown(f"<div style='text-align: center; padding: 5px;'><b>Page {st.session_state.shipment_grid_page} of {total_pages}</b></div>", unsafe_allow_html=True)
        
        with page_col3:
            if st.button("Next ➡️", disabled=(st.session_state.shipment_grid_page >= total_pages)):
                st.session_state.shipment_grid_page += 1
                st.rerun()
        
        st.divider()
        
        # Calculate start and end indices for current page
        start_idx = (st.session_state.shipment_grid_page - 1) * items_per_page
        end_idx = min(start_idx + items_per_page, len(filtered_df))
        
        # Display shipments for current page
        page_df = filtered_df.iloc[start_idx:end_idx]
        
        for idx, row in page_df.iterrows():
            with st.expander(f"{row['ShipmentID']} - {row['Status']} ({row['Source']} → {row['Destination']})", expanded=False):
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.write(f"**Carrier:** {row['Carrier']}")
                    st.write(f"**Progress:** {row['Progress_Pct']}%")
                    st.write(f"**Transport:** {row.get('Transport_Mode', 'N/A')}")
                
                with col2:
                    st.write(f"**ETA Original:** {row['ETA_Original']}")
                    st.write(f"**ETA Current:** {row['ETA_Current']}")
                    if row['Status'] == 'Delayed':
                        st.write(f"**⚠️ Risk:** {row.get('Risk_Factor_Log', 'N/A')}")
                
                with col3:
                    if st.button("🗺️ View on Map", key=f"view_map_{row['ShipmentID']}", width="stretch"):
                        st.session_state.selected_shipment_from_grid = row['ShipmentID']
                        # Scroll to top by setting flag
                        st.rerun()
                    
                    # Show AI Reroute button for delayed shipments
                    if row['Status'] == 'Delayed' and row['ShipmentID'] not in st.session_state.rerouted_shipments:
                        if st.button("🤖 AI Reroute", key=f"ai_reroute_{row['ShipmentID']}", width="stretch", type="primary"):
                            st.session_state.selected_shipment_from_grid = row['ShipmentID']
                            st.session_state.show_ai_reroute = True
                            st.rerun()
        
        # Bottom pagination controls
        st.divider()
        page_col1_b, page_col2_b, page_col3_b = st.columns([1, 2, 1])
        
        with page_col1_b:
            if st.button("⬅️ Prev", key="prev_bottom", disabled=(st.session_state.shipment_grid_page <= 1)):
                st.session_state.shipment_grid_page -= 1
                st.rerun()
        
        with page_col2_b:
            st.markdown(f"<div style='text-align: center; padding: 5px;'><b>Showing {start_idx + 1}-{end_idx} of {len(filtered_df)}</b></div>", unsafe_allow_html=True)
        
        with page_col3_b:
            if st.button("Nxt ➡️", key="next_bottom", disabled=(st.session_state.shipment_grid_page >= total_pages)):
                st.session_state.shipment_grid_page += 1
                st.rerun()
    
    # ETA Delay Summary
    st.markdown("**⏰ ETA Delay Summary:**")
    delay_col1, delay_col2, delay_col3 = st.columns(3)
    
    with delay_col1:
        delayed_shipments = filtered_df[filtered_df['ETA_Delay_Hours'] > 0]
        st.metric("Shipments with Delays", len(delayed_shipments))
    
    with delay_col2:
        if len(delayed_shipments) > 0:
            avg_delay = delayed_shipments['ETA_Delay_Hours'].mean()
            st.metric("Avg Delay", f"{avg_delay:.1f} hours")
        else:
            st.metric("Avg Delay", "0 hours")
    
    with delay_col3:
        if len(delayed_shipments) > 0:
            max_delay = delayed_shipments['ETA_Delay_Hours'].max()
            st.metric("Max Delay", f"{int(max_delay)} hours")
        else:
            st.metric("Max Delay", "0 hours")
    
    st.divider()
    
    # Download and Refresh buttons in columns
    col_download, col_refresh = st.columns([1, 1])
    
    with col_download:
        csv = filtered_df[display_columns].to_csv(index=False).encode('utf-8')
        
        # Create filename with selected filters
        status_str = '_'.join(selected_statuses) if selected_statuses else 'All'
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"logistics_data_{selected_customer}_{status_str}_{st.session_state.simulation_date.strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    with col_refresh:
        if st.button("🔄 Refresh Data", help="Update all data to current dates and add new shipments", width="stretch"):
            with st.spinner("Refreshing data... This may take a few seconds."):
                # Refresh all data
                new_shipments_df, new_orders_df, new_risks_df, summary = refresh_all_data()
                
                # Update session state
                st.session_state.shipments_data = new_shipments_df
                
                # Update and persist timestamp
                update_timestamp('shipping_refresh')
                
                # Clear cache to reload fresh data
                st.cache_data.clear()
                
                # Show success message
                st.success(f"""
                ✅ **Data Refreshed Successfully!**
                
                - 📦 Shipments updated: {summary['shipments_updated']}
                - 📝 Orders updated: {summary['orders_updated']}
                - 🆕 New shipments added: {summary['new_shipments_added']}
                - 🕒 Timestamp: {summary['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}
                """)
                
                # Rerun to show updated data
                st.rerun()
        
        # Display last refresh timestamp (from persistent storage)
        if st.session_state.persisted_shipping_refresh:
            last_refresh = st.session_state.persisted_shipping_refresh.strftime('%Y-%m-%d %H:%M:%S')
            st.markdown(f"<small>📅 Last refreshed: **{last_refresh}**</small>", unsafe_allow_html=True)
        else:
            st.markdown("<small>📅 No refresh yet</small>", unsafe_allow_html=True)


def extract_shipment_id(query: str) -> str:
    """
    Extract shipment ID from user query.
    
    Args:
        query: User's question
    
    Returns:
        Shipment ID (e.g., 'SHP-0293') or None
    """
    import re
    # Pattern to match SHP-XXXX or SHP-TCG-XXX format
    pattern = r'SHP-(?:TCG-)?\d+'
    match = re.search(pattern, query, re.IGNORECASE)
    return match.group(0).upper() if match else None


def get_shipment_details(shipment_id: str, shipments_df: pd.DataFrame) -> dict:
    """
    Get detailed information about a specific shipment.
    
    Args:
        shipment_id: Shipment ID to look up
        shipments_df: DataFrame with shipment data
    
    Returns:
        Dictionary with shipment details or None if not found
    """
    shipment = shipments_df[shipments_df['ShipmentID'] == shipment_id]
    
    if shipment.empty:
        return None
    
    row = shipment.iloc[0]
    
    # Calculate delay if applicable
    delay_hours = 0
    if row['Status'] in ['Delayed', 'Rerouted']:
        eta_orig = pd.to_datetime(row['ETA_Original'])
        eta_curr = pd.to_datetime(row['ETA_Current'])
        delay_hours = (eta_curr - eta_orig).total_seconds() / 3600
    
    # Calculate distance using haversine formula
    from math import radians, cos, sin, asin, sqrt
    def haversine(lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        return km
    
    source_lat = row.get('Source_Lat', 0)
    source_lon = row.get('Source_Long', 0)
    dest_lat = row.get('Dest_Lat', 0)
    dest_lon = row.get('Dest_Long', 0)
    
    distance_km = haversine(source_lat, source_lon, dest_lat, dest_lon) if all([source_lat, source_lon, dest_lat, dest_lon]) else 0
    
    # Handle Risk_Factor_Log properly (can be NaN, None, or string 'nan')
    risk_factor = row.get('Risk_Factor_Log', 'None')
    if pd.isna(risk_factor) or str(risk_factor).lower() == 'nan':
        risk_factor = 'None'
    
    return {
        'ShipmentID': row['ShipmentID'],
        'Customer': row.get('CustomerName', 'Unknown'),
        'Status': row['Status'],
        'Source': row.get('Source', 'Unknown'),
        'Destination': row.get('Destination', 'Unknown'),
        'Route': f"{row.get('Source', 'Unknown')} → {row.get('Destination', 'Unknown')}",
        'Current_Lat': row.get('Current_Lat', 'N/A'),
        'Current_Lon': row.get('Current_Long', 'N/A'),
        'Progress': row.get('Progress_Pct', 0),
        'ETA_Original': row['ETA_Original'],
        'ETA_Current': row['ETA_Current'],
        'Risk_Factor': risk_factor,
        'Delay_Hours': delay_hours,
        'Distance_KM': distance_km,
        'Carrier': row.get('Carrier', 'Unknown')
    }


def format_shipment_response(details: dict) -> str:
    """
    Format shipment details into a structured response.
    
    Args:
        details: Dictionary with shipment information
    
    Returns:
        Formatted markdown response
    """
    response = f"## 📦 Shipment Details: {details['ShipmentID']}\n\n"
    
    # Basic Information
    response += "### 🏢 Customer & Shipment Info\n"
    response += f"- **Customer:** {details['Customer']}\n"
    response += f"- **Carrier:** {details['Carrier']}\n"
    response += f"- **Route:** {details['Route']}\n"
    response += f"  - Source: {details['Source']}\n"
    response += f"  - Destination: {details['Destination']}\n"
    
    if details['Distance_KM'] > 0:
        response += f"- **Distance:** {details['Distance_KM']:,.0f} km\n"
    
    response += "\n"
    
    # Status Information
    status_emoji = {
        'In-Transit': '🚢',
        'Delayed': '⚠️',
        'Rerouted': '🔄',
        'Delivered': '✅'
    }
    emoji = status_emoji.get(details['Status'], '📍')
    
    response += f"### {emoji} Current Status\n"
    response += f"- **Status:** {details['Status']}\n"
    response += f"- **Progress:** {details['Progress']:.1f}%\n"
    
    if details['Current_Lat'] != 'N/A':
        response += f"- **Current Location:** ({details['Current_Lat']:.4f}, {details['Current_Lon']:.4f})\n"
    
    response += "\n"
    
    # ETA Information with Reroute Analysis
    response += "### ⏰ Timeline & ETA\n"
    
    try:
        eta_orig = pd.to_datetime(details['ETA_Original'])
        eta_curr = pd.to_datetime(details['ETA_Current'])
        
        response += f"- **Original ETA:** {eta_orig.strftime('%Y-%m-%d %H:%M')}\n"
        response += f"- **Current ETA:** {eta_curr.strftime('%Y-%m-%d %H:%M')}\n"
        
        if details['Status'] in ['Delayed', 'Rerouted']:
            delay_hours = details['Delay_Hours']
            response += f"- **Delay:** +{delay_hours:.1f} hours\n"
            
            # Reroute Action Explanation
            if details['Status'] == 'Rerouted':
                response += "\n### 🔄 Reroute Action Taken\n"
                response += f"- **Reason:** {details['Risk_Factor']}\n"
                response += f"- **Action:** Alternative route approved to minimize delay\n"
                response += f"- **Time Impact:** Originally delayed by {delay_hours:.1f} hours, optimized to {delay_hours:.1f} hours with reroute\n"
                
                # Cost Impact Estimation
                if delay_hours > 48:
                    cost_impact = "HIGH - Significant fuel and operational costs"
                elif delay_hours > 24:
                    cost_impact = "MEDIUM - Moderate additional costs"
                else:
                    cost_impact = "LOW - Minimal additional costs"
                
                response += f"- **Cost Impact:** {cost_impact}\n"
                response += f"- **Status:** ✅ Reroute successfully implemented\n"
            
            elif details['Status'] == 'Delayed':
                response += "\n### ⚠️ Delay Information\n"
                response += f"- **Risk Factor:** {details['Risk_Factor']}\n"
                response += f"- **Impact:** {delay_hours:.1f} hours behind schedule\n"
                
                # Recommendations
                if delay_hours > 48:
                    response += f"- **Recommendation:** Consider rerouting to minimize further delays\n"
                    response += f"- **Priority:** HIGH - Customer notification recommended\n"
                else:
                    response += f"- **Recommendation:** Monitor closely for any changes\n"
        
        elif details['Status'] == 'In-Transit':
            now = datetime.now()
            hours_remaining = (eta_curr - now).total_seconds() / 3600
            if hours_remaining > 0:
                response += f"- **Time Remaining:** {hours_remaining:.1f} hours\n"
                response += f"- **Status:** ✅ On schedule\n"
        
        elif details['Status'] == 'Delivered':
            response += f"- **Status:** ✅ Successfully delivered\n"
    
    except:
        response += f"- **ETA Information:** Available in dashboard\n"
    
    response += "\n---\n"
    response += "*For more details, check the Shipping Dashboard or contact operations.*\n"
    
    return response


def extract_relevant_section(full_text: str, query: str, max_chars: int = 800) -> str:
    """
    Extract the most relevant section from a document based on the query.
    
    Args:
        full_text: Full document text
        query: User's question
        max_chars: Maximum characters to return
    
    Returns:
        Relevant excerpt from the document
    """
    # Split document into paragraphs
    paragraphs = [p.strip() for p in full_text.split('\n\n') if p.strip()]
    
    # Extract key terms from query (simple approach)
    query_lower = query.lower()
    query_terms = set(query_lower.replace('?', '').replace('what', '').replace('is', '').replace('the', '').replace('your', '').split())
    query_terms = {term for term in query_terms if len(term) > 3}  # Keep only significant words
    
    # Score each paragraph based on query term matches
    scored_paragraphs = []
    for para in paragraphs:
        para_lower = para.lower()
        # Count matches
        score = sum(1 for term in query_terms if term in para_lower)
        # Bonus for terms in first line (likely a heading)
        first_line = para.split('\n')[0].lower() if '\n' in para else para_lower
        score += sum(2 for term in query_terms if term in first_line)
        scored_paragraphs.append((score, para))
    
    # Sort by score
    scored_paragraphs.sort(reverse=True, key=lambda x: x[0])
    
    # Build response from top paragraphs
    result = []
    total_chars = 0
    
    for score, para in scored_paragraphs:
        if score == 0:  # Stop if no matches
            break
        if total_chars + len(para) > max_chars:
            # Add truncated paragraph if we have room
            remaining = max_chars - total_chars
            if remaining > 100:  # Only add if meaningful
                result.append(para[:remaining] + "...")
            break
        result.append(para)
        total_chars += len(para) + 2  # +2 for paragraph separation
    
    if not result:
        # If no matches, return first section (likely header + first paragraph)
        return '\n\n'.join(paragraphs[:2])[:max_chars] + "..."
    
    return '\n\n'.join(result)


def render_world_dashboard(risks_df):
    """Render the world dashboard with global weather and risks visualization."""
    
    st.subheader("🌎 World Dashboard - Global Weather & Risk Monitoring")
    st.markdown("**Real-time visualization of weather conditions and risk zones worldwide**")
    st.divider()
    
    # Load weather data
    weather_df = load_weather()
    
    # Display summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🌦️ Weather Points", len(weather_df) if not weather_df.empty else 0)
    
    with col2:
        st.metric("⚠️ Risk Zones", len(risks_df) if not risks_df.empty else 0)
    
    with col3:
        if not risks_df.empty and 'Severity' in risks_df.columns:
            critical_risks = len(risks_df[risks_df['Severity'] == 'CRITICAL'])
            st.metric("🔴 Critical Risks", critical_risks)
        else:
            st.metric("🔴 Critical Risks", 0)
    
    with col4:
        if not weather_df.empty and 'Weather_Condition' in weather_df.columns:
            severe_weather = len(weather_df[weather_df['Weather_Condition'].isin(['Storm', 'Rain', 'Snow', 'Thunderstorm'])])
            st.metric("🌧️ Severe Weather", severe_weather)
        else:
            st.metric("🌧️ Severe Weather", 0)
    
    st.divider()
    
    # Create world map
    st.subheader("🗺️ Global Overview Map")
    
    # Initialize map centered on world view
    world_map = folium.Map(
        location=[20, 0],  # Center on equator
        zoom_start=2,
        tiles='OpenStreetMap',
        width='100%',
        height='100%'
    )
    
    # Add risk zones to map
    if not risks_df.empty:
        for _, risk in risks_df.iterrows():
            if pd.notna(risk.get('Lat')) and pd.notna(risk.get('Long')):
                # Color code by severity
                severity = risk.get('Severity', 'UNKNOWN')
                if severity == 'CRITICAL':
                    color = 'red'
                    icon_color = 'white'
                    icon = 'exclamation-triangle'
                elif severity == 'HIGH':
                    color = 'orange'
                    icon_color = 'white'
                    icon = 'warning'
                else:
                    color = 'yellow'
                    icon_color = 'black'
                    icon = 'info-sign'
                
                # Add circle for risk zone radius
                if pd.notna(risk.get('Radius_km')):
                    Circle(
                        location=[risk['Lat'], risk['Long']],
                        radius=risk['Radius_km'] * 1000,  # Convert km to meters
                        color=color,
                        fill=True,
                        fillColor=color,
                        fillOpacity=0.2,
                        popup=f"<b>{risk.get('Type', 'Risk')}</b><br>{risk.get('Description', 'N/A')}",
                        tooltip=f"{risk.get('Type', 'Risk')}: {severity}"
                    ).add_to(world_map)
                
                # Add marker at center
                folium.Marker(
                    location=[risk['Lat'], risk['Long']],
                    popup=folium.Popup(
                        f"""
                        <div style='width: 200px'>
                            <h4>{risk.get('Type', 'Risk Zone')}</h4>
                            <p><b>Severity:</b> {severity}</p>
                            <p><b>Description:</b> {risk.get('Description', 'N/A')}</p>
                            <p><b>Radius:</b> {risk.get('Radius_km', 'N/A')} km</p>
                        </div>
                        """,
                        max_width=250
                    ),
                    tooltip=f"⚠️ {risk.get('Type', 'Risk')}",
                    icon=folium.Icon(color=color, icon=icon, prefix='glyphicon')
                ).add_to(world_map)
    
    # Add weather markers to map
    if not weather_df.empty:
        for _, weather in weather_df.iterrows():
            if pd.notna(weather.get('Lat')) and pd.notna(weather.get('Long')):
                # Color code by weather condition
                condition = weather.get('Weather_Condition', '')
                if condition in ['Thunderstorm', 'Storm']:
                    color = 'darkred'
                    icon = 'cloud'
                elif condition in ['Rain', 'Drizzle']:
                    color = 'blue'
                    icon = 'cloud'
                elif condition in ['Snow']:
                    color = 'lightblue'
                    icon = 'cloud'
                else:
                    color = 'lightgray'
                    icon = 'cloud'
                
                # Create popup content
                popup_html = f"""
                <div style='width: 200px'>
                    <h4>🌦️ {weather.get('LocationName', 'Weather Station')}</h4>
                    <p><b>Condition:</b> {weather.get('Weather_Description', 'N/A')}</p>
                    <p><b>Temperature:</b> {weather.get('Temperature_C', 'N/A')}°C</p>
                    <p><b>Humidity:</b> {weather.get('Humidity_Pct', 'N/A')}%</p>
                    <p><b>Wind:</b> {weather.get('Wind_Speed_ms', 'N/A')} m/s</p>
                    <p><b>Visibility:</b> {weather.get('Visibility_m', 'N/A')} m</p>
                </div>
                """
                
                folium.CircleMarker(
                    location=[weather['Lat'], weather['Long']],
                    radius=5,
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=f"🌦️ {weather.get('LocationName', 'Weather')}: {condition}",
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.7
                ).add_to(world_map)
    
    # Display map
    st_folium(world_map, width=1400, height=600, key="world_map")
    
    # Show detailed tables
    st.divider()
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("⚠️ Active Risk Zones")
        if not risks_df.empty:
            # Display risks table with relevant columns
            display_cols = ['Type', 'Severity', 'Description', 'Radius_km']
            available_cols = [col for col in display_cols if col in risks_df.columns]
            st.dataframe(
                risks_df[available_cols],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No risk data available")
    
    with col_right:
        st.subheader("🌦️ Weather Conditions")
        if not weather_df.empty:
            # Display weather table with relevant columns
            display_cols = ['LocationName', 'Weather_Condition', 'Temperature_C', 'Humidity_Pct', 'Wind_Speed_ms']
            available_cols = [col for col in display_cols if col in weather_df.columns]
            st.dataframe(
                weather_df[available_cols].head(20),  # Show first 20 weather points
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No weather data available")
    
    # Weather statistics
    if not weather_df.empty and 'Weather_Condition' in weather_df.columns:
        st.divider()
        st.subheader("📊 Weather Statistics")
        
        col_stats1, col_stats2 = st.columns(2)
        
        with col_stats1:
            # Weather condition distribution
            weather_dist = weather_df['Weather_Condition'].value_counts()
            fig = px.pie(
                values=weather_dist.values,
                names=weather_dist.index,
                title="Weather Condition Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col_stats2:
            # Temperature distribution
            if 'Temperature_C' in weather_df.columns:
                fig = px.histogram(
                    weather_df,
                    x='Temperature_C',
                    nbins=20,
                    title="Temperature Distribution (°C)",
                    labels={'Temperature_C': 'Temperature (°C)'}
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ===================================================================
    # DATA UPDATE BUTTONS
    # ===================================================================
    
    st.divider()
    st.subheader("🔄 Data Management")
    
    col_btn1, col_btn2, col_spacer = st.columns([1, 1, 2])
    
    with col_btn1:
        if st.button("🌦️ Update Weather", type="primary", use_container_width=True):
            with st.spinner("Updating weather data from OpenWeatherMap..."):
                success, message = update_weather_data()
                if success:
                    st.success(message)
                    # Update and persist timestamp for weather
                    update_timestamp('weather_update')
                    # Clear cache to reload data
                    load_weather.clear()
                    st.rerun()
                else:
                    st.error(message)
    
    with col_btn2:
        if st.button("⚠️ Update Risks", type="primary", use_container_width=True):
            with st.spinner("Regenerating risk data..."):
                success, message = update_risk_data()
                if success:
                    st.success(message)
                    # Update and persist timestamp for risks
                    update_timestamp('risk_update')
                    # Clear cache to force reload
                    st.rerun()
                else:
                    st.error(message)
    
    # Display last update timestamps (from persistent storage)
    st.markdown("**Last Updates:**", unsafe_allow_html=False)
    col_weather, col_risk = st.columns(2)
    
    with col_weather:
        if st.session_state.persisted_weather_update:
            last_weather = st.session_state.persisted_weather_update.strftime('%Y-%m-%d %H:%M:%S')
            st.markdown(f"<small>🌦️ Weather: **{last_weather}**</small>", unsafe_allow_html=True)
        else:
            st.markdown("<small>🌦️ Weather: Not updated yet</small>", unsafe_allow_html=True)
    
    with col_risk:
        if st.session_state.persisted_risk_update:
            last_risk = st.session_state.persisted_risk_update.strftime('%Y-%m-%d %H:%M:%S')
            st.markdown(f"<small>⚠️ Risks: **{last_risk}**</small>", unsafe_allow_html=True)
        else:
            st.markdown("<small>⚠️ Risks: Not updated yet</small>", unsafe_allow_html=True)
    
    st.caption("💡 **Update Weather:** Fetches latest weather data from OpenWeatherMap API. **Update Risks:** Regenerates synthetic risk scenarios.")


def update_weather_data():
    """
    Update weather data by fetching from OpenWeatherMap API or generating synthetic data.
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        import requests
        from datetime import datetime
        
        # Load current shipments to get locations
        shipments_path = "data/synthetic/shipments.csv"
        if not os.path.exists(shipments_path):
            return False, "❌ Shipments file not found. Cannot update weather."
        
        shipments_df = pd.read_csv(shipments_path)
        
        # OpenWeatherMap API configuration
        API_KEY = os.environ.get('OPENWEATHERMAP_API_KEY', '')
        BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
        
        weather_data = []
        weather_id = 1
        
        # Collect unique locations from shipments
        locations = set()
        
        for _, shipment in shipments_df.iterrows():
            # Add source location
            locations.add((
                shipment['Source'],
                shipment['Source_Lat'],
                shipment['Source_Long'],
                shipment['ShipmentID'],
                'Source'
            ))
            
            # Add destination location
            locations.add((
                shipment['Destination'],
                shipment['Dest_Lat'],
                shipment['Dest_Long'],
                shipment['ShipmentID'],
                'Destination'
            ))
            
            # Add current position if in-transit
            if shipment['Status'] == 'In-Transit':
                locations.add((
                    f"In-Transit Position",
                    shipment['Current_Lat'],
                    shipment['Current_Long'],
                    shipment['ShipmentID'],
                    'Current'
                ))
        
        # If API key is available, fetch real weather data
        if API_KEY:
            for location_name, lat, lon, shipment_id, location_type in locations:
                try:
                    params = {
                        'lat': lat,
                        'lon': lon,
                        'appid': API_KEY,
                        'units': 'metric'
                    }
                    
                    response = requests.get(BASE_URL, params=params, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        weather_data.append({
                            'WeatherID': f"WX-{weather_id:04d}",
                            'ShipmentID': shipment_id,
                            'LocationType': location_type,
                            'LocationName': location_name,
                            'Lat': lat,
                            'Long': lon,
                            'Temperature_C': data['main']['temp'],
                            'Feels_Like_C': data['main']['feels_like'],
                            'Humidity_Pct': data['main']['humidity'],
                            'Pressure_hPa': data['main']['pressure'],
                            'Wind_Speed_ms': data['wind']['speed'],
                            'Wind_Direction_Deg': data['wind'].get('deg', 0),
                            'Visibility_m': data.get('visibility', 10000),
                            'Cloudiness_Pct': data['clouds']['all'],
                            'Weather_Condition': data['weather'][0]['main'],
                            'Weather_Description': data['weather'][0]['description'],
                            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                        
                        weather_id += 1
                        
                except Exception as e:
                    continue  # Skip failed API calls
        
        # If no API key or API calls failed, generate synthetic weather data
        if not weather_data:
            # Generate synthetic weather
            for location_name, lat, lon, shipment_id, location_type in locations:
                # Temperature varies by latitude
                abs_lat = abs(lat)
                if abs_lat < 23.5:  # Tropical
                    temp_base = np.random.uniform(25, 35)
                    conditions = ['Clear', 'Clouds', 'Rain', 'Thunderstorm']
                    condition_probs = [0.4, 0.3, 0.2, 0.1]
                elif abs_lat < 45:  # Subtropical/Temperate
                    temp_base = np.random.uniform(10, 25)
                    conditions = ['Clear', 'Clouds', 'Rain', 'Drizzle']
                    condition_probs = [0.3, 0.4, 0.2, 0.1]
                else:  # Cold regions
                    temp_base = np.random.uniform(-5, 15)
                    conditions = ['Clear', 'Clouds', 'Snow', 'Rain']
                    condition_probs = [0.3, 0.4, 0.2, 0.1]
                
                condition = np.random.choice(conditions, p=condition_probs)
                
                descriptions = {
                    'Clear': 'clear sky',
                    'Clouds': np.random.choice(['few clouds', 'scattered clouds', 'broken clouds']),
                    'Rain': np.random.choice(['light rain', 'moderate rain', 'heavy rain']),
                    'Drizzle': 'light drizzle',
                    'Thunderstorm': 'thunderstorm with rain',
                    'Snow': np.random.choice(['light snow', 'snow'])
                }
                
                weather_data.append({
                    'WeatherID': f"WX-{weather_id:04d}",
                    'ShipmentID': shipment_id,
                    'LocationType': location_type,
                    'LocationName': location_name,
                    'Lat': lat,
                    'Long': lon,
                    'Temperature_C': round(temp_base + np.random.uniform(-3, 3), 1),
                    'Feels_Like_C': round(temp_base + np.random.uniform(-5, 2), 1),
                    'Humidity_Pct': int(np.random.uniform(40, 90)),
                    'Pressure_hPa': int(np.random.uniform(990, 1025)),
                    'Wind_Speed_ms': round(np.random.uniform(0, 15), 1),
                    'Wind_Direction_Deg': int(np.random.uniform(0, 360)),
                    'Visibility_m': int(np.random.uniform(5000, 10000)),
                    'Cloudiness_Pct': int(np.random.uniform(0, 100)),
                    'Weather_Condition': condition,
                    'Weather_Description': descriptions[condition],
                    'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                
                weather_id += 1
        
        # Save to CSV
        weather_df = pd.DataFrame(weather_data)
        weather_path = "data/synthetic/weather.csv"
        weather_df.to_csv(weather_path, index=False)
        
        if API_KEY:
            return True, f"✓ Weather data updated successfully! ({len(weather_data)} locations from OpenWeatherMap API)"
        else:
            return True, f"✓ Weather data updated successfully! ({len(weather_data)} locations with synthetic data)"
    
    except Exception as e:
        return False, f"❌ Error updating weather data: {str(e)}"


def update_risk_data():
    """
    Regenerate synthetic risk data.
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        # Define risk types and parameters
        risk_types = [
            {
                "Type": "Earthquake",
                "Severity_Options": ["CRITICAL", "HIGH"],
                "Radius_Range": (300, 600),
                "Descriptions": [
                    "Magnitude {mag} earthquake in {region} - aftershocks expected",
                    "Seismic activity detected in {region} - {mag} magnitude",
                    "Major earthquake strikes {region} - {mag} on Richter scale"
                ],
                "Risk_Factor": "Earthquake Impact"
            },
            {
                "Type": "Port Strike",
                "Severity_Options": ["HIGH", "MEDIUM"],
                "Radius_Range": (50, 150),
                "Descriptions": [
                    "Dockworkers strike at {region} ports - indefinite duration",
                    "Labor unrest causing port delays in {region}",
                    "Port operations disrupted in {region} due to strike"
                ],
                "Risk_Factor": "Port Strike"
            },
            {
                "Type": "Civil Unrest",
                "Severity_Options": ["HIGH", "MEDIUM"],
                "Radius_Range": (200, 400),
                "Descriptions": [
                    "Political protests and civil unrest in {region}",
                    "Mass demonstrations blocking logistics corridors in {region}",
                    "Civil unrest affecting transportation networks in {region}"
                ],
                "Risk_Factor": "Civil Unrest"
            },
            {
                "Type": "Tsunami",
                "Severity_Options": ["CRITICAL"],
                "Radius_Range": (500, 1000),
                "Descriptions": [
                    "Tsunami warning in effect for {region} coastal regions",
                    "Major tsunami threat to {region} coastline",
                    "Coastal evacuation ordered in {region} due to tsunami risk"
                ],
                "Risk_Factor": "Tsunami Warning"
            },
            {
                "Type": "Cyclone",
                "Severity_Options": ["CRITICAL", "HIGH"],
                "Radius_Range": (400, 800),
                "Descriptions": [
                    "Category {cat} cyclone approaching {region}",
                    "Tropical cyclone warning for {region} shipping lanes",
                    "Severe cyclone affecting {region} maritime operations"
                ],
                "Risk_Factor": "Cyclone"
            },
            {
                "Type": "Volcanic Eruption",
                "Severity_Options": ["CRITICAL", "HIGH"],
                "Radius_Range": (400, 700),
                "Descriptions": [
                    "Volcanic eruption causing flight disruptions in {region}",
                    "Major volcanic activity in {region} affecting air transport",
                    "Volcanic ash cloud impacting {region} aviation"
                ],
                "Risk_Factor": "Volcanic Activity"
            },
            {
                "Type": "Severe Storm",
                "Severity_Options": ["HIGH", "MEDIUM"],
                "Radius_Range": (200, 500),
                "Descriptions": [
                    "Severe storm system affecting {region} shipping routes",
                    "Major storm disrupting logistics operations in {region}",
                    "Adverse weather conditions in {region} causing delays"
                ],
                "Risk_Factor": "Severe Weather"
            },
            {
                "Type": "Pandemic Restriction",
                "Severity_Options": ["MEDIUM"],
                "Radius_Range": (100, 300),
                "Descriptions": [
                    "Health restrictions impacting border crossings in {region}",
                    "Quarantine measures affecting cargo operations in {region}",
                    "Pandemic protocols causing delays in {region}"
                ],
                "Risk_Factor": "Health Restrictions"
            }
        ]
        
        # Major regions with coordinates (shipping hubs)
        regions = [
            {"name": "Pacific Ring of Fire", "lat": 35.6762, "long": 139.6503},
            {"name": "European ports", "lat": 53.5511, "long": 9.9937},
            {"name": "Middle East", "lat": 25.2048, "long": 55.2708},
            {"name": "Southeast Asia", "lat": 1.3521, "long": 103.8198},
            {"name": "US West Coast", "lat": 33.9416, "long": -118.4085},
            {"name": "Indian Ocean", "lat": -8.3405, "long": 115.0920},
            {"name": "South America", "lat": -23.5505, "long": -46.6333},
            {"name": "Gulf of Bengal", "lat": 21.0278, "long": 88.3400},
            {"name": "Mediterranean", "lat": 36.8969, "long": 10.1892},
            {"name": "South China Sea", "lat": 12.0, "long": 113.0},
            {"name": "Caribbean", "lat": 18.0, "long": -76.8},
            {"name": "North Atlantic", "lat": 40.0, "long": -30.0}
        ]
        
        # Generate 6-10 random risks
        num_risks = np.random.randint(6, 11)
        risks_data = []
        
        selected_indices = np.random.choice(len(regions), size=min(num_risks, len(regions)), replace=False)
        
        for i, region_idx in enumerate(selected_indices, 1):
            risk_type = np.random.choice(risk_types)
            region = regions[region_idx]
            severity = np.random.choice(risk_type["Severity_Options"])
            radius = np.random.randint(*risk_type["Radius_Range"])
            
            # Generate description with substitutions
            description_template = np.random.choice(risk_type["Descriptions"])
            description = description_template.replace("{region}", region["name"])
            
            if "{mag}" in description:
                mag = round(np.random.uniform(6.0, 8.5), 1)
                description = description.replace("{mag}", str(mag))
            
            if "{cat}" in description:
                cat = np.random.randint(3, 6)
                description = description.replace("{cat}", str(cat))
            
            risks_data.append({
                "RiskID": f"RISK-{i:03d}",
                "Type": risk_type["Type"],
                "Description": description,
                "Severity": severity,
                "Lat": region["lat"] + np.random.uniform(-2, 2),  # Add some variation
                "Long": region["long"] + np.random.uniform(-2, 2),
                "Radius_km": radius,
                "Risk_Factor": risk_type["Risk_Factor"]
            })
        
        # Save to CSV
        risks_df = pd.DataFrame(risks_data)
        risks_path = "data/synthetic/risks.csv"
        risks_df.to_csv(risks_path, index=False)
        
        return True, f"✓ Risk data updated successfully! ({len(risks_data)} new risk zones generated)"
    
    except Exception as e:
        return False, f"❌ Error updating risk data: {str(e)}"


def render_ai_copilot(shipments_df, risks_df):
    """Render the AI Copilot chat interface powered by Multi-Agent System."""
    
    st.subheader("🤖 AI Copilot - Intelligent Logistics Assistant")
    st.markdown("Ask questions about shipments, policies, procedures, or request email drafts.")
    st.divider()
    
    # Chat input at the top
    if prompt := st.chat_input("Ask about any shipment or policy..."):
        # Add to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Query Multi-Agent System
        with st.spinner("🤖 AI Agents analyzing your query..."):
            try:
                # Use the new multi-agent system
                response = run_agent(prompt)
                
                # Email draft feature - append to agent response if user asks for email
                if "email" in prompt.lower():
                    response += "\n\n**📧 DRAFT EMAIL GENERATED:**\n\n"
                    response += "```\n"
                    response += "Subject: Update on Shipment Status\n\n"
                    response += "Dear Valued Customer,\n\n"
                    response += "We regret to inform you that your shipment has experienced a delay due to unforeseen circumstances. "
                    response += "Our team is actively working to minimize the impact and expedite delivery.\n\n"
                    response += "We will keep you updated on the progress and appreciate your patience.\n\n"
                    response += "Best regards,\n"
                    response += "Logistics Operations Team\n"
                    response += "```\n"
                
                # Add to history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"❌ Error with AI Agent: {str(e)}"
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Display chat history - newest conversation pairs first, but Q then A within each pair
    st.markdown("### 💬 Conversation History")
    st.caption("Most recent conversations appear first")
    st.divider()
    
    # Group messages into Q&A pairs and display in reverse order
    messages = st.session_state.messages
    
    # Display pairs from newest to oldest
    i = len(messages) - 1
    while i >= 0:
        # Check if this is an assistant message (response)
        if i > 0 and messages[i]["role"] == "assistant" and messages[i-1]["role"] == "user":
            # Display user question first
            with st.chat_message("user"):
                st.markdown(messages[i-1]["content"])
            # Then display assistant response
            with st.chat_message("assistant"):
                st.markdown(messages[i]["content"])
            i -= 2  # Skip both messages in the pair
        else:
            # Handle orphaned messages
            with st.chat_message(messages[i]["role"]):
                st.markdown(messages[i]["content"])
            i -= 1
    
    # Clear chat button
    st.divider()
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("🗑️ Clear Chat", width="stretch"):
            st.session_state.messages = []
            st.rerun()
    
    with col2:
        st.metric("Messages", len(st.session_state.messages))


def render_simulations_tab(shipments_df, risks_df):
    """Render the Simulations tab with time control and event tracking."""
    
    st.subheader("⏰ Simulation Engine - Digital Twin Time Control")
    st.markdown("Advance time to simulate shipment progression, risk events, and Chaos Monkey disruptions.")
    st.divider()
    
    # Create layout with two columns
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # ===================================================================
        # SIMULATION CONTROLS
        # ===================================================================
        st.markdown("### 🎮 Simulation Controls")
        
        with st.container(border=True):
            # Calculate days advanced
            initial_date = datetime.now()
            days_advanced = (st.session_state.simulation_date - initial_date).days
            
            # Display current simulation date prominently
            st.markdown(f"### Simulated Date")
            st.markdown(f"## {st.session_state.simulation_date.strftime('%b %d, %Y')}")
            
            if days_advanced > 0:
                st.success(f"↑ **{days_advanced} Day{'s' if days_advanced != 1 else ''} Advanced**")
            else:
                st.info("⏱️ **Current Time** - No simulation yet")
            
            st.divider()
            
            # Advance time button - large and prominent
            if st.button(
                "⏩ Advance Time (24 Hours)", 
                type="primary", 
                width='stretch',
                help="Move simulation forward by 1 day"
            ):
                # Run simulation
                with st.spinner("⏳ Simulating 24 hours..."):
                    updated_df, log_entry = advance_time_simulation(shipments_df, risks_df)
                    
                    # Update session state
                    st.session_state.shipments_data = updated_df
                    st.session_state.simulation_log.append(log_entry)
                    
                    # Show success message
                    st.success(f"✅ Simulation advanced to {st.session_state.simulation_date.strftime('%b %d, %Y')}")
                    
                    # Trigger rerun to refresh everything
                    st.rerun()
            
            # Reset simulation button
            col_reset1, col_reset2 = st.columns(2)
            with col_reset1:
                if st.button("🔄 Reset Simulation", width='stretch', help="Reset to current date"):
                    st.session_state.simulation_date = datetime.now()
                    st.session_state.simulation_log = []
                    st.session_state.shipments_data = None
                    st.rerun()
            
            with col_reset2:
                if st.button("⏭️ Skip +7 Days", width='stretch', help="Fast forward 7 days"):
                    for _ in range(7):
                        updated_df, log_entry = advance_time_simulation(
                            st.session_state.shipments_data if st.session_state.shipments_data is not None else shipments_df,
                            risks_df
                        )
                        st.session_state.shipments_data = updated_df
                        st.session_state.simulation_log.append(log_entry)
                    st.success(f"⏩ Fast-forwarded 7 days to {st.session_state.simulation_date.strftime('%b %d, %Y')}")
                    st.rerun()
    
    with col2:
        # ===================================================================
        # SIMULATION STATISTICS
        # ===================================================================
        st.markdown("### 📊 Simulation Stats")
        
        with st.container(border=True):
            st.metric("Days Simulated", days_advanced)
            st.metric("Total Events", len(st.session_state.simulation_log))
            
            # Count chaos monkey events
            chaos_events = 0
            for log in st.session_state.simulation_log:
                for event in log['events']:
                    if '🔴 Chaos Monkey' in event:
                        chaos_events += 1
            
            st.metric("Chaos Events", chaos_events)
            
            # Shipment status distribution
            if st.session_state.shipments_data is not None:
                current_df = st.session_state.shipments_data
            else:
                current_df = shipments_df
            
            delayed = len(current_df[current_df['Status'] == 'Delayed'])
            in_transit = len(current_df[current_df['Status'] == 'In-Transit'])
            delivered = len(current_df[current_df['Status'] == 'Delivered'])
            
            st.divider()
            st.markdown("**Current Shipment Status:**")
            st.metric("🚨 Delayed", delayed)
            st.metric("🚢 In Transit", in_transit)
            st.metric("✅ Delivered", delivered)
    
    st.divider()
    
    # ===================================================================
    # EVENT LOG SECTION
    # ===================================================================
    st.markdown("### ⚠️ Simulation Event Log")
    
    if len(st.session_state.simulation_log) > 0:
        # Display event timeline
        with st.container(border=True):
            # Show most recent events first
            for log in reversed(st.session_state.simulation_log[-20:]):  # Show last 20 events
                timestamp = log['timestamp'].strftime('%b %d, %Y %H:%M')
                
                with st.expander(f"📅 {timestamp} ({len(log['events'])} events)", expanded=False):
                    for event in log['events']:
                        if '🔴 Chaos Monkey' in event:
                            st.error(event)
                        elif 'delivered' in event.lower():
                            st.success(event)
                        elif 'delayed' in event.lower() or 'risk' in event.lower():
                            st.warning(event)
                        else:
                            st.info(event)
    else:
        st.info("📭 No simulation events yet. Click '⏩ Advance Time' to start simulating shipment movements and risk events.")
    
    st.divider()
    
    # ===================================================================
    # RISK EVENTS SUMMARY
    # ===================================================================
    if len(st.session_state.simulation_log) > 0:
        st.markdown("### 🎯 Recent Risk Events Summary")
        
        # Extract chaos monkey events
        risk_events = []
        for log in reversed(st.session_state.simulation_log[-10:]):
            for event in log['events']:
                if '🔴 Chaos Monkey' in event:
                    if '(' in event and ')' in event:
                        ships = event.split('(')[1].split(')')[0]
                        timestamp = log['timestamp'].strftime('%b %d, %H:%M')
                        risk_events.append((timestamp, ships, event))
        
        if risk_events:
            st.markdown("**Unexpected Situations Detected:**")
            
            # Show in a nice table format
            for timestamp, ships, full_event in risk_events[:10]:  # Show last 10
                ship_ids = ships.split(', ')
                for ship_id in ship_ids:
                    # Get current shipment info
                    current_df = st.session_state.shipments_data if st.session_state.shipments_data is not None else shipments_df
                    ship_info = current_df[current_df['ShipmentID'] == ship_id]
                    
                    if not ship_info.empty:
                        risk_factor = ship_info.iloc[0]['Risk_Factor_Log']
                        status = ship_info.iloc[0]['Status']
                        
                        if risk_factor != "None":
                            col_time, col_ship, col_risk, col_status = st.columns([1, 2, 2, 1])
                            
                            with col_time:
                                st.markdown(f"🕐 **{timestamp}**")
                            with col_ship:
                                st.markdown(f"`{ship_id}`")
                            with col_risk:
                                st.markdown(f"⚠️ {risk_factor}")
                            with col_status:
                                if status == 'Delayed':
                                    st.markdown("🔴 Delayed")
                                elif status == 'Rerouted':
                                    st.markdown("🟡 Rerouted")
                                else:
                                    st.markdown(f"🟢 {status}")
                            
                            st.divider()
        else:
            st.success("✅ No risk events detected yet in simulation.")


def render_analytics_tab(shipments_df, risks_df):
    """Render the Analytics tab with executive KPIs and visualizations."""
    
    st.subheader("📊 Executive Analytics Dashboard")
    st.markdown("Key performance indicators and insights for logistics operations.")
    st.divider()
    
    # Use simulation data if available, otherwise use base data
    if st.session_state.shipments_data is not None:
        df = st.session_state.shipments_data
    else:
        df = shipments_df.copy()
    
    # ===================================================================
    # ROW 1: KPI CARDS (METRICS)
    # ===================================================================
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # On-Time Performance
        total_shipments = len(df)
        on_time_shipments = len(df[df['Status'] != 'Delayed'])
        on_time_pct = (on_time_shipments / total_shipments * 100) if total_shipments > 0 else 0
        
        st.metric(
            label="🎯 On-Time Performance",
            value=f"{on_time_pct:.1f}%",
            delta=f"{on_time_shipments}/{total_shipments} shipments"
        )
    
    with col2:
        # Active Risks
        risk_shipments = len(df[df['Risk_Factor_Log'] != 'None'])
        
        st.metric(
            label="⚠️ Active Risks",
            value=risk_shipments,
            delta=f"{len(risks_df)} risk zones" if not risks_df.empty else "0 risk zones"
        )
    
    with col3:
        # Total Quotes Generated
        quotes_count = st.session_state.get('quotes_generated', 42)
        
        st.metric(
            label="💰 Quotes Generated",
            value=quotes_count,
            delta="AI-powered pricing"
        )
    
    with col4:
        # Carbon Saved (from reroutes)
        # Check for any status containing 'Rerouted'
        rerouted_count = len(df[df['Status'].str.contains('Rerouted', case=False, na=False)])
        carbon_saved = rerouted_count * 0.5  # Assume 0.5 tons saved per reroute
        
        st.metric(
            label="🌱 Carbon Saved",
            value=f"{carbon_saved:.1f} Tons",
            delta=f"{rerouted_count} green reroutes"
        )
    
    st.divider()
    
    # ===================================================================
    # ROW 2: CHARTS (Plotly Visualizations)
    # ===================================================================
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown("### 📦 Shipment Status Breakdown")
        
        # Donut chart for status distribution
        status_counts = df['Status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        
        # Color mapping for status
        color_map = {
            'In-Transit': '#3498db',
            'Delayed': '#e74c3c',
            'Rerouted': '#f39c12',
            'Rerouted (Expedited)': '#f39c12',
            'Rerouted (Green)': '#27ae60',
            'Delivered': '#2ecc71'
        }
        
        fig_status = px.pie(
            status_counts,
            values='Count',
            names='Status',
            hole=0.4,
            color='Status',
            color_discrete_map=color_map
        )
        
        fig_status.update_traces(textposition='inside', textinfo='percent+label')
        fig_status.update_layout(
            showlegend=True,
            height=400,
            margin=dict(t=20, b=20, l=20, r=20)
        )
        
        st.plotly_chart(fig_status, width='stretch')
    
    with col_chart2:
        st.markdown("### 🌍 CO2 Emissions by Transport Mode")
        
        if 'CO2_Emissions_Kg' in df.columns and 'Transport_Mode' in df.columns:
            # Bar chart for CO2 emissions
            co2_by_mode = df.groupby('Transport_Mode')['CO2_Emissions_Kg'].sum().reset_index()
            co2_by_mode.columns = ['Transport Mode', 'CO2 Emissions (kg)']
            co2_by_mode = co2_by_mode.sort_values('CO2 Emissions (kg)', ascending=False)
            
            # Convert to tons for better readability
            co2_by_mode['CO2 Emissions (tons)'] = co2_by_mode['CO2 Emissions (kg)'] / 1000
            
            fig_co2 = px.bar(
                co2_by_mode,
                x='Transport Mode',
                y='CO2 Emissions (tons)',
                color='Transport Mode',
                color_discrete_map={
                    'Sea': '#3498db',
                    'Air': '#e74c3c',
                    'Road': '#f39c12'
                },
                text='CO2 Emissions (tons)'
            )
            
            fig_co2.update_traces(texttemplate='%{text:.1f}t', textposition='outside')
            fig_co2.update_layout(
                showlegend=False,
                height=400,
                yaxis_title="CO2 Emissions (tons)",
                xaxis_title="Transport Mode",
                margin=dict(t=20, b=20, l=20, r=20)
            )
            
            st.plotly_chart(fig_co2, width='stretch')
        else:
            st.info("CO2 emissions data not available in current dataset.")
    
    st.divider()
    
    # ===================================================================
    # ROW 3: REVENUE CAPTURE DASHBOARD (CXO METRICS)
    # ===================================================================
    
    st.markdown("### 💵 Revenue Capture: Dynamic vs. Standard Tariffs")
    st.markdown("_CXO Dashboard: Demonstrating AI-driven revenue optimization (5–15% uplift)_")
    
    # Calculate revenue metrics based on shipments and dynamic pricing
    try:
        # Load rates data to get base prices
        rates_path = os.path.join('data', 'synthetic', 'rates.csv')
        if os.path.exists(rates_path):
            rates_df = pd.read_csv(rates_path)
            
            # Create revenue analysis for selected shipments (simulate rerouted ones)
            # Use top 10 shipments by weight as "rerouted" candidates
            df_analysis = df.nlargest(10, 'Weight_Kg').copy()
            
            # Calculate standard tariff revenue (base rate * weight)
            df_analysis['Ton_KM'] = df_analysis['Weight_Kg'] / 1000
            
            # Estimate average base rates by mode
            avg_rates = {
                'Air': 4.5,      # $/kg
                'Sea': 0.5,      # $/kg
                'Road': 1.2      # $/kg
            }
            
            # Assign base rates
            df_analysis['Base_Rate'] = df_analysis['Transport_Mode'].map(avg_rates).fillna(1.5)
            df_analysis['Standard_Revenue'] = df_analysis['Base_Rate'] * df_analysis['Weight_Kg']
            
            # Calculate dynamic pricing revenue with 5-15% uplift
            # Use different uplift percentages based on urgency/priority
            uplift_factors = np.random.uniform(1.05, 1.15, len(df_analysis))
            df_analysis['Dynamic_Revenue'] = df_analysis['Standard_Revenue'] * uplift_factors
            df_analysis['Revenue_Uplift_Pct'] = ((df_analysis['Dynamic_Revenue'] - df_analysis['Standard_Revenue']) / df_analysis['Standard_Revenue'] * 100)
            
            # Aggregate for visualization
            revenue_data = pd.DataFrame({
                'Shipment': [f"SHP-{i+1}" for i in range(len(df_analysis))],
                'Transport_Mode': df_analysis['Transport_Mode'].values,
                'Standard_Tariff': df_analysis['Standard_Revenue'].values,
                'Dynamic_Pricing': df_analysis['Dynamic_Revenue'].values,
                'Uplift_%': df_analysis['Revenue_Uplift_Pct'].values,
                'Ton_KM': df_analysis['Ton_KM'].values
            })
            
            # Create grouped bar chart
            fig_revenue = go.Figure(data=[
                go.Bar(
                    x=revenue_data['Shipment'],
                    y=revenue_data['Standard_Tariff'],
                    name='Standard Tariff',
                    marker_color='#95a5a6',
                    text=revenue_data['Standard_Tariff'].round(2),
                    textposition='outside',
                    hovertemplate='<b>%{x}</b><br>Standard: $%{y:.2f}<extra></extra>'
                ),
                go.Bar(
                    x=revenue_data['Shipment'],
                    y=revenue_data['Dynamic_Pricing'],
                    name='Dynamic Pricing',
                    marker_color='#27ae60',
                    text=revenue_data['Dynamic_Pricing'].round(2),
                    textposition='outside',
                    hovertemplate='<b>%{x}</b><br>Dynamic: $%{y:.2f}<extra></extra>'
                )
            ])
            
            # Calculate totals for summary
            total_standard = revenue_data['Standard_Tariff'].sum()
            total_dynamic = revenue_data['Dynamic_Pricing'].sum()
            total_uplift = total_dynamic - total_standard
            avg_uplift_pct = revenue_data['Uplift_%'].mean()
            
            fig_revenue.update_layout(
                title=f"Revenue Capture Analysis: +${total_uplift:,.2f} ({avg_uplift_pct:.1f}% uplift) on {len(revenue_data)} shipments",
                xaxis_title="Shipment ID",
                yaxis_title="Revenue ($)",
                barmode='group',
                height=450,
                hovermode='x unified',
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                plot_bgcolor='rgba(240,240,240,0.5)',
                margin=dict(t=80, b=20, l=20, r=20)
            )
            
            st.plotly_chart(fig_revenue, use_container_width=True)
            
            # Summary metrics below chart
            col_rev1, col_rev2, col_rev3, col_rev4 = st.columns(4)
            
            with col_rev1:
                st.metric(
                    label="Standard Revenue (10 shipments)",
                    value=f"${total_standard:,.2f}",
                    delta="Baseline"
                )
            
            with col_rev2:
                st.metric(
                    label="Dynamic Revenue",
                    value=f"${total_dynamic:,.2f}",
                    delta=f"+${total_uplift:,.2f}"
                )
            
            with col_rev3:
                st.metric(
                    label="Revenue Uplift %",
                    value=f"{avg_uplift_pct:.1f}%",
                    delta="Per shipment"
                )
            
            with col_rev4:
                ann_uplift = total_uplift * 50  # Annualized projection
                st.metric(
                    label="Annual Uplift Projection",
                    value=f"${ann_uplift:,.0f}",
                    delta="50x scaling"
                )
        else:
            st.warning("Rates data not available for revenue analysis.")
    
    except Exception as e:
        st.error(f"Error generating revenue capture chart: {str(e)}")
    
    st.divider()
        # ===================================================================
    # ROW 3: FINANCIAL PROJECTIONS
    # ===================================================================
    
    st.markdown("### 💵 Projected Cost Savings vs. Unmanaged Risks")
    st.markdown("_Demonstrating AI-driven value through proactive risk management_")
    
    # Generate mock financial projection data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    
    # Mock data showing AI value add
    cost_with_ai = [100, 95, 92, 88, 85, 82]  # Decreasing costs with AI
    cost_without_ai = [100, 105, 112, 118, 125, 132]  # Increasing costs without AI
    
    financial_df = pd.DataFrame({
        'Month': months,
        'With AI Management': cost_with_ai,
        'Without AI (Projected)': cost_without_ai
    })
    
    fig_financial = go.Figure()
    
    # Add traces for both scenarios
    fig_financial.add_trace(go.Scatter(
        x=financial_df['Month'],
        y=financial_df['With AI Management'],
        mode='lines+markers',
        name='With AI Management',
        line=dict(color='#2ecc71', width=3),
        marker=dict(size=10)
    ))
    
    fig_financial.add_trace(go.Scatter(
        x=financial_df['Month'],
        y=financial_df['Without AI (Projected)'],
        mode='lines+markers',
        name='Without AI (Projected)',
        line=dict(color='#e74c3c', width=3, dash='dash'),
        marker=dict(size=10)
    ))
    
    # Calculate and show savings
    final_savings = cost_without_ai[-1] - cost_with_ai[-1]
    
    fig_financial.update_layout(
        title=f"Cumulative Savings: ${final_savings}K (38% reduction)",
        xaxis_title="Month",
        yaxis_title="Operational Cost Index",
        height=400,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig_financial, width='stretch')
    
    # Additional insights
    st.divider()
    
    col_insight1, col_insight2, col_insight3 = st.columns(3)
    
    with col_insight1:
        st.markdown("#### 🎯 Key Insights")
        st.markdown("""
        - **38% cost reduction** achieved through AI-driven decision making
        - Proactive risk mitigation prevents escalating costs
        - Real-time rerouting optimizes delivery times
        """)
    
    with col_insight2:
        st.markdown("#### 🌱 Sustainability Impact")
        total_co2 = df['CO2_Emissions_Kg'].sum() / 1000 if 'CO2_Emissions_Kg' in df.columns else 0
        st.markdown(f"""
        - Total CO2 tracked: **{total_co2:.1f} tons**
        - Green reroutes saved: **{carbon_saved:.1f} tons**
        - Reduction achieved: **{(carbon_saved/total_co2*100) if total_co2 > 0 else 0:.1f}%**
        """)
    
    with col_insight3:
        st.markdown("#### 📈 Operational Excellence")
        delayed_pct = (len(df[df['Status'] == 'Delayed']) / len(df) * 100) if len(df) > 0 else 0
        st.markdown(f"""
        - On-time delivery: **{on_time_pct:.1f}%**
        - Delayed shipments: **{delayed_pct:.1f}%**
        - Active monitoring: **{len(df)} shipments**
        """)


if __name__ == "__main__":
    main()
