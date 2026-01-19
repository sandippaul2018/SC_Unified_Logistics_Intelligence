"""
Logistics Neural Center - Synthetic Data Generator (Time-Based Simulation + Green Logistics)
============================================================================================
Author: Sandip Paul
Date: December 22, 2025

Generates realistic logistics data with:
- High volume: 500 shipments, 750 orders
- Time-based simulation with Start_Date, ETA_Original, ETA_Current
- Geospatial accuracy (real lat/lon routes with interpolation)
- Titanium Consumer Goods VIP customer scenario
- Active risk zones with forced proximity detection
- Delayed shipments near risk zones with ETA adjustments
- Risk Factor Log for tracking delay reasons
- GREEN LOGISTICS: Transport_Mode, Weight_Kg, CO2_Emissions_Kg
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import os
import math

# Initialize Faker for generating realistic data
fake = Faker()
Faker.seed(42)  # For reproducibility
np.random.seed(42)

# Ensure output directory exists
OUTPUT_DIR = "data/synthetic"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configuration
NUM_SHIPMENTS = 500
NUM_ORDERS = 750
NUM_TITANIUM_SHIPMENTS = 25  # VIP customer
NUM_RISK_AFFECTED_SHIPMENTS = 15
VIP_CUSTOMER_NAME = "Titanium Consumer Goods"

# GREEN LOGISTICS Configuration
TRANSPORT_MODES = ["Sea", "Air", "Road"]
TRANSPORT_MODE_PROBABILITIES = [0.7, 0.2, 0.1]  # Sea: 70%, Air: 20%, Road: 10%

# CO2 Emission Factors (kg per ton-km)
EMISSION_FACTORS = {
    "Air": 0.50,
    "Road": 0.06,
    "Sea": 0.01
}

# Weight range (kg)
WEIGHT_MIN_KG = 1000
WEIGHT_MAX_KG = 25000


# ===================================================================
# SECTION 1: DEFINE MAJOR LOGISTICS ROUTES (REAL COORDINATES)
# ===================================================================

# Intercontinental routes (Sea/Air only)
INTERCONTINENTAL_ROUTES = {
    "Shanghai-LA": {
        "source": "Shanghai, China",
        "destination": "Los Angeles, USA",
        "source_lat": 31.2304,
        "source_lon": 121.4737,
        "dest_lat": 33.9416,
        "dest_lon": -118.4085,
        "mode": "ship"
    },
    "Mumbai-London": {
        "source": "Mumbai, India",
        "destination": "London, UK",
        "source_lat": 19.0760,
        "source_lon": 72.8777,
        "dest_lat": 51.5074,
        "dest_lon": -0.1278,
        "mode": "ship"
    },
    "NY-Rotterdam": {
        "source": "New York, USA",
        "destination": "Rotterdam, Netherlands",
        "source_lat": 40.7128,
        "source_lon": -74.0060,
        "dest_lat": 51.9225,
        "dest_lon": 4.47917,
        "mode": "ship"
    },
    "Singapore-Hamburg": {
        "source": "Singapore",
        "destination": "Hamburg, Germany",
        "source_lat": 1.3521,
        "source_lon": 103.8198,
        "dest_lat": 53.5511,
        "dest_lon": 9.9937,
        "mode": "ship"
    },
    "Dubai-Rotterdam": {
        "source": "Dubai, UAE",
        "destination": "Rotterdam, Netherlands",
        "source_lat": 25.2048,
        "source_lon": 55.2708,
        "dest_lat": 51.9225,
        "dest_lon": 4.47917,
        "mode": "ship"
    }
}

# Same-continent routes (can use Road)
REGIONAL_ROUTES = {
    "London-Paris": {
        "source": "London, UK",
        "destination": "Paris, France",
        "source_lat": 51.5074,
        "source_lon": -0.1278,
        "dest_lat": 48.8566,
        "dest_lon": 2.3522,
        "mode": "road"
    },
    "Hamburg-Amsterdam": {
        "source": "Hamburg, Germany",
        "destination": "Amsterdam, Netherlands",
        "source_lat": 53.5511,
        "source_lon": 9.9937,
        "dest_lat": 52.3676,
        "dest_lon": 4.9041,
        "mode": "road"
    },
    "LA-Seattle": {
        "source": "Los Angeles, USA",
        "destination": "Seattle, USA",
        "source_lat": 33.9416,
        "source_lon": -118.4085,
        "dest_lat": 47.6062,
        "dest_lon": -122.3321,
        "mode": "road"
    },
    "Shanghai-Beijing": {
        "source": "Shanghai, China",
        "destination": "Beijing, China",
        "source_lat": 31.2304,
        "source_lon": 121.4737,
        "dest_lat": 39.9042,
        "dest_lon": 116.4074,
        "mode": "road"
    },
    "Mumbai-Delhi": {
        "source": "Mumbai, India",
        "destination": "Delhi, India",
        "source_lat": 19.0760,
        "source_lon": 72.8777,
        "dest_lat": 28.7041,
        "dest_lon": 77.1025,
        "mode": "road"
    }
}

# Combine all routes
MAJOR_ROUTES = {**INTERCONTINENTAL_ROUTES, **REGIONAL_ROUTES}


# ===================================================================
# SECTION 2: RISK ZONES (THE CHAOS)
# ===================================================================

ACTIVE_RISKS = [
    {
        "RiskID": "RISK-001",
        "Type": "Earthquake",
        "Description": "Magnitude 7.2 earthquake in Pacific Ring of Fire - aftershocks expected",
        "Severity": "CRITICAL",
        "Lat": 35.6762,
        "Long": 139.6503,
        "Radius_km": 500,
        "Risk_Factor": "Earthquake Impact"
    },
    {
        "RiskID": "RISK-002",
        "Type": "Port Strike",
        "Description": "Dockworkers strike at European ports - indefinite duration",
        "Severity": "HIGH",
        "Lat": 53.5511,
        "Long": 9.9937,
        "Radius_km": 80,
        "Risk_Factor": "Port Strike"
    },
    {
        "RiskID": "RISK-003",
        "Type": "Civil Unrest",
        "Description": "Political protests and civil unrest in Middle East shipping hubs",
        "Severity": "HIGH",
        "Lat": 25.2048,
        "Long": 55.2708,
        "Radius_km": 300,
        "Risk_Factor": "Civil Unrest"
    },
    {
        "RiskID": "RISK-004",
        "Type": "Tsunami",
        "Description": "Tsunami warning in effect for Southeast Asian coastal regions",
        "Severity": "CRITICAL",
        "Lat": 1.3521,
        "Long": 103.8198,
        "Radius_km": 800,
        "Risk_Factor": "Tsunami Warning"
    },
    {
        "RiskID": "RISK-005",
        "Type": "Labor Strike",
        "Description": "Transportation workers strike affecting major US West Coast ports",
        "Severity": "HIGH",
        "Lat": 33.9416,
        "Long": -118.4085,
        "Radius_km": 150,
        "Risk_Factor": "Labor Strike"
    },
    {
        "RiskID": "RISK-006",
        "Type": "Volcanic Eruption",
        "Description": "Volcanic eruption causing flight disruptions in Pacific region",
        "Severity": "CRITICAL",
        "Lat": -8.3405,
        "Long": 115.0920,
        "Radius_km": 600,
        "Risk_Factor": "Volcanic Activity"
    },
    {
        "RiskID": "RISK-007",
        "Type": "Civil Demonstration",
        "Description": "Mass demonstrations blocking major logistics corridors in South America",
        "Severity": "MEDIUM",
        "Lat": -23.5505,
        "Long": -46.6333,
        "Radius_km": 200,
        "Risk_Factor": "Demonstrations"
    },
    {
        "RiskID": "RISK-008",
        "Type": "Cyclone",
        "Description": "Category 3 cyclone approaching Indian Ocean shipping lanes",
        "Severity": "CRITICAL",
        "Lat": 19.0760,
        "Long": 72.8777,
        "Radius_km": 700,
        "Risk_Factor": "Cyclone Warning"
    }
]


# ===================================================================
# HELPER FUNCTIONS
# ===================================================================

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two points on Earth using Haversine formula.
    
    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates
    
    Returns:
        float: Distance in kilometers
    """
    R = 6371  # Earth's radius in kilometers
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    # Haversine formula
    a = math.sin(delta_lat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


def interpolate_coordinates(source_lat, source_lon, dest_lat, dest_lon, progress_pct):
    """
    Calculate current position along route based on progress percentage.
    
    Args:
        source_lat, source_lon: Starting coordinates
        dest_lat, dest_lon: Destination coordinates
        progress_pct: Progress percentage (0-100)
    
    Returns:
        tuple: (current_lat, current_lon)
    """
    progress_ratio = progress_pct / 100.0
    
    current_lat = source_lat + (dest_lat - source_lat) * progress_ratio
    current_lon = source_lon + (dest_lon - source_lon) * progress_ratio
    
    return round(current_lat, 4), round(current_lon, 4)


def force_near_risk(risk_lat, risk_lon, proximity_km):
    """
    Generate coordinates near a risk zone.
    
    Args:
        risk_lat, risk_lon: Risk zone center
        proximity_km: Distance from center
    
    Returns:
        tuple: (lat, lon) near the risk zone
    """
    # Random angle and distance within proximity
    angle = np.random.uniform(0, 2 * math.pi)
    distance = np.random.uniform(proximity_km * 0.5, proximity_km)
    
    # Convert distance to degrees (approximate)
    lat_offset = (distance / 111.0) * math.cos(angle)
    lon_offset = (distance / (111.0 * math.cos(math.radians(risk_lat)))) * math.sin(angle)
    
    new_lat = risk_lat + lat_offset
    new_lon = risk_lon + lon_offset
    
    return round(new_lat, 4), round(new_lon, 4)


def is_near_risk(lat, lon, risk_lat, risk_lon, radius_km):
    """
    Check if a point is within a risk zone.
    
    Args:
        lat, lon: Point coordinates
        risk_lat, risk_lon: Risk zone center
        radius_km: Risk zone radius
    
    Returns:
        bool: True if within risk zone
    """
    distance = haversine_distance(lat, lon, risk_lat, risk_lon)
    return distance <= radius_km


def check_risk_collision(lat, lon):
    """
    Check if coordinates collide with any active risk zone.
    
    Returns:
        tuple: (is_in_risk, risk_id)
    """
    for risk in ACTIVE_RISKS:
        if is_near_risk(lat, lon, risk['Lat'], risk['Long'], risk['Radius_km']):
            return True, risk['RiskID']
    return False, None


def calculate_eta_hours(distance_km, mode):
    """
    Calculate estimated time of arrival in hours based on distance and transport mode.
    
    Args:
        distance_km: Distance in kilometers
        mode: Transport mode ('ship' or 'truck')
    
    Returns:
        float: Estimated hours for travel
    """
    # Average speeds
    speeds = {
        'ship': 30,   # 30 km/h average for cargo ships
        'truck': 50   # 50 km/h average for trucks
    }
    
    speed = speeds.get(mode, 30)
    return distance_km / speed


def generate_start_date():
    """Generate random start date within last 30 days."""
    days_ago = np.random.randint(1, 31)
    start_date = datetime.now() - timedelta(days=days_ago)
    return start_date.strftime("%Y-%m-%d %H:%M:%S")


def generate_eta_from_hours(start_date_str, hours):
    """
    Generate ETA based on start date and travel hours.
    
    Args:
        start_date_str: Start date string
        hours: Travel time in hours
    
    Returns:
        str: ETA datetime string
    """
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d %H:%M:%S")
    eta = start_date + timedelta(hours=hours)
    return eta.strftime("%Y-%m-%d %H:%M:%S")


def calculate_smart_dates(progress_pct, total_travel_hours, status):
    """
    Calculate realistic dates ensuring In-Transit shipments have future ETAs.
    
    FUTURE CONSISTENCY LOGIC:
    - Delivered: Dates in the past (completed)
    - In-Transit: ETA_Original MUST be in the future
    - Start dates calculated backward from current position
    
    Args:
        progress_pct: Current progress percentage (0-100)
        total_travel_hours: Total estimated travel time
        status: Shipment status
    
    Returns:
        tuple: (start_date_str, eta_original_str, eta_current_str)
    """
    now = datetime.now()
    
    if status == "Delivered":
        # Delivered shipments: all dates in the past
        days_ago_completed = np.random.randint(1, 15)
        completion_date = now - timedelta(days=days_ago_completed)
        
        # Work backward to calculate start
        start_date = completion_date - timedelta(hours=total_travel_hours)
        
        return (
            start_date.strftime("%Y-%m-%d %H:%M:%S"),
            completion_date.strftime("%Y-%m-%d %H:%M:%S"),
            completion_date.strftime("%Y-%m-%d %H:%M:%S")
        )
    
    else:  # In-Transit or will be set to Delayed
        # CRITICAL FIX: Ensure ETA_Original is in the FUTURE
        # Calculate remaining hours based on progress
        elapsed_hours = (progress_pct / 100.0) * total_travel_hours
        remaining_hours = total_travel_hours - elapsed_hours
        
        # Ensure ETA is at least 12 hours in the future (minimum buffer)
        min_future_hours = 12
        if remaining_hours < min_future_hours:
            remaining_hours = min_future_hours
        
        # Calculate ETA_Original (future date)
        eta_original = now + timedelta(hours=remaining_hours)
        
        # Calculate Start_Date (work backward from now using elapsed time)
        start_date = now - timedelta(hours=elapsed_hours)
        
        # ETA_Current starts same as ETA_Original (will be adjusted if Delayed)
        eta_current = eta_original
        
        return (
            start_date.strftime("%Y-%m-%d %H:%M:%S"),
            eta_original.strftime("%Y-%m-%d %H:%M:%S"),
            eta_current.strftime("%Y-%m-%d %H:%M:%S")
        )


def calculate_co2_emissions(distance_km, weight_kg, transport_mode):
    """
    Calculate CO2 emissions for a shipment using green logistics formula.
    
    Formula: Distance_Km * (Weight_Kg / 1000) * Emission_Factor
    
    Args:
        distance_km: Distance in kilometers
        weight_kg: Weight in kilograms
        transport_mode: Transport mode ('Sea', 'Road', 'Air')
    
    Returns:
        float: CO2 emissions in kilograms, rounded to 2 decimals
    """
    weight_tons = weight_kg / 1000.0
    emission_factor = EMISSION_FACTORS.get(transport_mode, 0.01)
    co2_emissions = distance_km * weight_tons * emission_factor
    
    return round(co2_emissions, 2)


# ===================================================================
# SECTION 3: GENERATE SHIPMENTS DATA (TIME-BASED SIMULATION)
# ===================================================================

def generate_shipments(num_shipments=NUM_SHIPMENTS):
    """
    Generate high-volume realistic shipment data with time-based simulation and green logistics.
    
    Features:
    - 500 shipments total
    - 25 Titanium Consumer Goods VIP shipments
    - 15 shipments forced near risk zones (status: Delayed)
    - All positions mathematically calculated along actual routes
    - Time fields: Start_Date, ETA_Original, ETA_Current
    - Risk_Factor_Log for delayed shipments
    - GREEN LOGISTICS: Transport_Mode, Weight_Kg, CO2_Emissions_Kg
    - ROUTE MIX: 90% intercontinental (Sea/Air), 10% regional (Road possible)
    """
    shipments = []
    
    # Create weighted route distribution: 90% intercontinental, 10% regional
    intercontinental_keys = list(INTERCONTINENTAL_ROUTES.keys())
    regional_keys = list(REGIONAL_ROUTES.keys())
    
    # Calculate how many shipments per route type
    num_regional = int(num_shipments * 0.15)  # 15% regional routes (to get ~10% Road after weighting)
    num_intercontinental = num_shipments - num_regional
    
    # Build route list with proper distribution
    route_keys = []
    for _ in range(num_intercontinental):
        route_keys.append(np.random.choice(intercontinental_keys))
    for _ in range(num_regional):
        route_keys.append(np.random.choice(regional_keys))
    
    # Shuffle to randomize order
    np.random.shuffle(route_keys)
    
    carriers = ["Maersk", "MSC", "CMA CGM", "COSCO", "Hapag-Lloyd", "ONE", "Yang Ming", "Evergreen"]
    
    # Track shipments for risk injection
    titanium_shipment_ids = []
    risk_affected_indices = set()
    
    # Step 1: Generate all shipments with normal distribution
    for i in range(num_shipments):
        # Determine if this is a Titanium Consumer Goods shipment
        is_titanium = i < NUM_TITANIUM_SHIPMENTS
        
        if is_titanium:
            shipment_id = f"SHP-TCG-{str(i+1).zfill(3)}"
            titanium_shipment_ids.append(shipment_id)
        else:
            shipment_id = f"SHP-{str(i+1).zfill(4)}"
        
        # Select route from pre-shuffled list
        route_key = route_keys[i]
        route = MAJOR_ROUTES[route_key]
        
        # Random progress along route (0-100%)
        progress = np.random.randint(5, 100)
        
        # Calculate current position using interpolation (CRUCIAL: ON the route line)
        current_lat, current_lon = interpolate_coordinates(
            route["source_lat"], route["source_lon"],
            route["dest_lat"], route["dest_lon"],
            progress
        )
        
        # Calculate total distance for this route
        total_distance_km = haversine_distance(
            route["source_lat"], route["source_lon"],
            route["dest_lat"], route["dest_lon"]
        )
        
        # Calculate ETA based on distance and transport mode
        total_travel_hours = calculate_eta_hours(total_distance_km, route["mode"])
        
        # Default status distribution
        if progress == 100:
            status = "Delivered"
        else:
            status = np.random.choice(
                ["In-Transit", "In-Transit", "In-Transit", "In-Transit", "Delivered"],
                p=[0.7, 0.15, 0.1, 0.04, 0.01]
            )
        
        # FUTURE CONSISTENCY FIX: Calculate dates with proper logic
        start_date, eta_original, eta_current = calculate_smart_dates(
            progress, total_travel_hours, status
        )
        
        # GREEN LOGISTICS: Generate Transport Mode based on route type
        # FIXED: Road transport for regional routes, Sea/Air for intercontinental
        route_name = route_key
        
        # Check if this is a regional (same-continent) route
        is_regional = route_name in REGIONAL_ROUTES
        
        if is_regional:
            # Regional routes: 70% Road, 20% Air, 10% Sea
            transport_mode = np.random.choice(["Road", "Air", "Sea"], p=[0.7, 0.2, 0.1])
        else:
            # Intercontinental routes: 80% Sea, 20% Air, 0% Road
            transport_mode = np.random.choice(["Sea", "Air"], p=[0.8, 0.2])
        
        weight_kg = np.random.randint(WEIGHT_MIN_KG, WEIGHT_MAX_KG + 1)
        co2_emissions_kg = calculate_co2_emissions(total_distance_km, weight_kg, transport_mode)
        
        shipments.append({
            "ShipmentID": shipment_id,
            "Carrier": np.random.choice(carriers),
            "Status": status,
            "Source": route["source"],
            "Destination": route["destination"],
            "Source_Lat": route["source_lat"],
            "Source_Long": route["source_lon"],
            "Dest_Lat": route["dest_lat"],
            "Dest_Long": route["dest_lon"],
            "Current_Lat": current_lat,
            "Current_Long": current_lon,
            "Progress_Pct": progress,
            "Start_Date": start_date,
            "ETA_Original": eta_original,
            "ETA_Current": eta_current,
            "Risk_Zone": None,
            "Risk_Factor_Log": "None",
            "Transport_Mode": transport_mode,
            "Weight_Kg": weight_kg,
            "CO2_Emissions_Kg": co2_emissions_kg
        })
    
    # Step 2: Force risk injection for specific shipments
    # Select 15 shipments to be affected by risks (including 5 Titanium)
    num_titanium_at_risk = 5
    num_regular_at_risk = NUM_RISK_AFFECTED_SHIPMENTS - num_titanium_at_risk
    
    # Get indices for Titanium and regular shipments
    titanium_indices = list(range(NUM_TITANIUM_SHIPMENTS))
    regular_indices = list(range(NUM_TITANIUM_SHIPMENTS, num_shipments))
    
    # Randomly select shipments to be affected
    selected_titanium = np.random.choice(titanium_indices, size=num_titanium_at_risk, replace=False)
    selected_regular = np.random.choice(regular_indices, size=num_regular_at_risk, replace=False)
    risk_affected_indices = set(selected_titanium.tolist() + selected_regular.tolist())
    
    # Assign each risk-affected shipment to a risk zone
    risk_assignments = []
    for idx in risk_affected_indices:
        risk = np.random.choice(ACTIVE_RISKS)
        risk_assignments.append((idx, risk))
    
    # Update shipments with risk zone proximity and time adjustments
    for idx, risk in risk_assignments:
        # Force position near this risk zone
        new_lat, new_lon = force_near_risk(risk['Lat'], risk['Long'], proximity_km=risk['Radius_km'] * 0.7)
        
        # Calculate delay hours (24-72 hours for realistic delays)
        delay_hours = np.random.randint(24, 73)
        
        # Get original ETA and add delay
        original_eta = datetime.strptime(shipments[idx]['ETA_Original'], "%Y-%m-%d %H:%M:%S")
        eta_current_delayed = original_eta + timedelta(hours=delay_hours)
        
        # Update shipment data
        shipments[idx]['Current_Lat'] = new_lat
        shipments[idx]['Current_Long'] = new_lon
        shipments[idx]['Status'] = "Delayed"
        shipments[idx]['ETA_Current'] = eta_current_delayed.strftime("%Y-%m-%d %H:%M:%S")
        shipments[idx]['Risk_Zone'] = risk['RiskID']
        shipments[idx]['Risk_Factor_Log'] = risk['Risk_Factor']
        
        # Adjust progress to reflect stuck position (typically mid-route)
        shipments[idx]['Progress_Pct'] = np.random.randint(30, 75)
    
    df = pd.DataFrame(shipments)
    
    # Ensure Risk_Factor_Log is explicitly set to "None" for non-delayed shipments
    df.loc[df['Status'] != 'Delayed', 'Risk_Factor_Log'] = "None"
    
    return df


# ===================================================================
# SECTION 4: GENERATE ORDERS DATA (HIGH VOLUME)
# ===================================================================

def generate_orders(shipments_df, target_orders=NUM_ORDERS):
    """
    Generate 750 orders linked to 500 shipments.
    Ensures Titanium Consumer Goods shipments have premium high-value orders.
    """
    orders = []
    
    titanium_products = [
        "Premium Electronic Devices (Bulk)",
        "Consumer Electronics - High End",
        "Smart Home Appliances (Commercial)",
        "Industrial IoT Sensors (10k units)",
        "Wireless Audio Equipment (5k units)",
        "Display Panels - OLED (2k units)",
        "Battery Systems - Lithium (500 units)"
    ]
    
    general_products = [
        "Electronics Components",
        "Automotive Parts",
        "Textile Materials",
        "Pharmaceutical Supplies",
        "Consumer Electronics",
        "Industrial Equipment",
        "Food & Beverages",
        "Chemical Products",
        "Machinery Parts",
        "Furniture & Fixtures",
        "Sporting Goods",
        "Medical Devices"
    ]
    
    order_id_counter = 1
    shipment_list = shipments_df.to_dict('records')
    
    # Calculate orders per shipment (avg 1.5 orders per shipment)
    orders_per_shipment = {}
    remaining_orders = target_orders
    
    for idx, shipment in enumerate(shipment_list):
        # Titanium gets 2-3 orders, regular gets 1-2 orders
        is_titanium = "TCG" in shipment["ShipmentID"]
        
        if is_titanium:
            num_orders = min(np.random.randint(2, 4), remaining_orders)
        else:
            num_orders = min(np.random.randint(1, 3), remaining_orders)
        
        orders_per_shipment[idx] = num_orders
        remaining_orders -= num_orders
        
        if remaining_orders <= 0:
            break
    
    # Distribute any remaining orders randomly
    if remaining_orders > 0:
        random_indices = np.random.choice(len(shipment_list), size=remaining_orders, replace=True)
        for idx in random_indices:
            orders_per_shipment[idx] = orders_per_shipment.get(idx, 0) + 1
    
    # Generate orders
    for idx, shipment in enumerate(shipment_list):
        shipment_id = shipment["ShipmentID"]
        is_titanium = "TCG" in shipment_id
        
        num_orders = orders_per_shipment.get(idx, 0)
        
        for _ in range(num_orders):
            if is_titanium:
                customer = VIP_CUSTOMER_NAME
                product = np.random.choice(titanium_products)
                value_usd = np.random.randint(400000, 1200000)  # Premium value
            else:
                customer = fake.company()
                product = np.random.choice(general_products)
                value_usd = np.random.randint(30000, 600000)
            
            # Order date is before start date
            start_date = datetime.strptime(shipment["Start_Date"], "%Y-%m-%d %H:%M:%S")
            order_date = start_date - timedelta(days=np.random.randint(5, 20))
            
            orders.append({
                "OrderID": f"ORD-{str(order_id_counter).zfill(5)}",
                "CustomerName": customer,
                "ShipmentID": shipment_id,
                "Product": product,
                "Value_USD": value_usd,
                "Order_Date": order_date.strftime("%Y-%m-%d")
            })
            order_id_counter += 1
    
    return pd.DataFrame(orders)


# ===================================================================
# SECTION 5: GENERATE RISKS DATA
# ===================================================================

def generate_risks():
    """Generate active risk zones."""
    return pd.DataFrame(ACTIVE_RISKS)


# ===================================================================
# SECTION 5B: GENERATE WEATHER DATA
# ===================================================================

def generate_weather_data(shipments_df):
    """
    Generate weather data for all shipment locations using OpenWeatherMap API.
    
    This function collects weather data for:
    - Source locations
    - Destination locations
    - Current positions of in-transit shipments
    
    Args:
        shipments_df: DataFrame containing shipment information
        
    Returns:
        DataFrame with weather data for each location
    """
    import requests
    
    # OpenWeatherMap API configuration
    # Note: Users can set their own API key in environment or use free tier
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
                f"In-Transit Position ({shipment['Source']} → {shipment['Destination']})",
                shipment['Current_Lat'],
                shipment['Current_Long'],
                shipment['ShipmentID'],
                'Current'
            ))
    
    # If API key is available, fetch real weather data
    if API_KEY:
        print("   📡 Fetching live weather data from OpenWeatherMap API...")
        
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
                    
                else:
                    print(f"   ⚠️  Failed to fetch weather for {location_name}: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"   ⚠️  Error fetching weather for {location_name}: {str(e)}")
    
    # If no API key or API calls failed, generate synthetic weather data
    if not weather_data:
        print("   🌤️  Generating synthetic weather data (no API key provided)...")
        
        # Weather conditions based on latitude (simplified model)
        def get_synthetic_weather(lat):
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
            
            # Weather descriptions
            descriptions = {
                'Clear': 'clear sky',
                'Clouds': np.random.choice(['few clouds', 'scattered clouds', 'broken clouds', 'overcast clouds']),
                'Rain': np.random.choice(['light rain', 'moderate rain', 'heavy rain']),
                'Drizzle': 'light drizzle',
                'Thunderstorm': 'thunderstorm with rain',
                'Snow': np.random.choice(['light snow', 'snow'])
            }
            
            return {
                'temp': round(temp_base + np.random.uniform(-3, 3), 1),
                'feels_like': round(temp_base + np.random.uniform(-5, 2), 1),
                'humidity': int(np.random.uniform(40, 90)),
                'pressure': int(np.random.uniform(990, 1025)),
                'wind_speed': round(np.random.uniform(0, 15), 1),
                'wind_deg': int(np.random.uniform(0, 360)),
                'visibility': int(np.random.uniform(5000, 10000)),
                'clouds': int(np.random.uniform(0, 100)),
                'condition': condition,
                'description': descriptions[condition]
            }
        
        for location_name, lat, lon, shipment_id, location_type in locations:
            weather = get_synthetic_weather(lat)
            
            weather_data.append({
                'WeatherID': f"WX-{weather_id:04d}",
                'ShipmentID': shipment_id,
                'LocationType': location_type,
                'LocationName': location_name,
                'Lat': lat,
                'Long': lon,
                'Temperature_C': weather['temp'],
                'Feels_Like_C': weather['feels_like'],
                'Humidity_Pct': weather['humidity'],
                'Pressure_hPa': weather['pressure'],
                'Wind_Speed_ms': weather['wind_speed'],
                'Wind_Direction_Deg': weather['wind_deg'],
                'Visibility_m': weather['visibility'],
                'Cloudiness_Pct': weather['clouds'],
                'Weather_Condition': weather['condition'],
                'Weather_Description': weather['description'],
                'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            
            weather_id += 1
    
    return pd.DataFrame(weather_data)


# ===================================================================
# SECTION 6: GENERATE RATES DATA
# ===================================================================

def generate_rates():
    """
    Generate rate management data for major logistics lanes.
    
    Returns:
        DataFrame with pricing information for different routes, modes, and carriers.
    """
    rates = []
    
    # Define carriers
    carriers = [
        "Titanium Logistics",
        "Global Freight",
        "Evergreen",
        "Maersk Line",
        "DHL Express"
    ]
    
    # Base rates per kg for each transport mode (USD)
    base_rates = {
        "Sea": {"min": 0.30, "max": 0.70},
        "Air": {"min": 3.50, "max": 5.50},
        "Road": {"min": 0.80, "max": 1.50}
    }
    
    # Average transit times by mode (days)
    transit_times = {
        "Sea": {"intercontinental": (25, 35), "regional": (5, 10)},
        "Air": {"intercontinental": (2, 4), "regional": (1, 2)},
        "Road": {"intercontinental": None, "regional": (2, 5)}  # Road only for regional
    }
    
    # Generate rates for all major routes
    for route_name, route_data in MAJOR_ROUTES.items():
        origin = route_data["source"]
        destination = route_data["destination"]
        route_type = "intercontinental" if route_name in INTERCONTINENTAL_ROUTES else "regional"
        
        # Determine which transport modes are available for this route
        available_modes = []
        if route_type == "intercontinental":
            available_modes = ["Sea", "Air"]
        else:  # regional
            available_modes = ["Sea", "Air", "Road"]
        
        # Generate rates for each available mode
        for mode in available_modes:
            # Select 2-3 carriers per mode/route combination
            num_carriers = np.random.randint(2, 4)
            selected_carriers = np.random.choice(carriers, size=num_carriers, replace=False)
            
            for carrier in selected_carriers:
                # Generate base rate with some variation
                rate_range = base_rates[mode]
                base_rate = np.random.uniform(rate_range["min"], rate_range["max"])
                base_rate = round(base_rate, 2)
                
                # Calculate transit time
                if mode == "Road" and route_type == "intercontinental":
                    continue  # Skip road for intercontinental
                
                transit_range = transit_times[mode][route_type]
                if transit_range:
                    transit_days = np.random.randint(transit_range[0], transit_range[1] + 1)
                else:
                    continue
                
                rates.append({
                    "Origin": origin,
                    "Destination": destination,
                    "Mode": mode,
                    "Carrier": carrier,
                    "Base_Rate_Per_Kg": base_rate,
                    "Transit_Time_Days": transit_days
                })
    
    return pd.DataFrame(rates)


# ===================================================================
# MAIN EXECUTION
# ===================================================================

def main():
    """
    Main function to generate high-volume synthetic data files with time simulation and green logistics.
    """
    print("🚀 Logistics Neural Center - Time-Based + Green Logistics Data Generation")
    print("=" * 80)
    print(f"📊 Target: {NUM_SHIPMENTS} shipments, {NUM_ORDERS} orders")
    print(f"🎯 VIP Customer: {VIP_CUSTOMER_NAME}")
    print(f"⏰ Time Simulation: Start_Date, ETA_Original, ETA_Current")
    print(f"🌱 Green Logistics: Transport_Mode, Weight_Kg, CO2_Emissions_Kg")
    print("=" * 80)
    
    # Step 1: Generate Shipments
    print("\n📦 Generating shipments data with time simulation and green logistics...")
    shipments_df = generate_shipments()
    shipments_path = os.path.join(OUTPUT_DIR, "shipments.csv")
    shipments_df.to_csv(shipments_path, index=False)
    print(f"   ✅ Created: {shipments_path}")
    print(f"   📊 Total shipments: {len(shipments_df)}")
    
    titanium_shipments = shipments_df[shipments_df['ShipmentID'].str.contains('TCG')]
    print(f"   🎯 {VIP_CUSTOMER_NAME} shipments: {len(titanium_shipments)}")
    
    delayed_shipments = shipments_df[shipments_df['Status'] == 'Delayed']
    print(f"   ⚠️  Delayed shipments: {len(delayed_shipments)}")
    
    # Show ETA delay examples
    print(f"\n   ⏰ ETA Delay Examples (Delayed Shipments):")
    for idx, ship in delayed_shipments.head(3).iterrows():
        original_eta = datetime.strptime(ship['ETA_Original'], "%Y-%m-%d %H:%M:%S")
        current_eta = datetime.strptime(ship['ETA_Current'], "%Y-%m-%d %H:%M:%S")
        delay_hours = (current_eta - original_eta).total_seconds() / 3600
        print(f"      {ship['ShipmentID']}: Original ETA: {ship['ETA_Original']}")
        print(f"                        Current ETA: {ship['ETA_Current']} (+{delay_hours:.0f} hours)")
        print(f"                        Risk Factor: {ship['Risk_Factor_Log']}")
    
    in_transit = len(shipments_df[shipments_df['Status'] == 'In-Transit'])
    delivered = len(shipments_df[shipments_df['Status'] == 'Delivered'])
    print(f"\n   ✈️  In-Transit: {in_transit} | Delivered: {delivered}")
    
    # GREEN LOGISTICS STATISTICS
    print(f"\n   🌱 GREEN LOGISTICS SUMMARY:")
    transport_distribution = shipments_df['Transport_Mode'].value_counts()
    for mode, count in transport_distribution.items():
        pct = (count / len(shipments_df)) * 100
        print(f"      {mode}: {count} shipments ({pct:.1f}%)")
    
    total_co2 = shipments_df['CO2_Emissions_Kg'].sum()
    avg_co2 = shipments_df['CO2_Emissions_Kg'].mean()
    print(f"\n      Total CO2 Emissions: {total_co2:,.2f} kg")
    print(f"      Average CO2 per Shipment: {avg_co2:.2f} kg")
    
    # CO2 by Transport Mode
    print(f"\n      CO2 Emissions by Transport Mode:")
    for mode in TRANSPORT_MODES:
        mode_df = shipments_df[shipments_df['Transport_Mode'] == mode]
        if len(mode_df) > 0:
            mode_co2 = mode_df['CO2_Emissions_Kg'].sum()
            mode_avg = mode_df['CO2_Emissions_Kg'].mean()
            print(f"         {mode}: Total: {mode_co2:,.2f} kg | Avg: {mode_avg:.2f} kg")
    
    # Weight Statistics
    total_weight = shipments_df['Weight_Kg'].sum()
    avg_weight = shipments_df['Weight_Kg'].mean()
    print(f"\n      Total Weight: {total_weight:,} kg ({total_weight/1000:.2f} tons)")
    print(f"      Average Weight per Shipment: {avg_weight:.2f} kg")
    
    # Step 2: Generate Orders
    print("\n📋 Generating orders data...")
    orders_df = generate_orders(shipments_df)
    orders_path = os.path.join(OUTPUT_DIR, "orders.csv")
    orders_df.to_csv(orders_path, index=False)
    print(f"   ✅ Created: {orders_path}")
    print(f"   📊 Total orders: {len(orders_df)}")
    
    titanium_orders = orders_df[orders_df['CustomerName'] == VIP_CUSTOMER_NAME]
    print(f"   🎯 {VIP_CUSTOMER_NAME} orders: {len(titanium_orders)}")
    print(f"   💰 {VIP_CUSTOMER_NAME} total value: ${titanium_orders['Value_USD'].sum():,}")
    print(f"   💵 Total order value (all customers): ${orders_df['Value_USD'].sum():,}")
    
    # Step 3: Generate Risks
    print("\n⚠️  Generating risk zones data...")
    risks_df = generate_risks()
    risks_path = os.path.join(OUTPUT_DIR, "risks.csv")
    risks_df.to_csv(risks_path, index=False)
    print(f"   ✅ Created: {risks_path}")
    print(f"   📊 Active risks: {len(risks_df)}")
    
    # Step 4: Generate Weather Data
    print("\n🌤️  Generating weather data...")
    weather_df = generate_weather_data(shipments_df)
    weather_path = os.path.join(OUTPUT_DIR, "weather.csv")
    weather_df.to_csv(weather_path, index=False)
    print(f"   ✅ Created: {weather_path}")
    print(f"   📊 Total weather records: {len(weather_df)}")
    
    # Weather statistics
    if not weather_df.empty:
        print(f"\n   🌡️  WEATHER SUMMARY:")
        avg_temp = weather_df['Temperature_C'].mean()
        min_temp = weather_df['Temperature_C'].min()
        max_temp = weather_df['Temperature_C'].max()
        print(f"      Temperature Range: {min_temp:.1f}°C to {max_temp:.1f}°C")
        print(f"      Average Temperature: {avg_temp:.1f}°C")
        
        weather_conditions = weather_df['Weather_Condition'].value_counts()
        print(f"\n      Weather Conditions:")
        for condition, count in weather_conditions.head(5).items():
            pct = (count / len(weather_df)) * 100
            print(f"         {condition}: {count} locations ({pct:.1f}%)")
        
        avg_wind = weather_df['Wind_Speed_ms'].mean()
        print(f"\n      Average Wind Speed: {avg_wind:.1f} m/s")
    
    # Step 5: Generate Rates
    print("\n💰 Generating rate management data...")
    rates_df = generate_rates()
    rates_path = os.path.join(OUTPUT_DIR, "rates.csv")
    rates_df.to_csv(rates_path, index=False)
    print(f"   ✅ Created: {rates_path}")
    print(f"   📊 Total rate entries: {len(rates_df)}")
    
    # Rate statistics by mode
    print(f"\n   💵 RATE MANAGEMENT SUMMARY:")
    for mode in ["Sea", "Air", "Road"]:
        mode_rates = rates_df[rates_df['Mode'] == mode]
        if len(mode_rates) > 0:
            avg_rate = mode_rates['Base_Rate_Per_Kg'].mean()
            min_rate = mode_rates['Base_Rate_Per_Kg'].min()
            max_rate = mode_rates['Base_Rate_Per_Kg'].max()
            avg_transit = mode_rates['Transit_Time_Days'].mean()
            print(f"      {mode}:")
            print(f"         Rate Range: ${min_rate:.2f} - ${max_rate:.2f} per kg")
            print(f"         Average Rate: ${avg_rate:.2f} per kg")
            print(f"         Average Transit: {avg_transit:.1f} days")
            print(f"         Entries: {len(mode_rates)}")
    
    # Carrier statistics
    carrier_counts = rates_df['Carrier'].value_counts()
    print(f"\n      Carriers Participating:")
    for carrier, count in carrier_counts.items():
        print(f"         {carrier}: {count} rate entries")
    
    # Step 5: Risk Analysis
    print("\n🚨 RISK ZONE ANALYSIS:")
    for _, risk in risks_df.iterrows():
        affected = shipments_df[shipments_df['Risk_Zone'] == risk['RiskID']]
        print(f"\n   {risk['Type']}: {risk['Description']}")
        print(f"   ├─ Severity: {risk['Severity']}")
        print(f"   ├─ Location: ({risk['Lat']}, {risk['Long']})")
        print(f"   ├─ Radius: {risk['Radius_km']} km")
        print(f"   ├─ Risk Factor: {risk['Risk_Factor']}")
        print(f"   └─ Affected shipments: {len(affected)}")
        
        titanium_affected = affected[affected['ShipmentID'].str.contains('TCG')]
        if len(titanium_affected) > 0:
            print(f"      ⚠️  {VIP_CUSTOMER_NAME} shipments affected: {len(titanium_affected)}")
    
    # Step 5: Risk Factor Summary
    print("\n📊 RISK FACTOR SUMMARY:")
    risk_factor_counts = shipments_df['Risk_Factor_Log'].value_counts()
    for factor, count in risk_factor_counts.items():
        print(f"   • {factor}: {count} shipments")
    
    # Step 6: Critical Shipments Report
    print("\n🔴 CRITICAL DELAYED SHIPMENTS:")
    titanium_delayed = shipments_df[
        (shipments_df['ShipmentID'].str.contains('TCG')) & 
        (shipments_df['Status'] == 'Delayed')
    ]
    
    for idx, ship in titanium_delayed.head(5).iterrows():
        original_eta = datetime.strptime(ship['ETA_Original'], "%Y-%m-%d %H:%M:%S")
        current_eta = datetime.strptime(ship['ETA_Current'], "%Y-%m-%d %H:%M:%S")
        delay_hours = (current_eta - original_eta).total_seconds() / 3600
        
        print(f"\n   Shipment: {ship['ShipmentID']}")
        print(f"   ├─ Route: {ship['Source']} → {ship['Destination']}")
        print(f"   ├─ Status: {ship['Status']} (Progress: {ship['Progress_Pct']}%)")
        print(f"   ├─ Position: ({ship['Current_Lat']}, {ship['Current_Long']})")
        print(f"   ├─ Transport Mode: {ship['Transport_Mode']}")
        print(f"   ├─ Weight: {ship['Weight_Kg']:,} kg")
        print(f"   ├─ CO2 Emissions: {ship['CO2_Emissions_Kg']:.2f} kg")
        print(f"   ├─ Risk Zone: {ship['Risk_Zone']}")
        print(f"   ├─ Risk Factor: {ship['Risk_Factor_Log']}")
        print(f"   ├─ Start Date: {ship['Start_Date']}")
        print(f"   ├─ ETA Original: {ship['ETA_Original']}")
        print(f"   ├─ ETA Current: {ship['ETA_Current']}")
        print(f"   └─ Delay: +{delay_hours:.0f} hours")
    
    # Summary
    print("\n" + "=" * 80)
    print("✨ TIME-BASED + GREEN LOGISTICS + WEATHER + RATE MANAGEMENT DATA GENERATION COMPLETE!")
    print("=" * 80)
    print(f"\n📁 Files created in: {OUTPUT_DIR}/")
    print("   1. shipments.csv ({:,} rows, {} columns)".format(len(shipments_df), len(shipments_df.columns)))
    print("   2. orders.csv ({:,} rows)".format(len(orders_df)))
    print("   3. risks.csv ({} rows)".format(len(risks_df)))
    print("   4. weather.csv ({:,} rows)".format(len(weather_df)))
    print("   5. rates.csv ({:,} rows)".format(len(rates_df)))
    
    print("\n📈 Statistics Summary:")
    print(f"   • Total shipments: {len(shipments_df)}")
    print(f"   • {VIP_CUSTOMER_NAME}: {len(titanium_shipments)} shipments, ${titanium_orders['Value_USD'].sum():,}")
    print(f"   • Risk-affected shipments: {len(delayed_shipments)}")
    print(f"   • Total orders: {len(orders_df)}")
    print(f"   • Total cargo value: ${orders_df['Value_USD'].sum():,}")
    print(f"   • Total CO2 emissions: {total_co2:,.2f} kg")
    print(f"   • Weather records: {len(weather_df)}")
    print(f"   • Total cargo weight: {total_weight/1000:,.2f} tons")
    
    print("\n✨ New Features:")
    print("   📅 Time-Based Simulation:")
    print("      • Start_Date: Random dates within last 30 days")
    print("      • ETA_Original: Calculated from distance & transport mode")
    print("      • ETA_Current: Adjusted with 12-72 hour delays for risks")
    print("      • Risk_Factor_Log: Tracks delay reasons")
    
    print("\n   🌱 Green Logistics:")
    print("      • Transport_Mode: Sea (60%), Road (30%), Air (10%)")
    print("      • Weight_Kg: 1,000 - 25,000 kg range")
    print("      • CO2_Emissions_Kg: Distance × Weight × Emission Factor")
    print("      • Emission Factors: Air (0.50), Road (0.06), Sea (0.01) kg/ton-km")
    
    print("\n✅ Ready for AI agent analysis and dashboard visualization!")
    print("\n🔍 New Columns in shipments.csv:")
    print("   • Transport_Mode")
    print("   • Weight_Kg")
    print("   • CO2_Emissions_Kg")
    print("\n💡 All existing logic preserved (Titanium, Risks, Future Dates, 500 rows)!")


if __name__ == "__main__":
    main()
