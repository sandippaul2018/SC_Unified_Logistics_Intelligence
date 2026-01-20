"""
Test script for World Dashboard functionality.
"""

import sys
import os
import pandas as pd

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import load_weather, load_risks

def test_world_dashboard_data():
    """Test that weather and risks data can be loaded."""
    print("Testing World Dashboard Data Loading...")
    print("=" * 60)
    
    # Test weather data
    print("\n1. Loading Weather Data...")
    weather_df = load_weather()
    
    if not weather_df.empty:
        print(f"   ✓ Weather data loaded: {len(weather_df)} records")
        print(f"   ✓ Columns: {list(weather_df.columns)}")
        
        # Check required columns
        required_cols = ['Lat', 'Long', 'Weather_Condition', 'Temperature_C']
        missing_cols = [col for col in required_cols if col not in weather_df.columns]
        
        if missing_cols:
            print(f"   ⚠ Missing columns: {missing_cols}")
        else:
            print(f"   ✓ All required columns present")
            
        # Show sample data
        print(f"\n   Sample weather data:")
        print(weather_df.head(3).to_string(index=False))
    else:
        print("   ✗ No weather data loaded")
    
    # Test risks data
    print("\n2. Loading Risks Data...")
    risks_df = load_risks()
    
    if not risks_df.empty:
        print(f"   ✓ Risks data loaded: {len(risks_df)} records")
        print(f"   ✓ Columns: {list(risks_df.columns)}")
        
        # Check required columns
        required_cols = ['Lat', 'Long', 'Type', 'Severity']
        missing_cols = [col for col in required_cols if col not in risks_df.columns]
        
        if missing_cols:
            print(f"   ⚠ Missing columns: {missing_cols}")
        else:
            print(f"   ✓ All required columns present")
            
        # Show sample data
        print(f"\n   Sample risks data:")
        print(risks_df.head(3).to_string(index=False))
        
        # Count by severity
        if 'Severity' in risks_df.columns:
            print(f"\n   Risk severity distribution:")
            severity_counts = risks_df['Severity'].value_counts()
            for severity, count in severity_counts.items():
                print(f"      {severity}: {count}")
    else:
        print("   ✗ No risks data loaded")
    
    # Test coordinate validity
    print("\n3. Validating Coordinates...")
    
    valid_weather = 0
    if not weather_df.empty and 'Lat' in weather_df.columns and 'Long' in weather_df.columns:
        valid_weather = len(weather_df[
            (weather_df['Lat'].notna()) & 
            (weather_df['Long'].notna()) &
            (weather_df['Lat'].between(-90, 90)) &
            (weather_df['Long'].between(-180, 180))
        ])
        print(f"   ✓ Valid weather coordinates: {valid_weather}/{len(weather_df)}")
    
    valid_risks = 0
    if not risks_df.empty and 'Lat' in risks_df.columns and 'Long' in risks_df.columns:
        valid_risks = len(risks_df[
            (risks_df['Lat'].notna()) & 
            (risks_df['Long'].notna()) &
            (risks_df['Lat'].between(-90, 90)) &
            (risks_df['Long'].between(-180, 180))
        ])
        print(f"   ✓ Valid risk coordinates: {valid_risks}/{len(risks_df)}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary:")
    print(f"  Weather Records: {len(weather_df)}")
    print(f"  Risk Zones: {len(risks_df)}")
    print(f"  Total Map Markers: {valid_weather + valid_risks}")
    print("=" * 60)
    
    if not weather_df.empty and not risks_df.empty:
        print("\n✓ World Dashboard data validation PASSED")
        return True
    else:
        print("\n✗ World Dashboard data validation FAILED")
        return False

if __name__ == "__main__":
    success = test_world_dashboard_data()
    sys.exit(0 if success else 1)
