"""
Lane Utilization Data Generator
================================
Author: AI Data Engineer
Date: January 20, 2026

Purpose: Generate synthetic lane utilization data for dynamic baseline calculation.

This script creates a CSV file with 50 rows of lane utilization metrics,
using actual origin-destination pairs from rates.csv and realistic capacity/demand metrics.

Output: data/synthetic/lane_utilization.csv
Columns: Origin, Destination, Mode, Current_Capacity_Pct, Demand_Index
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# Set random seed for reproducibility
np.random.seed(42)

def load_lane_data_from_rates():
    """Extract unique lane combinations from rates.csv"""
    rates_file = os.path.join("data", "synthetic", "rates.csv")
    
    if not os.path.exists(rates_file):
        raise FileNotFoundError(f"rates.csv not found at {rates_file}")
    
    # Load rates data
    rates_df = pd.read_csv(rates_file)
    
    # Extract unique lane combinations (Origin, Destination, Mode)
    lanes = rates_df[['Origin', 'Destination', 'Mode']].drop_duplicates().reset_index(drop=True)
    
    return lanes

def generate_utilization_data():
    """Generate lane utilization CSV with 50 rows"""
    
    # Load existing lanes from rates.csv
    lanes = load_lane_data_from_rates()
    
    # If we have more than 50 lanes, randomly sample 50
    if len(lanes) > 50:
        lanes = lanes.sample(n=50, random_state=42).reset_index(drop=True)
    
    # If we have fewer than 50 lanes, duplicate some rows and add variance
    while len(lanes) < 50:
        additional_rows = lanes.sample(n=min(50 - len(lanes), len(lanes)), random_state=42)
        lanes = pd.concat([lanes, additional_rows], ignore_index=True)
    
    # Trim to exactly 50 rows
    lanes = lanes.head(50).reset_index(drop=True)
    
    # Generate capacity and demand metrics
    # Current_Capacity_Pct: percentage of lane capacity currently in use (0.4 to 0.95)
    lanes['Current_Capacity_Pct'] = np.random.uniform(0.4, 0.95, size=len(lanes))
    
    # Demand_Index: relative demand multiplier (1.0 to 1.5)
    # Higher values indicate stronger demand compared to baseline
    lanes['Demand_Index'] = np.random.uniform(1.0, 1.5, size=len(lanes))
    
    # Round numerical columns for cleaner output
    lanes['Current_Capacity_Pct'] = lanes['Current_Capacity_Pct'].round(4)
    lanes['Demand_Index'] = lanes['Demand_Index'].round(4)
    
    # Create output directory if it doesn't exist
    output_dir = os.path.join("data", "synthetic")
    os.makedirs(output_dir, exist_ok=True)
    
    # Write to CSV (overwrite if exists)
    output_file = os.path.join(output_dir, "lane_utilization.csv")
    lanes.to_csv(output_file, index=False)
    
    print(f"✓ Lane utilization data generated successfully")
    print(f"  Output file: {output_file}")
    print(f"  Rows generated: {len(lanes)}")
    print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nData Preview:")
    print(lanes.head(10).to_string(index=False))
    
    return lanes

if __name__ == "__main__":
    try:
        generate_utilization_data()
    except Exception as e:
        print(f"✗ Error generating lane utilization data: {str(e)}")
        raise
