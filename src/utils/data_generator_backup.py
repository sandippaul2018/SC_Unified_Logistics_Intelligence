"""
Logistics Neural Center - Synthetic Data Generator (High Volume)
================================================================
Author: Sandip Paul
Date: December 16, 2025

Generates realistic logistics data with:
- High volume: 500 shipments, 750 orders
- Geospatial accuracy (real lat/lon routes with interpolation)
- Titanium Consumer Goods VIP customer scenario
- Active risk zones with forced proximity detection
- Delayed shipments near risk zones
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


# ===================================================================
# SECTION 1: DEFINE MAJOR LOGISTICS ROUTES (REAL COORDINATES)
# ===================================================================

MAJOR_ROUTES = {
    "Shanghai-LA": {
        "source": "Shanghai, China",
        "destination": "Los Angeles, USA",
        "source_lat": 31.2304,
        "source_lon": 121.4737,
        "dest_lat": 33.9416,
        "dest_lon": -118.4085
    },
    "Mumbai-London": {
        "source": "Mumbai, India",
        "destination": "London, UK",
        "source_lat": 19.0760,
        "source_lon": 72.8777,
        "dest_lat": 51.5074,
        "dest_lon": -0.1278
    },
    "NY-Rotterdam": {
        "source": "New York, USA",
        "destination": "Rotterdam, Netherlands",
        "source_lat": 40.7128,
        "source_lon": -74.0060,
        "dest_lat": 51.9225,
        "dest_lon": 4.47917
    },
    "Singapore-Hamburg": {
        "source": "Singapore",
        "destination": "Hamburg, Germany",
        "source_lat": 1.3521,
        "source_lon": 103.8198,
        "dest_lat": 53.5511,
        "dest_lon": 9.9937
    },
    "Dubai-Rotterdam": {
        "source": "Dubai, UAE",
        "destination": "Rotterdam, Netherlands",
        "source_lat": 25.2048,
        "source_lon": 55.2708,
        "dest_lat": 51.9225,
        "dest_lon": 4.47917
    }
}


# ===================================================================
# SECTION 2: RISK ZONES (THE CHAOS)
# ===================================================================

ACTIVE_RISKS = [
    {
        "RiskID": "RISK-001",
        "Type": "Hurricane",
        "Description": "Hurricane Zeta - Category 4 storm in North Atlantic",
        "Severity": "CRITICAL",
        "Lat": 28.5,
        "Long": -65.0,
        "Radius_km": 600
    },
    {
        "RiskID": "RISK-002",
        "Type": "Port Strike",
        "Description": "Dockworkers strike at European ports - indefinite duration",
        "Severity": "HIGH",
        "Lat": 53.5511,
        "Long": 9.9937,
        "Radius_km": 80
    },
    {
        "RiskID": "RISK-003",
        "Type": "Geopolitical",
        "Description": "Maritime security threat in Red Sea shipping lane",
        "Severity": "HIGH",
        "Lat": 15.5,
        "Long": 42.0,
        "Radius_km": 500
    }
]


# ===================================================================
# HELPER FUNCTIONS
# ===================================================================

def interpolate_coordinates(source_lat, source_lon, dest_lat, dest_lon, progress):
    """
    Calculate current position along a route based on progress percentage.
    
    Args:
        source_lat, source_lon: Starting coordinates
        dest_lat, dest_lon: Destination coordinates
        progress: Percentage of journey completed (0-100)
    
    Returns:
        tuple: (current_lat, current_lon)
    """
    progress_fraction = progress / 100.0
    current_lat = source_lat + (dest_lat - source_lat) * progress_fraction
    current_lon = source_lon + (dest_lon - source_lon) * progress_fraction
    return round(current_lat, 4), round(current_lon, 4)


def force_near_risk(risk_lat, risk_lon, proximity_km=50):
    """
    Generate coordinates near a risk zone.
    
    Args:
        risk_lat, risk_lon: Risk zone center
        proximity_km: Distance from risk center (km)
    
    Returns:
        tuple: (lat, lon) near the risk zone
    """
    # Rough conversion: 1 degree ≈ 111 km
    lat_offset = (np.random.uniform(-proximity_km, proximity_km) / 111)
    lon_offset = (np.random.uniform(-proximity_km, proximity_km) / 111)
    
    return round(risk_lat + lat_offset, 4), round(risk_lon + lon_offset, 4)


def calculate_distance_km(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two coordinates using Haversine formula.
    
    Args:
        lat1, lon1: First coordinate
        lat2, lon2: Second coordinate
    
    Returns:
        float: Distance in kilometers
    """
    R = 6371  # Earth's radius in km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def is_near_risk(lat, lon, risks):
    """
    Check if coordinates are within any risk zone radius.
    
    Args:
        lat, lon: Coordinates to check
        risks: List of risk dictionaries
    
    Returns:
        tuple: (bool, risk_id or None)
    """
    for risk in risks:
        distance = calculate_distance_km(lat, lon, risk['Lat'], risk['Long'])
        if distance <= risk['Radius_km']:
            return True, risk['RiskID']
    return False, None


