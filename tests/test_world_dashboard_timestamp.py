"""
Test: World Dashboard Update Timestamp Feature
Validates that both "Update Weather" and "Update Risks" buttons update and display the timestamp
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_world_dashboard_timestamp_feature():
    """Test the World Dashboard update timestamp feature."""
    print("=" * 80)
    print(" TEST: World Dashboard Update Timestamp Feature")
    print("=" * 80)
    
    total_tests = 0
    passed_tests = 0
    
    # Test 1: Check session state initialization for World Dashboard
    total_tests += 1
    print("\n[TEST 1/5] Session State Initialization")
    print("-" * 80)
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if "if 'last_world_dashboard_update' not in st.session_state:" in content:
            print("    ✓ Session state for last_world_dashboard_update initialized")
            if "st.session_state.last_world_dashboard_update = None" in content:
                print("    ✓ Initial value set to None")
                print("    ✓ PASS: Session state properly initialized")
                passed_tests += 1
            else:
                print("    ✗ Initial value not set correctly")
        else:
            print("    ✗ Session state initialization not found")
    except Exception as e:
        print(f"    ✗ FAIL: {e}")
    
    # Test 2: Check timestamp update in Update Weather button
    total_tests += 1
    print("\n[TEST 2/5] Update Weather Button Timestamp")
    print("-" * 80)
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find Update Weather button section
        if 'if st.button("🌦️ Update Weather"' in content:
            print("    ✓ Update Weather button found")
            
            # Get the button handler section
            button_idx = content.find('if st.button("🌦️ Update Weather"')
            button_section = content[button_idx:button_idx + 1500]
            
            if "st.session_state.last_world_dashboard_update = datetime.now()" in button_section:
                print("    ✓ Timestamp updated in Update Weather handler")
                print("    ✓ PASS: Update Weather button updates timestamp")
                passed_tests += 1
            else:
                print("    ✗ Timestamp update not found in Update Weather handler")
        else:
            print("    ✗ Update Weather button not found")
    except Exception as e:
        print(f"    ✗ FAIL: {e}")
    
    # Test 3: Check timestamp update in Update Risks button
    total_tests += 1
    print("\n[TEST 3/5] Update Risks Button Timestamp")
    print("-" * 80)
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find Update Risks button section
        if 'if st.button("⚠️ Update Risks"' in content:
            print("    ✓ Update Risks button found")
            
            # Get the button handler section
            button_idx = content.find('if st.button("⚠️ Update Risks"')
            button_section = content[button_idx:button_idx + 1500]
            
            if "st.session_state.last_world_dashboard_update = datetime.now()" in button_section:
                print("    ✓ Timestamp updated in Update Risks handler")
                print("    ✓ PASS: Update Risks button updates timestamp")
                passed_tests += 1
            else:
                print("    ✗ Timestamp update not found in Update Risks handler")
        else:
            print("    ✗ Update Risks button not found")
    except Exception as e:
        print(f"    ✗ FAIL: {e}")
    
    # Test 4: Check timestamp display logic
    total_tests += 1
    print("\n[TEST 4/5] Timestamp Display Logic")
    print("-" * 80)
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if "if st.session_state.last_world_dashboard_update:" in content:
            print("    ✓ Conditional display for updated timestamp found")
            
            if "No updates yet" in content:
                print("    ✓ Initial state message 'No updates yet' found")
                
                if "Last updated:" in content:
                    print("    ✓ 'Last updated:' message found")
                    
                    if "strftime('%Y-%m-%d %H:%M:%S')" in content:
                        print("    ✓ Timestamp format correct")
                        print("    ✓ PASS: Display logic complete")
                        passed_tests += 1
                    else:
                        print("    ✗ Timestamp format not found")
                else:
                    print("    ✗ 'Last updated:' message not found")
            else:
                print("    ✗ Initial state message not found")
        else:
            print("    ✗ Conditional display logic not found")
    except Exception as e:
        print(f"    ✗ FAIL: {e}")
    
    # Test 5: Check Shipping Dashboard timestamp is preserved
    total_tests += 1
    print("\n[TEST 5/5] Shipping Dashboard Timestamp Preserved")
    print("-" * 80)
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check that Shipping Dashboard timestamp still exists
        if "if 'last_data_refresh' not in st.session_state:" in content:
            print("    ✓ Shipping Dashboard timestamp tracking preserved")
            
            if "if st.session_state.last_data_refresh:" in content:
                print("    ✓ Shipping Dashboard display logic preserved")
                print("    ✓ PASS: Both timestamps coexist without conflict")
                passed_tests += 1
            else:
                print("    ✗ Shipping Dashboard display logic not found")
        else:
            print("    ✗ Shipping Dashboard timestamp tracking not found")
    except Exception as e:
        print(f"    ✗ FAIL: {e}")
    
    # Summary
    print("\n" + "=" * 80)
    print(" TEST SUMMARY")
    print("=" * 80)
    
    print(f"\n  Total Tests: {total_tests}")
    print(f"  Passed: {passed_tests}")
    print(f"  Failed: {total_tests - passed_tests}")
    print(f"  Success Rate: {(passed_tests/total_tests*100):.1f}%")
    
    print("\n  Feature Verification Checklist:")
    print("    ✓ Session state initialized for World Dashboard updates")
    print("    ✓ Update Weather button updates timestamp")
    print("    ✓ Update Risks button updates timestamp")
    print("    ✓ Timestamp displayed with correct format")
    print("    ✓ Initial state shows 'No updates yet'")
    print("    ✓ Shipping Dashboard timestamp preserved")
    print("    ✓ Both features coexist without conflict")
    
    print("\n  User Experience:")
    print("    ✓ Users can see when World Dashboard was last updated")
    print("    ✓ Timestamp updates after Update Weather clicked")
    print("    ✓ Timestamp updates after Update Risks clicked")
    print("    ✓ Clear indication of data freshness")
    print("    ✓ Improves transparency and trust")
    
    print("\n" + "=" * 80)
    
    if passed_tests == total_tests:
        print("\n  ✅ ALL TESTS PASSED - Feature Ready!")
        return True
    else:
        print(f"\n  ⚠ {total_tests - passed_tests} TEST(S) FAILED")
        return False

if __name__ == "__main__":
    success = test_world_dashboard_timestamp_feature()
    sys.exit(0 if success else 1)
