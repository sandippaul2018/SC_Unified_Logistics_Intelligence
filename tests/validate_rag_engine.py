"""
RAG Engine Validation Script
=============================
Validates the Local RAG Engine installation and functionality.
"""

import sys
import os

def check_imports():
    """Check if all required packages are installed."""
    print("=" * 70)
    print("STEP 1: Checking Package Imports")
    print("=" * 70)
    
    packages = [
        ('chromadb', 'ChromaDB'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('torch', 'PyTorch')
    ]
    
    all_good = True
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ {name} import failed: {str(e)}")
            all_good = False
    
    return all_good


def check_engine_initialization():
    """Check if RAG engine can be initialized."""
    print("\n" + "=" * 70)
    print("STEP 2: Initializing RAG Engine")
    print("=" * 70)
    
    try:
        from src.rag.engine import LocalRAG
        print("✅ LocalRAG class imported successfully")
        
        # Initialize engine
        rag = LocalRAG()
        print("✅ RAG engine initialized successfully")
        
        return True, rag
    except Exception as e:
        print(f"❌ Failed to initialize RAG engine: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None


def check_documents():
    """Check if documents exist for ingestion."""
    print("\n" + "=" * 70)
    print("STEP 3: Checking Document Availability")
    print("=" * 70)
    
    docs_dir = "data/documents"
    
    if not os.path.exists(docs_dir):
        print(f"❌ Documents directory not found: {docs_dir}")
        print("   Please run: python src/utils/doc_generator.py")
        return False
    
    # Count text files
    text_files = []
    for root, dirs, files in os.walk(docs_dir):
        for file in files:
            if file.endswith('.txt'):
                text_files.append(os.path.join(root, file))
    
    print(f"✅ Found {len(text_files)} text files in {docs_dir}")
    
    # Show breakdown
    emails = len([f for f in text_files if 'email' in f.lower()])
    sops = len([f for f in text_files if 'sop' in f.lower() or 'policy' in f.lower()])
    
    print(f"   - Emails: {emails}")
    print(f"   - SOPs: {sops}")
    
    return len(text_files) > 0


def check_ingestion(rag):
    """Test document ingestion."""
    print("\n" + "=" * 70)
    print("STEP 4: Testing Document Ingestion")
    print("=" * 70)
    
    try:
        doc_count = rag.ingest_data()
        
        if doc_count > 0:
            print(f"\n✅ Successfully ingested {doc_count} documents")
            return True
        else:
            print("\n⚠️  No documents ingested")
            return False
    except Exception as e:
        print(f"\n❌ Ingestion failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def check_query(rag):
    """Test query functionality."""
    print("\n" + "=" * 70)
    print("STEP 5: Testing Query Functionality")
    print("=" * 70)
    
    test_query = "What is the policy for hurricanes?"
    print(f"\nTest Query: {test_query}")
    
    try:
        results = rag.query(test_query, top_k=3)
        
        if results:
            print(f"\n✅ Query returned {len(results)} results")
            
            # Show first result
            if len(results) > 0:
                first_result = results[0]
                print("\n" + "-" * 70)
                print("First Result Preview:")
                print("-" * 70)
                print(f"Source: {first_result.get('metadata', {}).get('source', 'Unknown')}")
                print(f"Type: {first_result.get('metadata', {}).get('doc_type', 'Unknown')}")
                print(f"Content (first 200 chars):\n{first_result['content'][:200]}...")
            
            return True
        else:
            print("\n⚠️  Query returned no results")
            return False
    except Exception as e:
        print(f"\n❌ Query failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all validation checks."""
    print("\n" + "=" * 70)
    print("LOCAL RAG ENGINE - VALIDATION SUITE")
    print("=" * 70)
    
    # Check imports
    if not check_imports():
        print("\n❌ FAILED: Some packages are missing")
        print("   Please install: pip install sentence-transformers chromadb torch")
        return False
    
    # Check engine initialization
    success, rag = check_engine_initialization()
    if not success:
        print("\n❌ FAILED: Cannot initialize RAG engine")
        return False
    
    # Check documents
    if not check_documents():
        print("\n❌ FAILED: No documents available")
        print("   Please run: python src/utils/doc_generator.py")
        return False
    
    # Check ingestion
    if not check_ingestion(rag):
        print("\n❌ FAILED: Document ingestion failed")
        return False
    
    # Check query
    if not check_query(rag):
        print("\n❌ FAILED: Query functionality failed")
        return False
    
    # All checks passed
    print("\n" + "=" * 70)
    print("✅ ALL VALIDATION CHECKS PASSED")
    print("=" * 70)
    print("\nThe Local RAG Engine is fully functional!")
    print("\nNext Steps:")
    print("  1. Run: python src/rag/engine.py (for comprehensive tests)")
    print("  2. Integrate with your application")
    print("  3. Test with custom queries")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
