"""
Validate Transport Mode Logic - Check for Intercontinental Road Routes
"""

import pandas as pd
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("TRANSPORT MODE LOGIC VALIDATION")
print("=" * 70)

# Load shipments data
csv_path = project_root / "data" / "synthetic" / "shipments.csv"
df = pd.read_csv(csv_path)

print(f"\n✅ Loaded {len(df)} shipments")

# Define continental regions for major cities
CITY_CONTINENTS = {
    "Singapore": "Asia",
    "Hamburg, Germany": "Europe",
    "Mumbai, India": "Asia",
    "London, UK": "Europe",
    "Shanghai, China": "Asia",
    "Los Angeles, USA": "North America",
    "New York, USA": "North America",
    "Rotterdam, Netherlands": "Europe",
    "Dubai, UAE": "Asia",
    "Paris, France": "Europe",
    "Amsterdam, Netherlands": "Europe",
    "Seattle, USA": "North America",
    "Beijing, China": "Asia",
    "Delhi, India": "Asia"
}

def get_continent(city):
    return CITY_CONTINENTS.get(city, "Unknown")

# Add continent columns
df['Source_Continent'] = df['Source'].apply(get_continent)
df['Dest_Continent'] = df['Destination'].apply(get_continent)
df['Is_Intercontinental'] = df['Source_Continent'] != df['Dest_Continent']

# ===================================================================
# Check for Intercontinental Road Routes
# ===================================================================
print("\n[CRITICAL] Checking for impossible intercontinental Road routes...")

road_shipments = df[df['Transport_Mode'] == 'Road']
intercontinental_road = road_shipments[road_shipments['Is_Intercontinental']]

print(f"\nTotal Road shipments: {len(road_shipments)}")
print(f"Intercontinental Road routes: {len(intercontinental_road)}")

if len(intercontinental_road) > 0:
    print(f"\n❌ CRITICAL ERROR: {len(intercontinental_road)} impossible Road routes found!")
    print("\nExamples:")
    for idx, ship in intercontinental_road.head(10).iterrows():
        print(f"   {ship['ShipmentID']}: {ship['Source']} → {ship['Destination']} (Road)")
    
    print(f"\n📊 Breakdown by route:")
    route_counts = intercontinental_road.groupby(['Source', 'Destination']).size().sort_values(ascending=False)
    for (source, dest), count in route_counts.head(5).items():
        print(f"   {source} → {dest}: {count} shipments")
else:
    print("✅ PASSED: No intercontinental Road routes found")

# ===================================================================
# Check Air and Sea Logic
# ===================================================================
print("\n[INFO] Checking Air and Sea distribution...")

air_shipments = df[df['Transport_Mode'] == 'Air']
sea_shipments = df[df['Transport_Mode'] == 'Sea']

print(f"\nAir shipments: {len(air_shipments)} ({len(air_shipments)/len(df)*100:.1f}%)")
print(f"  - Intercontinental: {len(air_shipments[air_shipments['Is_Intercontinental']])}")
print(f"  - Same continent: {len(air_shipments[~air_shipments['Is_Intercontinental']])}")

print(f"\nSea shipments: {len(sea_shipments)} ({len(sea_shipments)/len(df)*100:.1f}%)")
print(f"  - Intercontinental: {len(sea_shipments[sea_shipments['Is_Intercontinental']])}")
print(f"  - Same continent: {len(sea_shipments[~sea_shipments['Is_Intercontinental']])}")

# ===================================================================
# Recommendation
# ===================================================================
print("\n" + "=" * 70)
if len(intercontinental_road) > 0:
    print("❌ DATA GENERATION FIX REQUIRED")
    print("=" * 70)
    print("\n🔧 Required Actions:")
    print("   1. Update data_generator.py to assign transport modes based on route:")
    print("      - Intercontinental routes → Air or Sea only")
    print("      - Same continent routes → Road, Air, or Sea")
    print("   2. Regenerate shipments.csv with corrected logic")
    print("   3. Re-validate data consistency")
else:
    print("✅ ALL TRANSPORT MODES LOGICALLY VALID")
    print("=" * 70)