def generate_eta(days_from_now):
    """Generate ETA date."""
    return (datetime.now() + timedelta(days=days_from_now)).strftime("%Y-%m-%d")


# ===================================================================
# SECTION 3: GENERATE SHIPMENTS DATA (HIGH VOLUME)
# ===================================================================

def generate_shipments(num_shipments=NUM_SHIPMENTS):
    """
    Generate high-volume realistic shipment data with geospatial accuracy.
    
    Features:
    - 500 shipments total
    - 25 Titanium Consumer Goods VIP shipments
    - 15 shipments forced near risk zones (status: Delayed)
    - All positions mathematically calculated along actual routes
    """
    shipments = []
    route_keys = list(MAJOR_ROUTES.keys())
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
        
        # Select route randomly
        route_key = np.random.choice(route_keys)
        route = MAJOR_ROUTES[route_key]
        
        # Random progress along route (0-100%)
        progress = np.random.randint(5, 100)
        
        # Calculate current position using interpolation (CRUCIAL: ON the route line)
        current_lat, current_lon = interpolate_coordinates(
            route["source_lat"], route["source_lon"],
            route["dest_lat"], route["dest_lon"],
            progress
        )
        
        # Default status distribution
        if progress == 100:
            status = "Delivered"
            eta_days = -1
        else:
            status = np.random.choice(
                ["In-Transit", "In-Transit", "In-Transit", "In-Transit", "Delivered"],
                p=[0.7, 0.15, 0.1, 0.04, 0.01]
            )
            eta_days = np.random.randint(1, 14) if status == "In-Transit" else -1
        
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
            "ETA_Original": generate_eta(eta_days) if eta_days > 0 else "Delivered",
            "Risk_Zone": None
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
    
    # Update shipments with risk zone proximity
    for idx, risk in risk_assignments:
        # Force position near this risk zone
        new_lat, new_lon = force_near_risk(risk['Lat'], risk['Long'], proximity_km=risk['Radius_km'] * 0.7)
        
        # Update shipment data
        shipments[idx]['Current_Lat'] = new_lat
        shipments[idx]['Current_Long'] = new_lon
        shipments[idx]['Status'] = "Delayed"
        shipments[idx]['ETA_Original'] = generate_eta(np.random.randint(10, 20))
        shipments[idx]['Risk_Zone'] = risk['RiskID']
        
        # Adjust progress to reflect stuck position (typically mid-route)
        shipments[idx]['Progress_Pct'] = np.random.randint(30, 75)
    
    return pd.DataFrame(shipments)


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
            
            orders.append({
                "OrderID": f"ORD-{str(order_id_counter).zfill(5)}",
                "CustomerName": customer,
                "ShipmentID": shipment_id,
                "Product": product,
                "Value_USD": value_usd,
                "Order_Date": generate_eta(-np.random.randint(10, 45))  # Backdated orders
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
# MAIN EXECUTION
# ===================================================================

def main():
    """
    Main function to generate high-volume synthetic data files.
    """
    print("🚀 Logistics Neural Center - High Volume Data Generation")
    print("=" * 70)
    print(f"📊 Target: {NUM_SHIPMENTS} shipments, {NUM_ORDERS} orders")
    print(f"🎯 VIP Customer: {VIP_CUSTOMER_NAME}")
    print("=" * 70)
    
    # Step 1: Generate Shipments
    print("\n📦 Generating shipments data...")
    shipments_df = generate_shipments()
    shipments_path = os.path.join(OUTPUT_DIR, "shipments.csv")
    shipments_df.to_csv(shipments_path, index=False)
    print(f"   ✅ Created: {shipments_path}")
    print(f"   📊 Total shipments: {len(shipments_df)}")
    
    titanium_shipments = shipments_df[shipments_df['ShipmentID'].str.contains('TCG')]
    print(f"   🎯 {VIP_CUSTOMER_NAME} shipments: {len(titanium_shipments)}")
    
    delayed_shipments = shipments_df[shipments_df['Status'] == 'Delayed']
    print(f"   ⚠️  Delayed shipments: {len(delayed_shipments)}")
    
    in_transit = len(shipments_df[shipments_df['Status'] == 'In-Transit'])
    delivered = len(shipments_df[shipments_df['Status'] == 'Delivered'])
    print(f"   ✈️  In-Transit: {in_transit} | Delivered: {delivered}")
    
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
    
    # Step 4: Risk Analysis
    print("\n🚨 RISK ZONE ANALYSIS:")
    for _, risk in risks_df.iterrows():
        affected = shipments_df[shipments_df['Risk_Zone'] == risk['RiskID']]
        print(f"\n   {risk['Type']}: {risk['Description']}")
        print(f"   ├─ Severity: {risk['Severity']}")
        print(f"   ├─ Location: ({risk['Lat']}, {risk['Long']})")
        print(f"   ├─ Radius: {risk['Radius_km']} km")
        print(f"   └─ Affected shipments: {len(affected)}")
        
        titanium_affected = affected[affected['ShipmentID'].str.contains('TCG')]
        if len(titanium_affected) > 0:
            print(f"      ⚠️  {VIP_CUSTOMER_NAME} shipments affected: {len(titanium_affected)}")
    
    # Step 5: Critical Shipments Report
    print("\n🔴 CRITICAL DELAYED SHIPMENTS:")
    titanium_delayed = shipments_df[
        (shipments_df['ShipmentID'].str.contains('TCG')) & 
        (shipments_df['Status'] == 'Delayed')
    ]
    
    for idx, ship in titanium_delayed.head(5).iterrows():
        print(f"\n   Shipment: {ship['ShipmentID']}")
        print(f"   ├─ Route: {ship['Source']} → {ship['Destination']}")
        print(f"   ├─ Status: {ship['Status']} (Progress: {ship['Progress_Pct']}%)")
        print(f"   ├─ Position: ({ship['Current_Lat']}, {ship['Current_Long']})")
        print(f"   ├─ Risk Zone: {ship['Risk_Zone']}")
        print(f"   └─ ETA: {ship['ETA_Original']}")
    
    # Summary
    print("\n" + "=" * 70)
    print("✨ HIGH VOLUME DATA GENERATION COMPLETE!")
    print("=" * 70)
    print(f"\n📁 Files created in: {OUTPUT_DIR}/")
    print("   1. shipments.csv ({:,} rows)".format(len(shipments_df)))
    print("   2. orders.csv ({:,} rows)".format(len(orders_df)))
    print("   3. risks.csv ({} rows)".format(len(risks_df)))
    
    print("\n📈 Statistics Summary:")
    print(f"   • Total shipments: {len(shipments_df)}")
    print(f"   • {VIP_CUSTOMER_NAME}: {len(titanium_shipments)} shipments, ${titanium_orders['Value_USD'].sum():,}")
    print(f"   • Risk-affected shipments: {len(delayed_shipments)}")
    print(f"   • Total orders: {len(orders_df)}")
    print(f"   • Total cargo value: ${orders_df['Value_USD'].sum():,}")
    
    print("\n✅ Ready for AI agent analysis and dashboard visualization!")


if __name__ == "__main__":
    main()
