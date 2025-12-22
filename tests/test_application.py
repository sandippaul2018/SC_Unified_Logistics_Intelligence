"""
Comprehensive test script for Logistics Control Tower application.
Validates all functionality and data integration.
"""

import pandas as pd
import os
import sys

print("=" * 70)
print("LOGISTICS CONTROL TOWER - APPLICATION TEST")
print("=" * 70)

# Test 1: Check data files exist
print("\n✅ Test 1: Data File Existence")
files_to_check = {
    'shipments': 'data/synthetic/shipments.csv',
    'orders': 'data/synthetic/orders.csv',
    'risks': 'data/synthetic/risks.csv'
}

all_files_exist = True
for name, path in files_to_check.items():
    exists = os.path.exists(path)
    status = "✅" if exists else "❌"
    print(f"   {status} {name}.csv: {exists}")
    if not exists:
        all_files_exist = False

if not all_files_exist:
    print("\n❌ FATAL: Missing data files. Run data generator first.")
    sys.exit(1)

# Test 2: Load and validate data
print("\n✅ Test 2: Data Loading & Validation")

try:
    shipments = pd.read_csv('data/synthetic/shipments.csv')
    orders = pd.read_csv('data/synthetic/orders.csv')
    risks = pd.read_csv('data/synthetic/risks.csv')
    print("   ✅ All CSV files loaded successfully")
except Exception as e:
    print(f"   ❌ Error loading data: {e}")
    sys.exit(1)

# Test 3: Check required columns
print("\n✅ Test 3: Required Columns")

shipment_required_cols = [
    'ShipmentID', 'Status', 'Carrier', 'Source', 'Destination',
    'Current_Lat', 'Current_Long', 'Progress_Pct', 'ETA_Original', 'Risk_Zone'
]

order_required_cols = ['OrderID', 'CustomerName', 'ShipmentID', 'Product', 'Value_USD']
risk_required_cols = ['RiskID', 'Type', 'Description', 'Severity', 'Lat', 'Long', 'Radius_km']

all_columns_present = True

for col in shipment_required_cols:
    if col in shipments.columns:
        print(f"   ✅ shipments.{col}")
    else:
        print(f"   ❌ shipments.{col} MISSING")
        all_columns_present = False

for col in order_required_cols:
    if col in orders.columns:
        print(f"   ✅ orders.{col}")
    else:
        print(f"   ❌ orders.{col} MISSING")
        all_columns_present = False

for col in risk_required_cols:
    if col in risks.columns:
        print(f"   ✅ risks.{col}")
    else:
        print(f"   ❌ risks.{col} MISSING")
        all_columns_present = False

if not all_columns_present:
    print("\n❌ FATAL: Missing required columns")
    sys.exit(1)

# Test 4: Data integrity
print("\n✅ Test 4: Data Integrity")

# Check for null coordinates
null_coords = shipments[['Current_Lat', 'Current_Long']].isnull().any().any()
print(f"   {'❌' if null_coords else '✅'} Shipment coordinates complete: {not null_coords}")

# Check if all shipments have valid status
valid_statuses = ['In-Transit', 'Delayed', 'Delivered']
invalid_statuses = ~shipments['Status'].isin(valid_statuses)
print(f"   {'✅' if not invalid_statuses.any() else '❌'} All shipment statuses valid")

# Check if orders link to shipments
orders_shipments = orders['ShipmentID'].unique()
shipments_ids = shipments['ShipmentID'].unique()
unlinked_orders = set(orders_shipments) - set(shipments_ids)
print(f"   {'✅' if len(unlinked_orders) == 0 else '❌'} All orders link to shipments: {len(unlinked_orders) == 0}")

# Test 5: Titanium Consumer Goods data
print("\n✅ Test 5: VIP Customer Data (Titanium Consumer Goods)")

titanium_orders = orders[orders['CustomerName'] == 'Titanium Consumer Goods']
titanium_shipment_ids = titanium_orders['ShipmentID'].unique()
titanium_shipments = shipments[shipments['ShipmentID'].isin(titanium_shipment_ids)]

