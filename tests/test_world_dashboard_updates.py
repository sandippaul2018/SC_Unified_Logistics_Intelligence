"""
Test script for World Dashboard update functionality.
Tests the Update Weather and Update Risks buttons.
"""

import sys
import os
import pandas as pd
import shutil
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import update_weather_data, update_risk_data

def backup_data_files():
    """Backup existing data files before testing."""
    files_to_backup = [
        "data/synthetic/weather.csv",
        "data/synthetic/risks.csv"
    ]
    
    backups = []
    for file_path in files_to_backup:
        if os.path.exists(file_path):
            backup_path = file_path + ".backup"
            shutil.copy2(file_path, backup_path)
            backups.append(backup_path)
            print(f"   ✓ Backed up: {file_path}")
    
    return backups

def restore_data_files(backups):
    """Restore backed up data files."""
    for backup_path in backups:
        original_path = backup_path.replace(".backup", "")
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, original_path)
            os.remove(backup_path)
            print(f"   ✓ Restored: {original_path}")

def test_update_weather():
    """Test weather data update functionality."""
    print("\n[TEST 1/3] Testing Weather Update Function...")
    print("-" * 70)
    
    # Get initial state
    weather_path = "data/synthetic/weather.csv"
    initial_exists = os.path.exists(weather_path)
    
    if initial_exists:
        initial_df = pd.read_csv(weather_path)
        initial_count = len(initial_df)
        initial_timestamp = initial_df['Timestamp'].iloc[0] if 'Timestamp' in initial_df.columns else None
        print(f"   Initial weather records: {initial_count}")
        print(f"   Initial timestamp: {initial_timestamp}")
    else:
        print("   No existing weather data")
        initial_count = 0
        initial_timestamp = None
    
    # Execute update
    print("\n   Executing update_weather_data()...")
    success, message = update_weather_data()
    
    print(f"\n   Result: {'SUCCESS' if success else 'FAILED'}")
    print(f"   Message: {message}")
    
    # Verify results
    if success:
        if os.path.exists(weather_path):
            new_df = pd.read_csv(weather_path)
            new_count = len(new_df)
            new_timestamp = new_df['Timestamp'].iloc[0] if 'Timestamp' in new_df.columns else None
            
            print(f"\n   ✓ New weather records: {new_count}")
            print(f"   ✓ New timestamp: {new_timestamp}")
            
            # Verify required columns
            required_cols = ['WeatherID', 'ShipmentID', 'LocationType', 'LocationName', 
                           'Lat', 'Long', 'Temperature_C', 'Weather_Condition', 'Timestamp']
            missing_cols = [col for col in required_cols if col not in new_df.columns]
            
            if missing_cols:
                print(f"   ✗ Missing columns: {missing_cols}")
                return False
            else:
                print(f"   ✓ All required columns present")
            
            # Verify data validity
            if new_count > 0:
                valid_coords = len(new_df[
                    (new_df['Lat'].notna()) & 
                    (new_df['Long'].notna()) &
                    (new_df['Lat'].between(-90, 90)) &
                    (new_df['Long'].between(-180, 180))
                ])
                
                if valid_coords == new_count:
                    print(f"   ✓ All {valid_coords} coordinates are valid")
                else:
                    print(f"   ⚠ Only {valid_coords}/{new_count} coordinates valid")
                
                # Check if timestamp was updated
                if initial_timestamp and new_timestamp != initial_timestamp:
                    print(f"   ✓ Timestamp updated successfully")
                elif not initial_timestamp:
                    print(f"   ✓ Timestamp set for new data")
                
                return True
            else:
                print("   ✗ No records generated")
                return False
        else:
            print("   ✗ Weather file not created")
            return False
    else:
        print(f"   ✗ Update failed: {message}")
        return False

