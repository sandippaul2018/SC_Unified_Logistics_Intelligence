"""
Quick test to verify RAG engine integration
"""

import sys
import os

# Test imports
try:
    from src.rag.engine import LocalRAG
    print("✅ Successfully imported LocalRAG")
except Exception as e:
    print(f"❌ Failed to import LocalRAG: {e}")
    sys.exit(1)

# Test initialization
try:
    engine = LocalRAG()
    print("✅ Successfully initialized RAG engine")
except Exception as e:
    print(f"❌ Failed to initialize RAG engine: {e}")
    sys.exit(1)

# Test query
try:
    results = engine.query("What is the policy for customs holds?", top_k=2)
    print(f"✅ Successfully queried RAG engine")
    print(f"   Found {len(results)} results")
    
    if results:
        print(f"\n📄 Sample result:")
        print(f"   Text: {results[0].get('text', 'N/A')[:100]}...")
        print(f"   Source: {results[0].get('source', 'Unknown')}")
except Exception as e:
    print(f"❌ Failed to query RAG engine: {e}")
    sys.exit(1)

print("\n✅ All tests passed! RAG integration is working.")
