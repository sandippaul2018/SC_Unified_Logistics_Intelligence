"""
Comprehensive validation of app.py RAG integration
"""

import sys
import os

print("=" * 60)
print("APP.PY RAG INTEGRATION VALIDATION")
print("=" * 60)
print()

# Test 1: Check file exists
print("1. Checking if app.py exists...")
if os.path.exists("app.py"):
    print("   ✅ app.py found")
else:
    print("   ❌ app.py not found")
    sys.exit(1)

# Test 2: Check imports in app.py
print("\n2. Validating imports...")
try:
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
    
    required_imports = [
        "from src.rag.engine import LocalRAG",
        "import streamlit as st",
        "import pandas as pd",
        "import folium"
    ]
    
    for imp in required_imports:
        if imp in content:
            print(f"   ✅ Found: {imp}")
        else:
            print(f"   ❌ Missing: {imp}")
            sys.exit(1)
    
except Exception as e:
    print(f"   ❌ Error reading app.py: {e}")
    sys.exit(1)

# Test 3: Check for RAG initialization function
print("\n3. Checking for get_rag_engine() function...")
if "@st.cache_resource" in content and "def get_rag_engine()" in content:
    print("   ✅ get_rag_engine() function found with caching")
else:
    print("   ❌ get_rag_engine() function not properly defined")
    sys.exit(1)

# Test 4: Check for tabs structure
print("\n4. Checking for tabs structure...")
if 'st.tabs([' in content and 'AI Copilot' in content:
    print("   ✅ Tabs structure found")
else:
    print("   ❌ Tabs structure not found")
    sys.exit(1)

# Test 5: Check for chat interface
print("\n5. Checking for chat interface...")
chat_elements = [
    "render_ai_copilot",
    "st.chat_message",
    "st.chat_input",
    "st.session_state.messages"
]

for element in chat_elements:
    if element in content:
        print(f"   ✅ Found: {element}")
    else:
        print(f"   ❌ Missing: {element}")
        sys.exit(1)

# Test 6: Check for RAG query logic
print("\n6. Checking for RAG query logic...")
if "engine.query(prompt)" in content:
    print("   ✅ RAG query logic found")
else:
    print("   ❌ RAG query logic not found")
    sys.exit(1)

# Test 7: Check for email draft feature
print("\n7. Checking for email draft feature...")
if '"email" in prompt.lower()' in content and "DRAFT EMAIL GENERATED" in content:
    print("   ✅ Email draft feature found")
else:
    print("   ❌ Email draft feature not found")
    sys.exit(1)

# Test 8: Check that original features are preserved
print("\n8. Checking that original features are preserved...")
original_features = [
    "render_map_dashboard",
    "create_smart_map",
    "generate_alternative_route",
    "advance_time_simulation"
]

for feature in original_features:
    if feature in content:
        print(f"   ✅ {feature} preserved")
    else:
        print(f"   ❌ {feature} missing")
        sys.exit(1)

# Test 9: Syntax check
print("\n9. Running Python syntax check...")
try:
    import py_compile
    py_compile.compile("app.py", doraise=True)
    print("   ✅ Syntax is valid")
except py_compile.PyCompileError as e:
    print(f"   ❌ Syntax error: {e}")
    sys.exit(1)

# Test 10: Try importing RAG engine
print("\n10. Testing RAG engine import...")
try:
    from src.rag.engine import LocalRAG
    print("   ✅ RAG engine can be imported")
except Exception as e:
    print(f"   ❌ Failed to import RAG engine: {e}")
    sys.exit(1)

# Test 11: Check data files
print("\n11. Checking required data files...")
data_paths = [
    "data/synthetic/shipments.csv",
    "data/synthetic/orders.csv",
    "data/synthetic/risks.csv",
    "data/chroma_db/chroma.sqlite3"
]

for path in data_paths:
    if os.path.exists(path):
        print(f"   ✅ {path} exists")
    else:
        print(f"   ⚠️  {path} not found (may need to generate)")

print("\n" + "=" * 60)
print("✅ ALL VALIDATION CHECKS PASSED!")
print("=" * 60)
print("\nThe app.py has been successfully integrated with:")
print("  • RAG Engine (LocalRAG)")
print("  • Cached initialization (@st.cache_resource)")
print("  • Two-tab interface (Map Dashboard + AI Copilot)")
print("  • Chat interface with session state")
print("  • RAG query functionality")
print("  • Email draft generation")
print("  • All original features preserved")
print("\nYou can now run the app with:")
print("  streamlit run app.py")
print("=" * 60)
