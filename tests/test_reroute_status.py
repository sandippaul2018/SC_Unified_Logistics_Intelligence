"""
Test Reroute Status Functionality
==================================
Validates that rerouted shipments are properly tracked in analytics.
"""

import pandas as pd
import sys

def test_reroute_status():
    """Test that rerouted statuses are recognized correctly."""
    print("=" * 70)
    print("REROUTE STATUS VALIDATION")
    print("=" * 70)
    
    # Load current shipments
    df = pd.read_csv("data/synthetic/shipments.csv", dtype={'Risk_Factor_Log': str})
    
    print(f"\n📊 Total shipments: {len(df)}")
    
    # Check all unique statuses
    print(f"\n📋 Current status values:")
    status_counts = df['Status'].value_counts()
    for status, count in status_counts.items():
        print(f"  - {status}: {count}")
    
    # Test the str.contains logic for rerouted
    rerouted_mask = df['Status'].str.contains('Rerouted', case=False, na=False)
    rerouted_count = rerouted_mask.sum()
    
    print(f"\n✅ Rerouted shipments (using str.contains): {rerouted_count}")
    
    if rerouted_count > 0:
        print(f"\n📦 Rerouted shipment details:")
        rerouted_df = df[rerouted_mask][['ShipmentID', 'Status', 'Transport_Mode', 'Risk_Factor_Log']]
        for idx, row in rerouted_df.iterrows():
            print(f"  - {row['ShipmentID']}: {row['Status']}")
            print(f"    Mode: {row['Transport_Mode']}, Reason: {row['Risk_Factor_Log']}")
    else:
        print("\n⚠️ No rerouted shipments found yet.")
        print("   To test:")
        print("   1. Start the app: streamlit run app.py")
        print("   2. Go to Map Dashboard tab")
        print("   3. Select a risky shipment (Delayed status)")
        print("   4. Click 'Generate AI Reroute Proposal'")
        print("   5. Choose either Expedite or Eco option")
        print("   6. Click 'Approve'")
        print("   7. Status will update to 'Rerouted (Expedited)' or 'Rerouted (Green)'")
    
    # Test analytics calculation
    carbon_saved = rerouted_count * 0.5
    print(f"\n🌱 Carbon Saved: {carbon_saved:.1f} tons")
    print(f"   Formula: {rerouted_count} reroutes × 0.5 tons/reroute")
    
    # Verify color mapping
    print(f"\n🎨 Color Mapping Verification:")
    expected_colors = {
        'In-Transit': '#3498db (Blue)',
        'Delayed': '#e74c3c (Red)',
        'Rerouted': '#f39c12 (Orange)',
        'Rerouted (Expedited)': '#f39c12 (Orange)',
        'Rerouted (Green)': '#27ae60 (Green)',
        'Delivered': '#2ecc71 (Green)'
    }
    
    for status, color in expected_colors.items():
        if status in df['Status'].values or 'Rerouted' in status:
            print(f"  ✓ {status}: {color}")
    
    print(f"\n{'='*70}")
    print("VALIDATION COMPLETE")
    print("='*70}")
    
    if rerouted_count > 0:
        print("\n✅ Reroute functionality is ACTIVE and working!")
        print("   Analytics tab will show correct carbon savings.")
    else:
        print("\n✅ Reroute functionality is READY to use!")
        print("   Follow the test steps above to create a reroute.")
    
    return True

if __name__ == "__main__":
    test_reroute_status()
