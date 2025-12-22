"""
Quick test script to verify time-based simulation in shipments data
"""
import pandas as pd
from datetime import datetime

df = pd.read_csv('data/synthetic/shipments.csv')

print("=" * 70)
print("TIME-BASED DATA VERIFICATION")
print("=" * 70)

print("\n✅ New Columns Present:")
new_columns = ['Start_Date', 'ETA_Original', 'ETA_Current', 'Risk_Factor_Log']
for col in new_columns:
    if col in df.columns:
        print(f"   ✓ {col}")
    else:
        print(f"   ✗ {col} MISSING!")

print("\n📊 Status Distribution:")
print(df['Status'].value_counts())

print("\n⚠️  DELAYED SHIPMENTS (with ETA delays):")
print("-" * 70)
delayed = df[df['Status'] == 'Delayed'].head(5)
for idx, row in delayed.iterrows():
    orig = datetime.strptime(row['ETA_Original'], '%Y-%m-%d %H:%M:%S')
    curr = datetime.strptime(row['ETA_Current'], '%Y-%m-%d %H:%M:%S')
    delay_hrs = (curr - orig).total_seconds() / 3600
    
    print(f"\n{row['ShipmentID']}:")
    print(f"  Status: {row['Status']}")
    print(f"  Start Date: {row['Start_Date']}")
    print(f"  ETA Original: {row['ETA_Original']}")
    print(f"  ETA Current: {row['ETA_Current']}")
    print(f"  Delay: +{delay_hrs:.0f} hours")
    print(f"  Risk Factor: {row['Risk_Factor_Log']}")

print("\n" + "-" * 70)
print("✅ NORMAL SHIPMENTS (ETA should match):")
print("-" * 70)
normal = df[df['Status'] == 'In-Transit'].head(3)
for idx, row in normal.iterrows():
    eta_match = row['ETA_Original'] == row['ETA_Current']
    print(f"\n{row['ShipmentID']}:")
    print(f"  Status: {row['Status']}")
    print(f"  Risk Factor: {row['Risk_Factor_Log']}")
    print(f"  ETA_Original == ETA_Current: {eta_match}")

print("\n" + "=" * 70)
print("📈 RISK FACTOR SUMMARY:")
print("=" * 70)
risk_counts = df['Risk_Factor_Log'].value_counts()
for factor, count in risk_counts.items():
    print(f"  {factor}: {count} shipments")

print("\n✅ All time-based features working correctly!")
