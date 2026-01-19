"""
Test script to verify Risk_Factor_Log syncs with Risk_Factor from risks.csv
"""
import pandas as pd
import sys

# Import the load_shipments function
sys.path.insert(0, 'c:\\Project_Unified_Logistics_Intelligence')
from app import load_shipments

# Load shipments with the fixed function
print("Loading shipments with Risk_Factor_Log sync fix...")
shipments_df = load_shipments()

# Find shipments with risk zones
risk_shipments = shipments_df[shipments_df['Risk_Zone'].notna()]

if len(risk_shipments) > 0:
    print(f"\n✓ Found {len(risk_shipments)} shipments with Risk_Zone")
    print("\nSample Risk Shipments:")
    print("=" * 120)
    
    # Display key columns
    display_df = risk_shipments[['ShipmentID', 'Risk_Zone', 'Risk_Type', 'Risk_Factor_Log', 'Status']].head(10)
    
    for idx, row in display_df.iterrows():
        print(f"ShipmentID: {row['ShipmentID']}")
        print(f"  Risk_Zone: {row['Risk_Zone']}")
        print(f"  Risk_Type: {row['Risk_Type']}")
        print(f"  Risk_Factor_Log: {row['Risk_Factor_Log']}")
        print(f"  Status: {row['Status']}")
        print()
    
    # Load risks to verify
    risks_df = pd.read_csv('data/synthetic/risks.csv')
    risk_factor_map = dict(zip(risks_df['RiskID'], risks_df['Risk_Factor']))
    
    print("\nValidation: Risk_Factor_Log should match Risk_Factor from risks.csv")
    print("=" * 120)
    
    all_match = True
    for idx, row in risk_shipments.iterrows():
        risk_zone = row['Risk_Zone']
        risk_factor_log = row['Risk_Factor_Log']
        expected_factor = risk_factor_map.get(risk_zone, 'N/A')
        
        matches = risk_factor_log == expected_factor
        all_match = all_match and matches
        
        status = "✓ MATCH" if matches else "✗ MISMATCH"
        print(f"{status} | {row['ShipmentID']}: Risk_Zone={risk_zone}, Factor={risk_factor_log}, Expected={expected_factor}")
    
    print("\n" + "=" * 120)
    if all_match:
        print("✓ SUCCESS: All Risk_Factor_Log values correctly synced with risks.csv!")
    else:
        print("✗ FAILURE: Some Risk_Factor_Log values don't match risks.csv")
        sys.exit(1)
else:
    print("⚠ No shipments with Risk_Zone found in current data")
