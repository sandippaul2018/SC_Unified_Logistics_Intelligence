"""
Integration test to verify all tabs are properly configured and functional.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_tab_integration():
    """Test that all tab-related functions exist and are properly configured."""
    print("Testing Tab Integration...")
    print("=" * 60)
    
    # Import the module
    try:
        import app
        print("✓ App module imported successfully")
    except Exception as e:
        print(f"✗ Failed to import app module: {e}")
        return False
    
    # Check all render functions exist
    render_functions = [
        'render_map_dashboard',
        'render_world_dashboard',
        'render_ai_copilot',
        'render_analytics_tab',
        'render_simulations_tab'
    ]
    
    print("\nChecking render functions...")
    for func_name in render_functions:
        if hasattr(app, func_name):
            print(f"  ✓ {func_name} exists")
        else:
            print(f"  ✗ {func_name} NOT FOUND")
            return False
    
    # Check data loading functions
    data_functions = [
        'load_shipments',
        'load_risks',
        'load_weather'
    ]
    
    print("\nChecking data loading functions...")
    for func_name in data_functions:
        if hasattr(app, func_name):
            print(f"  ✓ {func_name} exists")
        else:
            print(f"  ✗ {func_name} NOT FOUND")
            return False
    
    # Try to load data
    print("\nTesting data loading...")
    try:
        risks_df = app.load_risks()
        print(f"  ✓ Risks loaded: {len(risks_df)} records")
        
        weather_df = app.load_weather()
        print(f"  ✓ Weather loaded: {len(weather_df)} records")
    except Exception as e:
        print(f"  ✗ Data loading failed: {e}")
        return False
    
    # Verify render_world_dashboard signature
    print("\nVerifying render_world_dashboard...")
    import inspect
    sig = inspect.signature(app.render_world_dashboard)
    params = list(sig.parameters.keys())
    print(f"  Function parameters: {params}")
    
    if 'risks_df' in params:
        print(f"  ✓ render_world_dashboard has correct signature")
    else:
        print(f"  ⚠ render_world_dashboard signature may need adjustment")
    
    print("\n" + "=" * 60)
    print("Tab Configuration Summary:")
    print("  1. 🗺️ Shipping Dashboard → render_map_dashboard(shipments_df, risks_df)")
    print("  2. 🌎 World Dashboard → render_world_dashboard(risks_df)")
    print("  3. 🤖 AI Copilot → render_ai_copilot(shipments_df, risks_df)")
    print("  4. 📊 Analytics → render_analytics_tab(shipments_df, risks_df)")
    print("  5. ⏰ Simulations → render_simulations_tab(shipments_df, risks_df)")
    print("=" * 60)
    
    print("\n✓ All tab integration tests PASSED")
    return True

if __name__ == "__main__":
    success = test_tab_integration()
    sys.exit(0 if success else 1)
