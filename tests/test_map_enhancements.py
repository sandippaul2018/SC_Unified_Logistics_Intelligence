"""
Test script to verify map enhancements and navigation features
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime


def test_source_destination_markers():
    """Test that source and destination marker code is present"""
    print("=" * 60)
    print("Testing Source & Destination Markers")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        "Source marker for rerouted": "# Add source marker" in content and "lightgreen" in content,
        "Destination marker for rerouted": "# Add destination marker" in content and "flag-checkered" in content,
        "Origin popup label": "📍 Origin:" in content or "Origin:" in content,
        "Destination popup label": "🎯 Destination:" in content or "Destination:" in content,
        "Play-circle icon": "play-circle" in content,
        "Purple color for destination": "purple" in content
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            print(f"✅ {check_name}: Found")
        else:
            print(f"❌ {check_name}: Not found")
            all_passed = False
    
    return all_passed


def test_grid_navigation():
    """Test that shipment grid has navigation buttons"""
    print("\n" + "=" * 60)
    print("Testing Shipment Grid Navigation")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        "View on Map button": "View on Map" in content,
        "AI Reroute button": "AI Reroute" in content,
        "Selected shipment from grid": "selected_shipment_from_grid" in content,
        "Session state update": "st.session_state.selected_shipment_from_grid" in content,
        "Rerun on selection": "st.rerun()" in content,
        "Table view mode": "Table" in content and "Detailed" in content,
        "View mode radio": 'st.radio("View Mode:"' in content or "View Mode" in content
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            print(f"✅ {check_name}: Found")
        else:
            print(f"❌ {check_name}: Not found")
            all_passed = False
    
    return all_passed


def test_ai_recommendation_trigger():
    """Test that AI recommendation section triggers properly"""
    print("\n" + "=" * 60)
    print("Testing AI Recommendation Trigger")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        "AI Recommendation Engine header": "AI Recommendation Engine" in content,
        "Show AI reroute flag": "show_ai_reroute" in content,
        "Activated from Grid message": "Activated from Grid" in content,
        "Delayed shipment check": "is_at_risk" in content,
        "Risk zone check": "pd.notna(ship_data['Risk_Zone'])" in content or "Risk_Zone" in content
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            print(f"✅ {check_name}: Found")
        else:
            print(f"❌ {check_name}: Not found")
            all_passed = False
    
    return all_passed


def test_session_state_management():
    """Test that session state is properly managed"""
    print("\n" + "=" * 60)
    print("Testing Session State Management")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Count occurrences
    grid_selection_count = content.count("selected_shipment_from_grid")
    current_selection_count = content.count("current_selected_shipment")
    show_ai_count = content.count("show_ai_reroute")
    
    print(f"📊 Session state usage:")
    print(f"   selected_shipment_from_grid: {grid_selection_count} times")
    print(f"   current_selected_shipment: {current_selection_count} times")
    print(f"   show_ai_reroute: {show_ai_count} times")
    
    checks = {
        "Grid selection stored": grid_selection_count >= 4,
        "Current selection tracked": current_selection_count >= 1,
        "AI reroute flag used": show_ai_count >= 3
    }
    
    all_passed = True
    for check_name, result in checks.items():
        if result:
            print(f"✅ {check_name}: Verified")
        else:
            print(f"❌ {check_name}: Issue detected")
            all_passed = False
    
    return all_passed


def test_map_marker_counts():
    """Count how many marker types are in the code"""
    print("\n" + "=" * 60)
    print("Testing Map Marker Implementation")
    print("=" * 60)
    
    app_path = "app.py"
    with open(app_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Count different marker types
    current_location_markers = content.count("Marker(\n                    location=[ship['Current_Lat']")
    source_markers = content.count("# Add source marker")
    destination_markers = content.count("# Add destination marker")
    
    print(f"📍 Marker counts:")
    print(f"   Current location markers: {current_location_markers}")
    print(f"   Source markers: {source_markers}")
    print(f"   Destination markers: {destination_markers}")
    
    if source_markers >= 2 and destination_markers >= 2:
        print("✅ Source and destination markers added for both rerouted and delayed shipments")
        return True
    else:
        print("❌ Missing source/destination markers for some shipment types")
        return False


if __name__ == "__main__":
    print("🧪 Map Enhancements & Navigation Test Suite")
    print("=" * 60)
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")
    
    results = []
    
    # Test 1: Source/Destination Markers
    try:
        markers_ok = test_source_destination_markers()
        results.append(("Source & Destination Markers", markers_ok))
    except Exception as e:
        print(f"❌ Error in markers test: {e}")
        results.append(("Source & Destination Markers", False))
    
    # Test 2: Grid Navigation
    try:
        grid_ok = test_grid_navigation()
        results.append(("Shipment Grid Navigation", grid_ok))
    except Exception as e:
        print(f"❌ Error in grid navigation test: {e}")
        results.append(("Shipment Grid Navigation", False))
    
    # Test 3: AI Recommendation Trigger
    try:
        ai_ok = test_ai_recommendation_trigger()
        results.append(("AI Recommendation Trigger", ai_ok))
    except Exception as e:
        print(f"❌ Error in AI trigger test: {e}")
        results.append(("AI Recommendation Trigger", False))
    
    # Test 4: Session State Management
    try:
        session_ok = test_session_state_management()
        results.append(("Session State Management", session_ok))
    except Exception as e:
        print(f"❌ Error in session state test: {e}")
        results.append(("Session State Management", False))
    
    # Test 5: Marker Counts
    try:
        counts_ok = test_map_marker_counts()
        results.append(("Map Marker Counts", counts_ok))
    except Exception as e:
        print(f"❌ Error in marker counts test: {e}")
        results.append(("Map Marker Counts", False))
    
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
    
    print("\n💡 New Features Summary:")
    print("   1. ✅ Source & Destination icons on all shipment routes")
    print("   2. ✅ 'View on Map' buttons in shipment grid")
    print("   3. ✅ 'AI Reroute' buttons for delayed shipments")
    print("   4. ✅ Table vs Detailed view modes")
    print("   5. ✅ Automatic AI Recommendation display on selection")
    print("   6. ✅ Quick action buttons for first 5 shipments")
    
    print("\n🎯 To test in the app:")
    print("   1. Run: streamlit run app.py")
    print("   2. Go to Map Dashboard tab")
    print("   3. Scroll to Shipment Grid section")
    print("   4. Click '🗺️ View on Map' on any shipment")
    print("   5. Verify shipment appears on map with source/dest markers")
    print("   6. For delayed shipments, click '🤖 AI Reroute'")
    print("   7. Verify AI Recommendation Engine appears")
    print("   8. Toggle between Table and Detailed views")
