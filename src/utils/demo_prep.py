"""
Demo Preparation Script - Golden Path Cheat Sheet Generator
============================================================
This script scans the synthetic data to find the best examples for demo presentations.

Author: QA Engineering Team
Date: December 23, 2025
"""

import pandas as pd
import os
from pathlib import Path


def find_golden_path_examples():
    """
    Scan synthetic data and find the perfect examples for demo scenarios.
    """
    
    # Determine paths
    base_dir = Path(__file__).parent.parent.parent
    shipments_path = base_dir / "data" / "synthetic" / "shipments.csv"
    rates_path = base_dir / "data" / "synthetic" / "rates.csv"
    
    # Verify files exist
    if not shipments_path.exists():
        print(f"❌ ERROR: Shipments file not found at {shipments_path}")
        return
    
    if not rates_path.exists():
        print(f"❌ ERROR: Rates file not found at {rates_path}")
        return
    
    # Load data
    print("📊 Loading synthetic data...\n")
    df_shipments = pd.read_csv(shipments_path)
    df_rates = pd.read_csv(rates_path)
    
    print("=" * 80)
    print("🎯 GOLDEN PATH DEMO CHEAT SHEET")
    print("=" * 80)
    print()
    
    # 1. Find a Delayed Shipment with High Risk
    print("1️⃣  DELAYED SHIPMENT WITH HIGH RISK (for Map Risk Demo)")
    print("-" * 80)
    delayed_high_risk = df_shipments[
        (df_shipments['Status'] == 'Delayed') & 
        (df_shipments['Risk_Factor_Log'].notna())
    ].copy()
    
    if not delayed_high_risk.empty:
        # Sort by Risk_Factor_Log if it's a string describing severity, or just pick first
        best_delayed = delayed_high_risk.iloc[0]
        print(f"   Shipment ID: {best_delayed['ShipmentID']}")
        print(f"   Status: {best_delayed['Status']}")
        print(f"   Risk Factor: {best_delayed['Risk_Factor_Log']}")
        print(f"   Risk Zone: {best_delayed['Risk_Zone']}")
        print(f"   Route: {best_delayed['Source']} → {best_delayed['Destination']}")
        print(f"   Carrier: {best_delayed['Carrier']}")
        print(f"   Mode: {best_delayed['Transport_Mode']}")
    else:
        print("   ⚠️  No delayed shipments with risk found!")
    
    print()
    
    # 2. Find a Reroutable Shipment (Delayed but NOT rerouted)
    print("2️⃣  REROUTABLE SHIPMENT (for AI Reroute Button Demo)")
    print("-" * 80)
    
    # Check if there's a 'Rerouted' column or similar
    reroute_columns = [col for col in df_shipments.columns if 'reroute' in col.lower()]
    
    if reroute_columns:
        # Assuming there's a column that tracks rerouting
        reroutable = df_shipments[
            (df_shipments['Status'] == 'Delayed') & 
            (df_shipments[reroute_columns[0]].isna() | (df_shipments[reroute_columns[0]] == False))
        ]
    else:
        # If no reroute column, just find delayed shipments
        reroutable = df_shipments[df_shipments['Status'] == 'Delayed']
    
    if not reroutable.empty:
        best_reroutable = reroutable.iloc[0]
        print(f"   Shipment ID: {best_reroutable['ShipmentID']}")
        print(f"   Status: {best_reroutable['Status']}")
        print(f"   Route: {best_reroutable['Source']} → {best_reroutable['Destination']}")
        print(f"   Carrier: {best_reroutable['Carrier']}")
        print(f"   ETA Original: {best_reroutable['ETA_Original']}")
        print(f"   ETA Current: {best_reroutable['ETA_Current']}")
    else:
        print("   ⚠️  No reroutable shipments found!")
    
    print()
    
    # 3. Find a Green Scenario (Sea mode with high weight)
    print("3️⃣  GREEN LOGISTICS SCENARIO (for CO2 Discussion)")
    print("-" * 80)
    sea_shipments = df_shipments[df_shipments['Transport_Mode'] == 'Sea'].copy()
    
    if not sea_shipments.empty:
        # Sort by weight to find high-weight shipments
        sea_shipments_sorted = sea_shipments.sort_values('Weight_Kg', ascending=False)
        best_green = sea_shipments_sorted.iloc[0]
        
        print(f"   Shipment ID: {best_green['ShipmentID']}")
        print(f"   Transport Mode: {best_green['Transport_Mode']}")
        print(f"   Weight: {best_green['Weight_Kg']:,.0f} kg")
        print(f"   CO2 Emissions: {best_green['CO2_Emissions_Kg']:,.2f} kg")
        print(f"   Route: {best_green['Source']} → {best_green['Destination']}")
        print(f"   Carrier: {best_green['Carrier']}")
        
        # Calculate what Air would have been
        air_estimate = best_green['Weight_Kg'] * 2.0  # Rough estimate
        savings = air_estimate - best_green['CO2_Emissions_Kg']
        print(f"   💡 CO2 Savings vs Air: ~{savings:,.2f} kg (approx)")
    else:
        print("   ⚠️  No Sea mode shipments found!")
    
    print()
    
    # 4. Find a valid Quote Scenario
    print("4️⃣  CHATBOT QUOTE SCENARIO (for Sales Demo)")
    print("-" * 80)
    
    # Find a route with multiple options
    route_counts = df_rates.groupby(['Origin', 'Destination']).size().reset_index(name='count')
    popular_routes = route_counts[route_counts['count'] > 1].sort_values('count', ascending=False)
    
    if not popular_routes.empty:
        best_route = popular_routes.iloc[0]
        origin = best_route['Origin']
        destination = best_route['Destination']
        
        print(f"   Origin: {origin}")
        print(f"   Destination: {destination}")
        print(f"   Available Options: {best_route['count']} carriers/modes")
        print()
        print("   💬 CHATBOT PROMPT TO USE:")
        print(f"   \"What are the shipping rates from {origin} to {destination}?\"")
        print()
        print("   Available Carriers & Modes:")
        route_options = df_rates[
            (df_rates['Origin'] == origin) & 
            (df_rates['Destination'] == destination)
        ]
        for idx, row in route_options.iterrows():
            print(f"      - {row['Carrier']}, {row['Mode']}: ${row['Base_Rate_Per_Kg']:.2f}/kg, {row['Transit_Time_Days']} days")
    else:
        # Just pick any route
        if not df_rates.empty:
            best_route = df_rates.iloc[0]
            print(f"   Origin: {best_route['Origin']}")
            print(f"   Destination: {best_route['Destination']}")
            print(f"   Mode: {best_route['Mode']}")
            print(f"   Carrier: {best_route['Carrier']}")
            print()
            print("   💬 CHATBOT PROMPT TO USE:")
            print(f"   \"What are the shipping rates from {best_route['Origin']} to {best_route['Destination']}?\"")
    
    print()
    print("=" * 80)
    print("📝 Copy these IDs and prompts to your post-it note!")
    print("=" * 80)
    print()
    
    # Summary for quick reference
    print("🎯 QUICK REFERENCE SUMMARY:")
    print("-" * 80)
    if not delayed_high_risk.empty:
        print(f"   Map Risk Demo: {delayed_high_risk.iloc[0]['ShipmentID']}")
    if not reroutable.empty:
        print(f"   AI Reroute Demo: {reroutable.iloc[0]['ShipmentID']}")
    if not sea_shipments.empty:
        print(f"   Green CO2 Demo: {sea_shipments_sorted.iloc[0]['ShipmentID']}")
    if not popular_routes.empty:
        print(f"   Quote Demo: {popular_routes.iloc[0]['Origin']} → {popular_routes.iloc[0]['Destination']}")
    print("=" * 80)
    print()
    print("✅ Demo prep complete! Good luck with your presentation! 🚀")
    print()


if __name__ == "__main__":
    try:
        find_golden_path_examples()
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
