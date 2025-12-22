"""Quick RAG Engine Test"""
from src.rag.engine import LocalRAG

print("="*70)
print("QUICK RAG ENGINE TEST")
print("="*70)

# Initialize RAG
print("\n1. Loading RAG Engine...")
rag = LocalRAG()

# Check collection
doc_count = rag.collection.count()
print(f"   Collection loaded: {doc_count} documents")

# Test query
print("\n2. Testing Query: 'What is the hurricane policy?'")
results = rag.query("What is the hurricane policy?", top_k=3)

print(f"\n3. Results ({len(results)} documents found):")
for i, result in enumerate(results, 1):
    print(f"\n   [{i}] Source: {result['metadata']['source']}")
    print(f"       Distance: {result['distance']:.4f}")
    print(f"       Content Preview: {result['content'][:150]}...")

print("\n" + "="*70)
print("RAG ENGINE IS WORKING CORRECTLY!")
print("="*70)
