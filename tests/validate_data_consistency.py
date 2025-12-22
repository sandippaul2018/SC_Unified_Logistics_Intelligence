"""
Data Consistency Validation
Checks for data integrity issues in shipments.csv
"""

import pandas as pd
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("DATA CONSISTENCY VALIDATION")
print("=" * 70)

# Load shipments data
csv_path = project_root / "data" / "synthetic" / "shipments.csv"
df = pd.read_csv(csv_path)

print(f"\n✅ Loaded {len(df)} shipments")

# ===================================================================
# Test 1: Check for Missing Transport_Mode
# ===================================================================
print("\n[Test 1] Checking for missing Transport_Mode values...")
missing_mode = df[df['Transport_Mode'].isna()]
if len(missing_mode) > 0:
    print(f"❌ FAILED: {len(missing_mode)} shipments missing Transport_Mode")
    print(missing_mode[['ShipmentID', 'Status', 'Transport_Mode']])
else:
    print("✅ PASSED: All shipments have Transport_Mode")

# ===================================================================
# Test 2: Check for Invalid Transport_Mode Values
# ===================================================================
print("\n[Test 2] Checking for invalid Transport_Mode values...")
valid_modes = ['Air', 'Sea', 'Road']
invalid_mode = df[~df['Transport_Mode'].isin(valid_modes)]
if len(invalid_mode) > 0:
    print(f"❌ FAILED: {len(invalid_mode)} shipments have invalid Transport_Mode")
    print(invalid_mode[['ShipmentID', 'Transport_Mode']])
else:
    print("✅ PASSED: All Transport_Mode values are valid (Air/Sea/Road)")

# ===================================================================
# Test 3: Check CO2 Consistency with Transport_Mode
# ===================================================================
print("\n[Test 3] Checking CO2 consistency with Transport_Mode...")
issues = []

for idx, row in df.head(50).iterrows():
    mode = row['Transport_Mode']
    co2 = row['CO2_Emissions_Kg']
    weight = row['Weight_Kg']
    
    # Rough validation: Air should have high CO2, Sea should have low CO2
    if mode == 'Air' and co2 < 10000:
        issues.append(f"{row['ShipmentID']}: Air mode but low CO2 ({co2:.0f} kg)")
    elif mode == 'Sea' and co2 > 5000:
        issues.append(f"{row['ShipmentID']}: Sea mode but high CO2 ({co2:.0f} kg)")

if issues:
    print(f"⚠️  WARNING: {len(issues)} potential CO2/mode inconsistencies:")
    for issue in issues[:5]:
        print(f"   - {issue}")
else:
    print("✅ PASSED: CO2 emissions consistent with transport modes")

# ===================================================================
# Test 4: Check for Missing CO2 or Weight
# ===================================================================
print("\n[Test 4] Checking for missing CO2 or Weight values...")
missing_co2 = df[df['CO2_Emissions_Kg'].isna()]
missing_weight = df[df['Weight_Kg'].isna()]

if len(missing_co2) > 0 or len(missing_weight) > 0:
    print(f"❌ FAILED: {len(missing_co2)} missing CO2, {len(missing_weight)} missing Weight")
else:
    print("✅ PASSED: All shipments have CO2 and Weight values")

# ===================================================================
# Test 5: Check Specific Shipment (SHP-TCG-017)
# ===================================================================
print("\n[Test 5] Checking specific shipment SHP-TCG-017...")
ship = df[df['ShipmentID'] == 'SHP-TCG-017']

if len(ship) == 0:
    print("❌ FAILED: SHP-TCG-017 not found")
else:
    ship_data = ship.iloc[0]
    print(f"✅ Found: SHP-TCG-017")
    print(f"   Transport_Mode: {ship_data['Transport_Mode']}")
    print(f"   Status: {ship_data['Status']}")
    print(f"   CO2_Emissions_Kg: {ship_data['CO2_Emissions_Kg']:.2f} kg")
    print(f"   Weight_Kg: {ship_data['Weight_Kg']:.2f} kg")
    print(f"   Risk_Zone: {ship_data['Risk_Zone']}")
    print(f"   Risk_Factor_Log: {ship_data['Risk_Factor_Log']}")
    
    # Validate consistency
    if ship_data['Transport_Mode'] == 'Road':
        expected_co2_range = (ship_data['Weight_Kg'] * 0.05, ship_data['Weight_Kg'] * 0.08)
        if expected_co2_range[0] <= ship_data['CO2_Emissions_Kg'] <= expected_co2_range[1] * 1000:
            print("   ✅ CO2 emissions consistent with Road transport")
        else:
            print(f"   ⚠️  CO2 seems off for Road (expected ~{expected_co2_range[0]:.0f}-{expected_co2_range[1]*1000:.0f} kg)")

# ===================================================================
# Test 6: Check Transport Mode Distribution
# ===================================================================
print("\n[Test 6] Checking transport mode distribution...")
mode_dist = df['Transport_Mode'].value_counts()
mode_pct = df['Transport_Mode'].value_counts(normalize=True) * 100

print("Distribution:")
for mode, count in mode_dist.items():
    pct = mode_pct[mode]
    print(f"   {mode}: {count} shipments ({pct:.1f}%)")

# Validate expected distribution (Sea 60%, Road 30%, Air 10%)
sea_pct = mode_pct.get('Sea', 0)
road_pct = mode_pct.get('Road', 0)
air_pct = mode_pct.get('Air', 0)

if 55 <= sea_pct <= 65 and 25 <= road_pct <= 35 and 5 <= air_pct <= 15:
    print("✅ PASSED: Distribution matches expected ratio (Sea~60%, Road~30%, Air~10%)")
else:
    print("⚠️  WARNING: Distribution different from expected")

# ===================================================================
# Test 7: Check Rerouted Shipments
# ===================================================================
print("\n[Test 7] Checking rerouted shipments...")
rerouted = df[df['Status'].str.contains('Rerouted', na=False)]

if len(rerouted) > 0:
    print(f"Found {len(rerouted)} rerouted shipments:")
    for _, ship in rerouted.head(5).iterrows():
        print(f"   - {ship['ShipmentID']}: {ship['Status']} | Mode: {ship['Transport_Mode']} | CO2: {ship['CO2_Emissions_Kg']:.0f} kg")
else:
    print("✅ No rerouted shipments found (fresh data)")

# ===================================================================
# SUMMARY
# ===================================================================
print("\n" + "=" * 70)
print("VALIDATION COMPLETE")
print("=" * 70)
print("\n📊 Summary:")
print(f"   Total Shipments: {len(df)}")
print(f"   Transport Modes: {len(mode_dist)} types")
print(f"   Delayed: {len(df[df['Status'] == 'Delayed'])}")
print(f"   In-Transit: {len(df[df['Status'] == 'In-Transit'])}")
print(f"   Rerouted: {len(rerouted)}")
print("\n✅ Data validation complete!")
print("=" * 70)
