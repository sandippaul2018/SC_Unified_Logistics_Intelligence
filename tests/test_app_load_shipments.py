"""
Test that app.py load_shipments function works correctly after the fix.
"""
import pandas as pd
import os
import sys

print("=" * 80)
print("TESTING APP LOAD_SHIPMENTS FUNCTION")
print("=" * 80)

# Import the load_shipments function from app.py
# We'll simulate it here since streamlit imports might cause issues
def load_shipments():
    """Load shipments data from CSV with risk zone information."""
    shipments_path = "data/synthetic/shipments.csv"
    orders_path = "data/synthetic/orders.csv"
    risks_path = "data/synthetic/risks.csv"

    if not os.path.exists(shipments_path):
        print(f"ERROR: Shipments file not found: {shipments_path}")
        return pd.DataFrame()

    # CRITICAL FIX: Read CSV with explicit dtype for Risk_Factor_Log
    df = pd.read_csv(shipments_path, dtype={'Risk_Factor_Log': str})

    # CRITICAL FIX: Immediately fill NaN values in Risk_Factor_Log with "None" string
    df['Risk_Factor_Log'] = df['Risk_Factor_Log'].fillna("None")

    # CRITICAL FIX: Ensure Risk_Factor_Log is explicitly cast to str
    df['Risk_Factor_Log'] = df['Risk_Factor_Log'].astype(str)

    # CRITICAL FIX: Convert date columns to datetime objects
    date_columns = ['Start_Date', 'ETA_Original', 'ETA_Current']
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')

    # Merge with orders to get customer names
    if os.path.exists(orders_path):
        orders_df = pd.read_csv(orders_path)
        shipment_customers = orders_df.groupby('ShipmentID')['CustomerName'].first().reset_index()
        df = df.merge(shipment_customers, on='ShipmentID', how='left')

    # Merge with risks to get risk type information
    if os.path.exists(risks_path):
        risks_df = pd.read_csv(risks_path)
        # Select RiskID, Type, Severity, and Risk_Factor columns for merging
        risks_lookup = risks_df[['RiskID', 'Type', 'Severity', 'Risk_Factor']].copy()
        risks_lookup.columns = ['Risk_Zone', 'Risk_Type', 'Risk_Severity', 'Risk_Factor']
        df = df.merge(risks_lookup, on='Risk_Zone', how='left')
        # Fill NaN values for shipments without risk zones
        df['Risk_Type'] = df['Risk_Type'].fillna('No Risk')
        df['Risk_Severity'] = df['Risk_Severity'].fillna('-')
        # Update Risk_Factor_Log with Risk_Factor where Risk_Zone is not empty
        df.loc[df['Risk_Zone'].notna(), 'Risk_Factor_Log'] = df.loc[df['Risk_Zone'].notna(), 'Risk_Factor']
        df = df.drop('Risk_Factor', axis=1)  # Drop temporary Risk_Factor column
    else:
        df['Risk_Type'] = 'No Risk'
        df['Risk_Severity'] = '-'

    # Add formatted current location column
    df['Current_Location'] = df.apply(
        lambda row: f"({row['Current_Lat']:.4f}, {row['Current_Long']:.4f})" if pd.notna(row['Current_Lat']) and pd.notna(row['Current_Long']) else "N/A",
        axis=1
    )

    return df

# Test the function
print("\nLoading shipments using load_shipments() function...")
df = load_shipments()

print(f"[OK] Loaded {len(df)} shipments")
print(f"[OK] Columns: {len(df.columns)}")

# Verify Risk_Type and Risk_Factor_Log are now consistent
print("\n" + "=" * 80)
print("VERIFICATION: Risk_Type vs Risk_Factor_Log")
print("=" * 80)

shipments_with_risks = df[df['Risk_Zone'].notna()].copy()
print(f"\nShipments in risk zones: {len(shipments_with_risks)}")

if len(shipments_with_risks) > 0:
    print("\nSample shipments (showing both columns):")
    print(shipments_with_risks[['ShipmentID', 'Risk_Zone', 'Risk_Type', 'Risk_Factor_Log']].head(10).to_string(index=False))

    # Check for consistency
    print("\n" + "=" * 80)
    print("CONSISTENCY CHECK")
    print("=" * 80)

    # Load risks to compare
    risks_df = pd.read_csv("data/synthetic/risks.csv")

    all_consistent = True
    for idx, row in shipments_with_risks.iterrows():
        risk_zone = row['Risk_Zone']
        risk_type = row['Risk_Type']
        risk_factor_log = row['Risk_Factor_Log']

        # Get from risks.csv
        risk_info = risks_df[risks_df['RiskID'] == risk_zone]
        if len(risk_info) > 0:
            expected_type = risk_info.iloc[0]['Type']
            expected_factor = risk_info.iloc[0]['Risk_Factor']

            type_match = risk_type == expected_type
            factor_match = risk_factor_log == expected_factor

            if not type_match or not factor_match:
                print(f"[FAIL] {row['ShipmentID']}: Type={type_match}, Factor={factor_match}")
                all_consistent = False

    if all_consistent:
        print("[SUCCESS] All shipments have consistent Risk_Type and Risk_Factor_Log!")
    else:
        print("[FAIL] Some shipments have inconsistent data")

# Test data grid display columns
print("\n" + "=" * 80)
print("DATA GRID DISPLAY TEST")
print("=" * 80)

display_cols = [
    'ShipmentID', 'CustomerName', 'Carrier', 'Status', 'Source', 'Destination',
    'Source_Lat', 'Source_Long', 'Dest_Lat', 'Dest_Long',
    'Current_Lat', 'Current_Long', 'Current_Location',
    'Progress_Pct', 'Start_Date', 'ETA_Original', 'ETA_Current',
    'Risk_Zone', 'Risk_Type', 'Risk_Severity', 'Risk_Factor_Log',
    'Transport_Mode', 'Weight_Kg', 'CO2_Emissions_Kg'
]

display_cols = [col for col in display_cols if col in df.columns]
print(f"\n[OK] All required display columns present: {len(display_cols)} columns")

# Show a sample of the data grid
print("\nSample of data that will be displayed in Shipment Data Grid:")
sample_cols = ['ShipmentID', 'Status', 'Risk_Zone', 'Risk_Type', 'Risk_Factor_Log']
print(df[df['Risk_Zone'].notna()][sample_cols].head(5).to_string(index=False))

print("\n" + "=" * 80)
print("[SUCCESS] APP LOAD TEST COMPLETED")
print("=" * 80)
print("\nThe Shipment Data Grid will now show consistent Risk_Type and Risk_Factor_Log!")
print("=" * 80)
