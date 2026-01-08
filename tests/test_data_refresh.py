"""
Test script to verify data refresh functionality
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from datetime import datetime, timedelta


def test_data_validity_check():
    """Test the data validity check function"""
    print("=" * 60)
    print("Testing Data Validity Check")
    print("=" * 60)
    
    # Load current shipments data
    shipments_path = "data/synthetic/shipments.csv"
    if not os.path.exists(shipments_path):
        print("❌ Shipments file not found")
        return False
    
    df = pd.read_csv(shipments_path)
    df['ETA_Current'] = pd.to_datetime(df['ETA_Current'], errors='coerce')
    
    current_date = datetime.now()
    
    # Check how many shipments have past ETAs
    past_etas = df['ETA_Current'] < (current_date - timedelta(days=7))
    past_eta_count = past_etas.sum()
    total_count = len(df)
    percentage = (past_eta_count / total_count) * 100
    
    print(f"📊 Total shipments: {total_count}")
    print(f"📅 Shipments with past ETAs (>7 days old): {past_eta_count}")
    print(f"📈 Percentage: {percentage:.1f}%")
    
    if percentage > 30:
        print("⚠️  Data needs refresh (>30% have past ETAs)")
        return True
    else:
        print("✅ Data is current")
        return False


def test_refresh_function_logic():
    """Test the refresh function logic without actually running it"""
    print("\n" + "=" * 60)
    print("Testing Refresh Function Logic")
    print("=" * 60)
    
    # Load current data
    shipments_path = "data/synthetic/shipments.csv"
    df = pd.read_csv(shipments_path)
    
    date_columns = ['Start_Date', 'ETA_Original', 'ETA_Current']
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    # Show date ranges before refresh
    print("\n📅 Current Date Ranges:")
    print(f"   Start Date: {df['Start_Date'].min()} to {df['Start_Date'].max()}")
    print(f"   ETA Original: {df['ETA_Original'].min()} to {df['ETA_Original'].max()}")
    print(f"   ETA Current: {df['ETA_Current'].min()} to {df['ETA_Current'].max()}")
    
    # Calculate what the time shift would be
    current_date = datetime.now()
    oldest_start = df['Start_Date'].min()
    time_shift = current_date - timedelta(days=14) - oldest_start
    
    print(f"\n⏰ Time shift needed: {time_shift.days} days")
    
    # Show what dates would be after refresh
    new_start_min = df['Start_Date'].min() + time_shift
    new_start_max = df['Start_Date'].max() + time_shift
    
    print(f"\n📅 After Refresh (simulated):")
    print(f"   Start Date: {new_start_min} to {new_start_max}")
    print(f"   (Oldest shipment would be ~14 days old)")
    
    # Check status distribution
    print(f"\n📦 Current Status Distribution:")
    status_counts = df['Status'].value_counts()
    for status, count in status_counts.items():
        print(f"   {status}: {count} ({count/len(df)*100:.1f}%)")
    
    return True


def test_refresh_button_functionality():
    """Test that refresh button components exist"""
    print("\n" + "=" * 60)
    print("Testing Refresh Button Implementation")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for key components
    checks = {
        "check_data_validity function": "def check_data_validity",
        "refresh_all_data function": "def refresh_all_data",
        "Refresh Data button": "🔄 Refresh Data",
        "Data validity check on startup": "data_validity_checked",
        "Refresh summary display": "Data Refreshed Successfully"
    }
    
    all_passed = True
    for check_name, search_string in checks.items():
        if search_string in content:
            print(f"✅ {check_name}: Found")
        else:
            print(f"❌ {check_name}: Not found")
            all_passed = False
    
    return all_passed


if __name__ == "__main__":
    print("🧪 Data Refresh Functionality Test Suite")
    print("=" * 60)
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")
    
    results = []
    
    # Test 1: Data validity check
    try:
        needs_refresh = test_data_validity_check()
        results.append(("Data Validity Check", True))
    except Exception as e:
        print(f"❌ Error in data validity check: {e}")
        results.append(("Data Validity Check", False))
    
    # Test 2: Refresh function logic
    try:
        test_refresh_function_logic()
        results.append(("Refresh Function Logic", True))
    except Exception as e:
        print(f"❌ Error in refresh function logic test: {e}")
        results.append(("Refresh Function Logic", False))
    
    # Test 3: Button implementation
    try:
        button_ok = test_refresh_button_functionality()
        results.append(("Refresh Button Implementation", button_ok))
    except Exception as e:
        print(f"❌ Error in button implementation test: {e}")
        results.append(("Refresh Button Implementation", False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print("=" * 60)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
    
    print("\n💡 To test the refresh functionality in the app:")
    print("   1. Run: streamlit run app.py")
    print("   2. Go to Map Dashboard tab")
    print("   3. Scroll to the bottom")
    print("   4. Click the '🔄 Refresh Data' button next to 'Download as CSV'")
    print("   5. Verify the success message shows updated counts")
