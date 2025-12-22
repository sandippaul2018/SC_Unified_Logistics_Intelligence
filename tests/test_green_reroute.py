"""
Test Green Reroute Feature - Two Option Decision Making
Tests the upgraded AI Reroute with Expedite (Air) vs Eco-Route (Sea) options.
"""

import pandas as pd
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("GREEN REROUTE FEATURE VALIDATION")
print("=" * 70)

# ===================================================================
# Test 1: Import Helper Function
# ===================================================================
print("\n[Test 1] Importing calculate_reroute_options function...")
try:
    from app import calculate_reroute_options
    print("✅ PASSED: Function imported successfully")
except ImportError as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# ===================================================================
# Test 2: Load Shipments Data
# ===================================================================
print("\n[Test 2] Loading shipments data...")
csv_path = project_root / "data" / "synthetic" / "shipments.csv"

if not csv_path.exists():
    print(f"❌ FAILED: CSV not found at {csv_path}")
    sys.exit(1)

df = pd.read_csv(csv_path)
print(f"✅ PASSED: Loaded {len(df)} shipments")

# ===================================================================
# Test 3: Validate Green Logistics Columns
# ===================================================================
print("\n[Test 3] Validating green logistics columns...")
required_cols = ['Transport_Mode', 'Weight_Kg', 'CO2_Emissions_Kg']
missing = [col for col in required_cols if col not in df.columns]

if missing:
    print(f"❌ FAILED: Missing columns: {missing}")
    sys.exit(1)

print(f"✅ PASSED: All green logistics columns present")

# ===================================================================
# Test 4: Test Reroute Options Calculation
# ===================================================================
print("\n[Test 4] Testing reroute options calculation...")

# Select a sample shipment with green data
sample_ship = df.iloc[0]
current_date = datetime.now()