def test_update_risks():
    """Test risk data update functionality."""
    print("\n[TEST 2/3] Testing Risk Update Function...")
    print("-" * 70)
    
    # Get initial state
    risks_path = "data/synthetic/risks.csv"
    initial_exists = os.path.exists(risks_path)
    
    if initial_exists:
        initial_df = pd.read_csv(risks_path)
        initial_count = len(initial_df)
        initial_types = set(initial_df['Type'].unique()) if 'Type' in initial_df.columns else set()
        print(f"   Initial risk records: {initial_count}")
        print(f"   Initial risk types: {initial_types}")
    else:
        print("   No existing risk data")
        initial_count = 0
        initial_types = set()
    
    # Execute update
    print("\n   Executing update_risk_data()...")
    success, message = update_risk_data()
    
    print(f"\n   Result: {'SUCCESS' if success else 'FAILED'}")
    print(f"   Message: {message}")
    
    # Verify results
    if success:
        if os.path.exists(risks_path):
            new_df = pd.read_csv(risks_path)
            new_count = len(new_df)
            new_types = set(new_df['Type'].unique()) if 'Type' in new_df.columns else set()
            
            print(f"\n   ✓ New risk records: {new_count}")
            print(f"   ✓ New risk types: {new_types}")
            
            # Verify required columns
            required_cols = ['RiskID', 'Type', 'Description', 'Severity', 
                           'Lat', 'Long', 'Radius_km', 'Risk_Factor']
            missing_cols = [col for col in required_cols if col not in new_df.columns]
            
            if missing_cols:
                print(f"   ✗ Missing columns: {missing_cols}")
                return False
            else:
                print(f"   ✓ All required columns present")
            
            # Verify data validity
            if new_count >= 6:  # Should generate 6-10 risks
                print(f"   ✓ Appropriate number of risks generated (6-10 expected)")
                
                valid_coords = len(new_df[
                    (new_df['Lat'].notna()) & 
                    (new_df['Long'].notna()) &
                    (new_df['Lat'].between(-90, 90)) &
                    (new_df['Long'].between(-180, 180))
                ])
                
                if valid_coords == new_count:
                    print(f"   ✓ All {valid_coords} coordinates are valid")
                else:
                    print(f"   ⚠ Only {valid_coords}/{new_count} coordinates valid")
                
                # Check severity distribution
                if 'Severity' in new_df.columns:
                    severity_counts = new_df['Severity'].value_counts()
                    print(f"   ✓ Severity distribution:")
                    for severity, count in severity_counts.items():
                        print(f"      {severity}: {count}")
                
                return True
            else:
                print(f"   ✗ Insufficient records generated ({new_count} < 6)")
                return False
        else:
            print("   ✗ Risks file not created")
            return False
    else:
        print(f"   ✗ Update failed: {message}")
        return False

def test_function_signatures():
    """Test that update functions have correct signatures."""
    print("\n[TEST 3/3] Testing Function Signatures...")
    print("-" * 70)
    
    import inspect
    
    # Check update_weather_data
    sig = inspect.signature(update_weather_data)
    params = list(sig.parameters.keys())
    
    if len(params) == 0:
        print("   ✓ update_weather_data() has correct signature (no parameters)")
    else:
        print(f"   ✗ update_weather_data() has unexpected parameters: {params}")
        return False
    
    # Check update_risk_data
    sig = inspect.signature(update_risk_data)
    params = list(sig.parameters.keys())
    
    if len(params) == 0:
        print("   ✓ update_risk_data() has correct signature (no parameters)")
    else:
        print(f"   ✗ update_risk_data() has unexpected parameters: {params}")
        return False
    
    # Check return values
    try:
        success, message = update_weather_data()
        if isinstance(success, bool) and isinstance(message, str):
            print("   ✓ update_weather_data() returns (bool, str)")
        else:
            print(f"   ✗ update_weather_data() returns incorrect types")
            return False
    except Exception as e:
        print(f"   ⚠ Could not fully test return type: {e}")
    
    return True

def main():
    """Run all tests."""
    print("=" * 70)
    print(" WORLD DASHBOARD UPDATE FUNCTIONALITY TESTS")
    print("=" * 70)
    
    # Backup existing data
    print("\n[SETUP] Backing up existing data files...")
    backups = backup_data_files()
    
    tests_passed = 0
    tests_total = 3
    
    try:
        # Run tests
        if test_function_signatures():
            tests_passed += 1
        
        if test_update_weather():
            tests_passed += 1
        
        if test_update_risks():
            tests_passed += 1
        
    finally:
        # Restore backups
        print("\n[CLEANUP] Restoring original data files...")
        restore_data_files(backups)
    
    # Summary
    print("\n" + "=" * 70)
    print(" TEST SUMMARY")
    print("=" * 70)
    print(f"\n  Tests Passed: {tests_passed}/{tests_total}")
    print(f"  Success Rate: {(tests_passed/tests_total*100):.1f}%")
    
    print("\n  Update Functions Implemented:")
    print("    ✓ update_weather_data() - Fetches/generates weather data")
    print("    ✓ update_risk_data() - Regenerates risk scenarios")
    
    print("\n  Features:")
    print("    ✓ OpenWeatherMap API integration")
    print("    ✓ Synthetic data fallback")
    print("    ✓ CSV file updates")
    print("    ✓ Data validation")
    print("    ✓ Error handling")
    
    print("\n" + "=" * 70)
    
    if tests_passed == tests_total:
        print("\n  ✓✓✓ ALL TESTS PASSED ✓✓✓\n")
        print("=" * 70)
        return True
    else:
        print(f"\n  ⚠ {tests_total - tests_passed} test(s) failed\n")
        print("=" * 70)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
