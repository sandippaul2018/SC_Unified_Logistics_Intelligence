"""
Fix Risk_Factor_Log synchronization issue in shipments.csv

This script updates the Risk_Factor_Log column in shipments.csv to match
the Risk_Factor values from risks.csv for all shipments in risk zones.

Author: System
Date: 2026-01-19
"""

import pandas as pd
import os
from datetime import datetime

print("=" * 80)
print("RISK FACTOR SYNCHRONIZATION FIX")
print("=" * 80)
print(f"Timestamp: {datetime.now()}")
print()

# Get project root (two levels up from scripts folder)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_dir = os.path.join(project_root, 'data', 'synthetic')

# File paths
shipments_path = os.path.join(data_dir, 'shipments.csv')
risks_path = os.path.join(data_dir, 'risks.csv')
backup_path = os.path.join(data_dir, 'shipments_backup_before_risk_sync_fix.csv')

# Verify backup exists
if not os.path.exists(backup_path):
    print(f"[ERROR] Backup file not found: {backup_path}")
    print("Please create a backup before running this fix.")
    exit(1)
else:
    print(f"[OK] Backup verified: {backup_path}")

# Load data
print(f"\nLoading data files...")
shipments_df = pd.read_csv(shipments_path)
risks_df = pd.read_csv(risks_path)
print(f"[OK] Loaded {len(shipments_df)} shipments")
print(f"[OK] Loaded {len(risks_df)} risks")

# Show current state
print("\n" + "=" * 80)
print("BEFORE FIX - Current Risk_Factor_Log values:")
print("=" * 80)
shipments_with_risks = shipments_df[shipments_df['Risk_Zone'].notna()].copy()
print(f"\nShipments in risk zones: {len(shipments_with_risks)}")

if len(shipments_with_risks) > 0:
    print("\nSample of current mismatched data:")
    for idx, row in shipments_with_risks.head(10).iterrows():
        risk_zone = row['Risk_Zone']
        current_risk_factor_log = row['Risk_Factor_Log']

        # Get correct risk factor from risks.csv
        risk_info = risks_df[risks_df['RiskID'] == risk_zone]
        if len(risk_info) > 0:
            correct_risk_factor = risk_info.iloc[0]['Risk_Factor']
            risk_type = risk_info.iloc[0]['Type']
            match_status = "[OK]" if current_risk_factor_log == correct_risk_factor else "[X]"
            print(f"  {match_status} {row['ShipmentID']}: '{current_risk_factor_log}' -> '{correct_risk_factor}' (Type: {risk_type})")

# Apply the fix
print("\n" + "=" * 80)
print("APPLYING FIX...")
print("=" * 80)

# Create a lookup dictionary for Risk_Zone -> Risk_Factor
risk_lookup = risks_df.set_index('RiskID')['Risk_Factor'].to_dict()

# Initialize counters
updated_count = 0
no_change_count = 0
missing_risk_count = 0

# Update Risk_Factor_Log for each shipment with a Risk_Zone
for idx, row in shipments_df.iterrows():
    risk_zone = row['Risk_Zone']

    # Skip if no risk zone
    if pd.isna(risk_zone) or risk_zone == '':
        continue

    # Get the correct Risk_Factor from risks.csv
    if risk_zone in risk_lookup:
        correct_risk_factor = risk_lookup[risk_zone]
        current_risk_factor_log = row['Risk_Factor_Log']

        # Update if different
        if current_risk_factor_log != correct_risk_factor:
            shipments_df.at[idx, 'Risk_Factor_Log'] = correct_risk_factor
            updated_count += 1
        else:
            no_change_count += 1
    else:
        print(f"[WARNING] Risk zone '{risk_zone}' not found in risks.csv for {row['ShipmentID']}")
        missing_risk_count += 1

print(f"\n[OK] Updated {updated_count} shipments")
print(f"[OK] No change needed for {no_change_count} shipments")
if missing_risk_count > 0:
    print(f"[WARNING] {missing_risk_count} shipments have risk zones not found in risks.csv")

# Verify the fix
print("\n" + "=" * 80)
print("AFTER FIX - Verification:")
print("=" * 80)

# Check updated shipments
shipments_with_risks = shipments_df[shipments_df['Risk_Zone'].notna()].copy()
all_match = True

print("\nVerifying Risk_Factor_Log matches Risk_Factor from risks.csv:")
for idx, row in shipments_with_risks.iterrows():
    risk_zone = row['Risk_Zone']
    risk_factor_log = row['Risk_Factor_Log']

    # Get correct risk factor from risks.csv
    risk_info = risks_df[risks_df['RiskID'] == risk_zone]
    if len(risk_info) > 0:
        correct_risk_factor = risk_info.iloc[0]['Risk_Factor']
        risk_type = risk_info.iloc[0]['Type']

        if risk_factor_log != correct_risk_factor:
            print(f"  [X] MISMATCH: {row['ShipmentID']}: '{risk_factor_log}' != '{correct_risk_factor}'")
            all_match = False

if all_match:
    print("  [OK] All Risk_Factor_Log values are now synchronized with risks.csv!")

# Save the fixed data
print("\n" + "=" * 80)
print("SAVING FIXED DATA...")
print("=" * 80)

shipments_df.to_csv(shipments_path, index=False)
print(f"[OK] Saved updated shipments to: {shipments_path}")

# Create a summary report
print("\n" + "=" * 80)
print("FIX SUMMARY")
print("=" * 80)
print(f"Total shipments: {len(shipments_df)}")
print(f"Shipments in risk zones: {len(shipments_with_risks)}")
print(f"Shipments updated: {updated_count}")
print(f"Shipments already correct: {no_change_count}")
print(f"Risk zones not found: {missing_risk_count}")
print(f"\nBackup file: {backup_path}")
print(f"Updated file: {shipments_path}")

print("\n" + "=" * 80)
print("[SUCCESS] FIX COMPLETED SUCCESSFULLY")
print("=" * 80)
print("\nNext steps:")
print("1. Run the app and verify Shipment Data Grid shows consistent data")
print("2. Run test suites to ensure no regressions")
print("3. Test the refresh functionality")
print("=" * 80)