print(f"   ✅ Titanium shipments: {len(titanium_shipments)}")
print(f"   ✅ Titanium orders: {len(titanium_orders)}")
print(f"   ✅ Titanium value: ${titanium_orders['Value_USD'].sum():,}")

titanium_delayed = titanium_shipments[titanium_shipments['Status'] == 'Delayed']
print(f"   {'⚠️' if len(titanium_delayed) > 0 else '✅'} Titanium delayed: {len(titanium_delayed)}")

# Test 6: Risk zone coverage
print("\n✅ Test 6: Risk Zone Coverage")

for _, risk in risks.iterrows():
    affected = shipments[shipments['Risk_Zone'] == risk['RiskID']]
    print(f"   ✅ {risk['RiskID']} ({risk['Type']}): {len(affected)} shipments affected")
    
    titanium_affected = affected[affected['ShipmentID'].isin(titanium_shipment_ids)]
    if len(titanium_affected) > 0:
        print(f"      ⚠️ {len(titanium_affected)} Titanium shipments in danger")

# Test 7: Coordinate ranges (sanity check)
print("\n✅ Test 7: Coordinate Sanity Check")

lat_range = (shipments['Current_Lat'].min(), shipments['Current_Lat'].max())
lon_range = (shipments['Current_Long'].min(), shipments['Current_Long'].max())

lat_valid = -90 <= lat_range[0] <= 90 and -90 <= lat_range[1] <= 90
lon_valid = -180 <= lon_range[0] <= 180 and -180 <= lon_range[1] <= 180

print(f"   {'✅' if lat_valid else '❌'} Latitude range: {lat_range[0]:.2f} to {lat_range[1]:.2f}")
print(f"   {'✅' if lon_valid else '❌'} Longitude range: {lon_range[0]:.2f} to {lon_range[1]:.2f}")

# Test 8: Streamlit dependencies
print("\n✅ Test 8: Streamlit Dependencies")

try:
    import streamlit
    print(f"   ✅ streamlit {streamlit.__version__}")
except ImportError:
    print("   ❌ streamlit not installed")

try:
    import folium
    print(f"   ✅ folium {folium.__version__}")
except ImportError:
    print("   ❌ folium not installed")

try:
    from streamlit_folium import st_folium
    print("   ✅ streamlit-folium installed")
except ImportError:
    print("   ❌ streamlit-folium not installed")

# Test 9: Customer filter data
print("\n✅ Test 9: Customer Filter Data")

unique_customers = orders['CustomerName'].unique()
print(f"   ✅ Total unique customers: {len(unique_customers)}")
print(f"   ✅ Titanium Consumer Goods present: {'Titanium Consumer Goods' in unique_customers}")

# Top 5 customers by order count
top_customers = orders['CustomerName'].value_counts().head(5)
print("\n   Top 5 customers by order count:")
for customer, count in top_customers.items():
    customer_display = customer if len(customer) <= 40 else customer[:37] + "..."
    print(f"      • {customer_display}: {count} orders")

# Test 10: Application readiness
print("\n" + "=" * 70)
print("✅ APPLICATION READINESS CHECK")
print("=" * 70)

checks = {
    "Data files exist": all_files_exist,
    "Data loaded successfully": True,
    "Required columns present": all_columns_present,
    "Coordinates valid": lat_valid and lon_valid,
    "Orders link to shipments": len(unlinked_orders) == 0,
    "Streamlit installed": 'streamlit' in sys.modules,
    "Folium installed": 'folium' in sys.modules,
}

all_passed = all(checks.values())

for check_name, passed in checks.items():
    status = "✅" if passed else "❌"
    print(f"{status} {check_name}")

print("\n" + "=" * 70)
if all_passed:
    print("✅ ALL TESTS PASSED - APPLICATION READY TO RUN")
    print("=" * 70)
    print("\n🚀 Start the application:")
    print("   streamlit run app.py")
    print("\n🌐 Then open: http://localhost:8501")
    print("\n📊 Try filtering by 'Titanium Consumer Goods' in the sidebar!")
else:
    print("❌ SOME TESTS FAILED - FIX ISSUES BEFORE RUNNING")
    print("=" * 70)