try:
    options = calculate_reroute_options(sample_ship, current_date)
    
    # Validate structure
    assert 'expedite' in options, "Missing 'expedite' option"
    assert 'eco' in options, "Missing 'eco' option"
    
    exp = options['expedite']
    eco = options['eco']
    
    # Validate expedite option
    assert exp['mode'] == 'Air', f"Expected Air mode, got {exp['mode']}"
    assert exp['mode_emoji'] == '✈️', f"Expected ✈️ emoji, got {exp['mode_emoji']}"
    assert isinstance(exp['eta'], datetime), "ETA should be datetime"
    assert exp['co2_kg'] > sample_ship.get('CO2_Emissions_Kg', 0), "Air CO2 should be higher"
    assert exp['cost_usd'] > 1000, "Air cost should be high"
    
    # Validate eco option
    assert eco['mode'] == 'Sea', f"Expected Sea mode, got {eco['mode']}"
    assert eco['mode_emoji'] == '🚢', f"Expected 🚢 emoji, got {eco['mode_emoji']}"
    assert isinstance(eco['eta'], datetime), "ETA should be datetime"
    assert eco['co2_kg'] < exp['co2_kg'], "Sea CO2 should be lower than Air"
    assert eco['cost_usd'] < exp['cost_usd'], "Sea cost should be lower than Air"
    
    print("✅ PASSED: Reroute options calculated correctly")
    print(f"   - Expedite: {exp['mode']} | ETA: {exp['eta'].strftime('%Y-%m-%d')} | CO2: {exp['co2_kg']:.0f} kg | Cost: ${exp['cost_usd']:.0f}")
    print(f"   - Eco-Route: {eco['mode']} | ETA: {eco['eta'].strftime('%Y-%m-%d')} | CO2: {eco['co2_kg']:.0f} kg | Cost: ${eco['cost_usd']:.0f}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ===================================================================
# Test 5: Validate ETA Logic
# ===================================================================
print("\n[Test 5] Validating ETA logic...")

try:
    # Expedite should be 2 days from now
    expected_expedite_eta = current_date + timedelta(days=2)
    eta_diff_exp = abs((exp['eta'] - expected_expedite_eta).total_seconds())
    
    # Eco should be 7 days from now
    expected_eco_eta = current_date + timedelta(days=7)
    eta_diff_eco = abs((eco['eta'] - expected_eco_eta).total_seconds())
    
    assert eta_diff_exp < 60, f"Expedite ETA mismatch: expected {expected_expedite_eta}, got {exp['eta']}"
    assert eta_diff_eco < 60, f"Eco ETA mismatch: expected {expected_eco_eta}, got {eco['eta']}"
    
    print("✅ PASSED: ETA calculations correct")
    print(f"   - Expedite ETA: {exp['eta'].strftime('%Y-%m-%d %H:%M')}")
    print(f"   - Eco ETA: {eco['eta'].strftime('%Y-%m-%d %H:%M')}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# ===================================================================
# Test 6: Validate CO2 Multipliers
# ===================================================================
print("\n[Test 6] Validating CO2 emission multipliers...")

current_co2 = sample_ship.get('CO2_Emissions_Kg', 10000)

try:
    # Expedite should be ~50x current CO2
    expected_exp_co2 = current_co2 * 50
    co2_ratio_exp = exp['co2_kg'] / expected_exp_co2
    
    # Eco should be ~1.1x current CO2
    expected_eco_co2 = current_co2 * 1.1
    co2_ratio_eco = eco['co2_kg'] / expected_eco_co2
    
    assert 0.95 < co2_ratio_exp < 1.05, f"Expedite CO2 ratio off: {co2_ratio_exp}"
    assert 0.95 < co2_ratio_eco < 1.05, f"Eco CO2 ratio off: {co2_ratio_eco}"
    
    print("✅ PASSED: CO2 multipliers correct")
    print(f"   - Current CO2: {current_co2:.0f} kg")
    print(f"   - Expedite CO2: {exp['co2_kg']:.0f} kg (50x multiplier)")
    print(f"   - Eco CO2: {eco['co2_kg']:.0f} kg (1.1x multiplier)")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# ===================================================================
# Test 7: Validate Cost Logic
# ===================================================================
print("\n[Test 7] Validating cost calculations...")

current_weight = sample_ship.get('Weight_Kg', 15000)

try:
    # Expedite: $5000 base + $0.30 per kg
    expected_exp_cost = 5000 + (current_weight * 0.3)
    cost_diff_exp = abs(exp['cost_usd'] - expected_exp_cost)
    
    # Eco: $500 base + $0.02 per kg
    expected_eco_cost = 500 + (current_weight * 0.02)
    cost_diff_eco = abs(eco['cost_usd'] - expected_eco_cost)
    
    assert cost_diff_exp < 10, f"Expedite cost mismatch: {cost_diff_exp}"
    assert cost_diff_eco < 10, f"Eco cost mismatch: {cost_diff_eco}"
    
    print("✅ PASSED: Cost calculations correct")
    print(f"   - Weight: {current_weight:.0f} kg")
    print(f"   - Expedite Cost: ${exp['cost_usd']:.2f}")
    print(f"   - Eco Cost: ${eco['cost_usd']:.2f}")
    print(f"   - Cost Savings (Eco): ${exp['cost_usd'] - eco['cost_usd']:.2f}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# ===================================================================
# Test 8: Test Multiple Shipments
# ===================================================================
print("\n[Test 8] Testing reroute options for multiple shipments...")

sample_shipments = df.head(5)
all_valid = True

for idx, ship in sample_shipments.iterrows():
    try:
        opts = calculate_reroute_options(ship, current_date)
        
        # Quick validation
        assert opts['expedite']['mode'] == 'Air'
        assert opts['eco']['mode'] == 'Sea'
        assert opts['expedite']['co2_kg'] > opts['eco']['co2_kg']
        assert opts['expedite']['cost_usd'] > opts['eco']['cost_usd']
        
    except Exception as e:
        print(f"❌ FAILED for {ship['ShipmentID']}: {e}")
        all_valid = False
        break

if all_valid:
    print(f"✅ PASSED: All {len(sample_shipments)} test shipments validated")

# ===================================================================
# Test 9: Validate App.py Syntax
# ===================================================================
print("\n[Test 9] Validating app.py syntax...")

try:
    import py_compile
    app_path = project_root / "app.py"
    py_compile.compile(str(app_path), doraise=True)
    print("✅ PASSED: app.py syntax valid")
except py_compile.PyCompileError as e:
    print(f"❌ FAILED: Syntax error in app.py")
    print(e)
    sys.exit(1)

# ===================================================================
# Test 10: Validate Business Logic
# ===================================================================
print("\n[Test 10] Validating business logic rules...")

try:
    # Rule 1: Air is always faster than Sea
    assert exp['eta'] < eco['eta'], "Air should arrive before Sea"
    
    # Rule 2: Air has higher emissions than Sea
    assert exp['co2_kg'] > eco['co2_kg'], "Air should have higher emissions"
    
    # Rule 3: Air costs more than Sea
    assert exp['cost_usd'] > eco['cost_usd'], "Air should cost more"
    
    # Rule 4: Both options are future dates
    assert exp['eta'] > current_date, "Expedite ETA should be in future"
    assert eco['eta'] > current_date, "Eco ETA should be in future"
    
    # Rule 5: Reasonable time difference (Air 2 days, Sea 7 days)
    time_diff_days = (eco['eta'] - exp['eta']).days
    assert 4 <= time_diff_days <= 6, f"Time difference should be ~5 days, got {time_diff_days}"
    
    print("✅ PASSED: All business logic rules validated")
    print(f"   - Time difference: {time_diff_days} days")
    print(f"   - CO2 difference: {exp['co2_kg'] - eco['co2_kg']:.0f} kg")
    print(f"   - Cost difference: ${exp['cost_usd'] - eco['cost_usd']:.2f}")

except AssertionError as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# ===================================================================
# FINAL SUMMARY
# ===================================================================
print("\n" + "=" * 70)
print("✅ ALL TESTS PASSED - GREEN REROUTE FEATURE VALIDATED")
print("=" * 70)
print("\n📊 Summary:")
print(f"   - Function: calculate_reroute_options() working correctly")
print(f"   - Expedite (Air): 2 days, 50x CO2, high cost")
print(f"   - Eco-Route (Sea): 7 days, 1.1x CO2, low cost")
print(f"   - Business logic: All rules validated")
print(f"   - Syntax: app.py compiles successfully")
print("\n🚀 Ready to test in Streamlit app!")
print("   Run: streamlit run app.py")
print("   Test: Select a delayed shipment → Generate AI Reroute → See 2 options")
print("=" * 70)
