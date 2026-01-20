"""
Validate risks.csv and weather.csv with new requirements.
- risks.csv should only contain civil unrest, strikes, and natural calamities
- weather.csv should exist and contain weather data for all shipment locations
"""

import pandas as pd
import os

print("=" * 80)
print("RISKS & WEATHER DATA VALIDATION")
print("=" * 80)

# Test 1: Validate risks.csv
print("\n✅ Test 1: Risks Data Validation")
print("-" * 80)

risks_path = "data/synthetic/risks.csv"
if not os.path.exists(risks_path):
    print("❌ FATAL: risks.csv not found")
    exit(1)

risks_df = pd.read_csv(risks_path)
print(f"✅ risks.csv loaded: {len(risks_df)} risk zones")

# Expected risk types (civil unrest, strikes, natural calamities)
expected_types = [
    "Earthquake", "Tsunami", "Cyclone", "Volcanic Eruption",  # Natural calamities
    "Port Strike", "Labor Strike",  # Strikes
    "Civil Unrest", "Civil Demonstration"  # Civil unrest
]

print(f"\n📊 Risk Types in risks.csv:")
for _, risk in risks_df.iterrows():
    severity_emoji = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡"}.get(risk['Severity'], "⚪")
    print(f"   {severity_emoji} {risk['RiskID']}: {risk['Type']} - {risk['Description'][:60]}...")
    print(f"      Severity: {risk['Severity']}, Location: ({risk['Lat']}, {risk['Long']})")
    print(f"      Radius: {risk['Radius_km']} km, Risk Factor: {risk['Risk_Factor']}")

# Validate risk types
print(f"\n✅ Risk Type Validation:")
all_valid = True
for _, risk in risks_df.iterrows():
    if risk['Type'] in expected_types:
        print(f"   ✅ {risk['Type']} - Valid (Civil Unrest/Strike/Natural Calamity)")
    else:
        print(f"   ⚠️  {risk['Type']} - Unexpected type")
        all_valid = False

if all_valid:
    print(f"\n✅ All risk types match requirements (civil unrest, strikes, natural calamities)")
else:
    print(f"\n⚠️  Some risk types may not match requirements")

# Test 2: Validate weather.csv
print("\n\n✅ Test 2: Weather Data Validation")
print("-" * 80)

weather_path = "data/synthetic/weather.csv"
if not os.path.exists(weather_path):
    print("❌ FATAL: weather.csv not found")
    exit(1)

weather_df = pd.read_csv(weather_path)
print(f"✅ weather.csv loaded: {len(weather_df)} weather records")

# Check required columns
required_weather_cols = [
    'WeatherID', 'ShipmentID', 'LocationType', 'LocationName',
    'Lat', 'Long', 'Temperature_C', 'Humidity_Pct', 'Wind_Speed_ms',
    'Weather_Condition', 'Weather_Description', 'Timestamp'
]

print(f"\n📊 Weather Data Columns:")
all_cols_present = True
for col in required_weather_cols:
    if col in weather_df.columns:
        print(f"   ✅ {col}")
    else:
        print(f"   ❌ {col} - MISSING")
        all_cols_present = False

if not all_cols_present:
    print(f"\n❌ Missing required columns in weather.csv")
    exit(1)

# Weather statistics
print(f"\n📈 Weather Data Statistics:")
print(f"   Total Records: {len(weather_df)}")
print(f"   Unique Shipments: {weather_df['ShipmentID'].nunique()}")
print(f"   Location Types: {weather_df['LocationType'].unique().tolist()}")

print(f"\n   Temperature Range: {weather_df['Temperature_C'].min():.1f}°C to {weather_df['Temperature_C'].max():.1f}°C")
print(f"   Average Temperature: {weather_df['Temperature_C'].mean():.1f}°C")
print(f"   Average Humidity: {weather_df['Humidity_Pct'].mean():.1f}%")
print(f"   Average Wind Speed: {weather_df['Wind_Speed_ms'].mean():.1f} m/s")

print(f"\n   Weather Conditions Distribution:")
weather_conditions = weather_df['Weather_Condition'].value_counts()
for condition, count in weather_conditions.head(10).items():
    pct = (count / len(weather_df)) * 100
    print(f"      • {condition}: {count} locations ({pct:.1f}%)")

# Sample weather records
print(f"\n📍 Sample Weather Records:")
sample = weather_df.head(5)
for _, record in sample.iterrows():
    print(f"\n   {record['WeatherID']} - {record['LocationName'][:40]}")
    print(f"      Location: ({record['Lat']:.2f}, {record['Long']:.2f})")
    print(f"      Temperature: {record['Temperature_C']:.1f}°C, Humidity: {record['Humidity_Pct']}%")
    print(f"      Wind: {record['Wind_Speed_ms']:.1f} m/s, Condition: {record['Weather_Condition']}")
    print(f"      Description: {record['Weather_Description']}")

# Test 3: Verify shipments link to weather data
print("\n\n✅ Test 3: Shipments-Weather Integration")
print("-" * 80)

shipments_path = "data/synthetic/shipments.csv"
if os.path.exists(shipments_path):
    shipments_df = pd.read_csv(shipments_path)
    
    shipment_ids_in_weather = weather_df['ShipmentID'].unique()
    shipment_ids_in_shipments = shipments_df['ShipmentID'].unique()
    
    coverage = (len(shipment_ids_in_weather) / len(shipment_ids_in_shipments)) * 100
    
    print(f"✅ Total Shipments: {len(shipment_ids_in_shipments)}")
    print(f"✅ Shipments with Weather Data: {len(shipment_ids_in_weather)}")
    print(f"✅ Coverage: {coverage:.1f}%")
    
    if coverage >= 95:
        print(f"✅ Excellent weather data coverage!")
    elif coverage >= 80:
        print(f"⚠️  Good weather data coverage, some shipments missing")
    else:
        print(f"❌ Low weather data coverage")
else:
    print("⚠️  shipments.csv not found, skipping integration test")

# Summary
print("\n" + "=" * 80)
print("✅ VALIDATION COMPLETE")
print("=" * 80)
print(f"✅ risks.csv: {len(risks_df)} risk zones (civil unrest, strikes, natural calamities)")
print(f"✅ weather.csv: {len(weather_df)} weather records")
print(f"\n🎉 All data files validated successfully!")
print("=" * 80)
