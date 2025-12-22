"""
Final verification script for high-volume data generation.
Validates all requirements are met.
"""

import pandas as pd
import os

print("=" * 70)
print("FINAL VERIFICATION - High Volume Data Generation")
print("=" * 70)

# Load data
ships = pd.read_csv('data/synthetic/shipments.csv')
orders = pd.read_csv('data/synthetic/orders.csv')
risks = pd.read_csv('data/synthetic/risks.csv')

# Check 1: Files exist
print('\n✅ Files exist:')
print(f'   shipments.csv: {os.path.exists("data/synthetic/shipments.csv")}')
print(f'   orders.csv: {os.path.exists("data/synthetic/orders.csv")}')
print(f'   risks.csv: {os.path.exists("data/synthetic/risks.csv")}')

# Check 2: Row counts
print(f'\n✅ Row counts:')
print(f'   Shipments: {len(ships)} (target: 500) {"✅" if len(ships) == 500 else "❌"}')
print(f'   Orders: {len(orders)} (target: 750) {"✅" if len(orders) == 750 else "❌"}')
print(f'   Risks: {len(risks)} (target: 3) {"✅" if len(risks) == 3 else "❌"}')

# Check 3: Anonymization
print(f'\n✅ Anonymization:')
bat_found = any('BAT' in str(x) for x in list(orders['CustomerName']) + list(ships['ShipmentID']))
print(f'   BAT references found: {bat_found} {"❌ FAIL" if bat_found else "✅ PASS"}')
titanium_used = "Titanium Consumer Goods" in orders["CustomerName"].values
print(f'   Titanium Consumer Goods used: {titanium_used} {"✅" if titanium_used else "❌"}')

# Check 4: Geospatial data
print(f'\n✅ Geospatial data:')
unique_routes = ships[["Source", "Destination"]].drop_duplicates().shape[0]
print(f'   Unique routes: {unique_routes} (target: 5) {"✅" if unique_routes == 5 else "⚠️"}')
print(f'   Progress range: {ships["Progress_Pct"].min()}% - {ships["Progress_Pct"].max()}%')
print(f'   Current_Lat populated: {ships["Current_Lat"].notna().sum()} / {len(ships)} {"✅" if ships["Current_Lat"].notna().sum() == len(ships) else "❌"}')
print(f'   Current_Long populated: {ships["Current_Long"].notna().sum()} / {len(ships)} {"✅" if ships["Current_Long"].notna().sum() == len(ships) else "❌"}')

# Check 5: Risk injection
print(f'\n✅ Risk injection:')
delayed = len(ships[ships["Status"] == "Delayed"])
print(f'   Delayed shipments: {delayed} (target: 15) {"✅" if delayed == 15 else "⚠️"}')

titanium_delayed = ships[(ships['ShipmentID'].str.contains('TCG')) & (ships['Status'] == 'Delayed')]
print(f'   Titanium delayed: {len(titanium_delayed)} (target: 5) {"✅" if len(titanium_delayed) == 5 else "⚠️"}')

risk_affected = ships["Risk_Zone"].notna().sum()
print(f'   Risk zones assigned: {risk_affected} (target: 15) {"✅" if risk_affected == 15 else "⚠️"}')

# Check 6: VIP Customer
print(f'\n✅ VIP Customer:')
titanium_ships = ships[ships['ShipmentID'].str.contains('TCG')]
titanium_orders = orders[orders['CustomerName'] == 'Titanium Consumer Goods']
print(f'   Titanium shipments: {len(titanium_ships)} (target: 25) {"✅" if len(titanium_ships) == 25 else "❌"}')
print(f'   Titanium orders: {len(titanium_orders)} (expected: 50-75) {"✅" if 50 <= len(titanium_orders) <= 75 else "⚠️"}')
print(f'   Titanium value: ${titanium_orders["Value_USD"].sum():,}')
print(f'   Total cargo value: ${orders["Value_USD"].sum():,}')

# Check 7: Data quality
print(f'\n✅ Data quality:')
print(f'   Shipment ID format: {"✅" if all(ships["ShipmentID"].str.match(r"SHP-(TCG-\d{3}|\d{4})")) else "❌"}')
print(f'   Order ID format: {"✅" if all(orders["OrderID"].str.match(r"ORD-\d{5}")) else "❌"}')
print(f'   Risk ID format: {"✅" if all(risks["RiskID"].str.match(r"RISK-\d{3}")) else "❌"}')
print(f'   No null shipment IDs: {"✅" if ships["ShipmentID"].notna().all() else "❌"}')
print(f'   No null order IDs: {"✅" if orders["OrderID"].notna().all() else "❌"}')

# Risk zone breakdown
print(f'\n📊 Risk Zone Breakdown:')
for _, risk in risks.iterrows():
    affected = ships[ships['Risk_Zone'] == risk['RiskID']]
    titanium_affected = affected[affected['ShipmentID'].str.contains('TCG')]
    print(f'   {risk["RiskID"]} ({risk["Type"]}):')
    print(f'      Total affected: {len(affected)}')
    print(f'      Titanium affected: {len(titanium_affected)}')

# Status distribution
print(f'\n📊 Shipment Status Distribution:')
status_counts = ships['Status'].value_counts()
for status, count in status_counts.items():
    pct = (count / len(ships)) * 100
    print(f'   {status}: {count} ({pct:.1f}%)')

# Summary
print("\n" + "=" * 70)
all_checks = (
    len(ships) == 500 and
    len(orders) == 750 and
    len(risks) == 3 and
    not bat_found and
    titanium_used and
    len(titanium_ships) == 25 and
    delayed == 15 and
    len(titanium_delayed) == 5 and
    risk_affected == 15
)

if all_checks:
    print("✅ ALL REQUIREMENTS MET - DATA GENERATION SUCCESSFUL!")
else:
    print("⚠️ SOME CHECKS FAILED - REVIEW ABOVE")

print("=" * 70)
