"""
RAG Engine Demo - Lightweight Version
======================================
This is a demonstration version that shows the RAG engine functionality
without requiring the heavy ML dependencies (torch, transformers).

For production use, install the full version with:
    pip install sentence-transformers chromadb torch

This demo uses TF-IDF for similarity instead of neural embeddings.
"""

import os
import json
import re
from typing import List, Dict
from collections import Counter
import math


class SimpleRAG:
    """
    Lightweight RAG engine using TF-IDF for demonstration.
    
    This demonstrates the RAG workflow without ML dependencies:
    - Document ingestion
    - Vector similarity search (TF-IDF instead of neural embeddings)
    - Top-K retrieval
    
    For production, use the full LocalRAG class in engine.py
    """
    
    def __init__(self, storage_path: str = "data/simple_rag_db.json"):
        """Initialize the simple RAG engine."""
        self.storage_path = storage_path
        self.documents = []
        self.tfidf_vectors = []
        self.idf = {}
        
        # Load existing data if available
        if os.path.exists(storage_path):
            self._load()
            print(f"✅ Loaded {len(self.documents)} documents from storage")
        else:
            print("✅ Initialized new RAG engine")
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization."""
        # Convert to lowercase and split on non-alphanumeric
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens
    
    def _compute_tf(self, tokens: List[str]) -> Dict[str, float]:
        """Compute term frequency."""
        tf = Counter(tokens)
        total = len(tokens)
        return {term: count / total for term, count in tf.items()}
    
    def _compute_idf(self):
        """Compute inverse document frequency."""
        if not self.documents:
            return
        
        doc_count = len(self.documents)
        term_doc_count = Counter()
        
        # Count documents containing each term
        for doc in self.documents:
            tokens = set(self._tokenize(doc['content']))
            for term in tokens:
                term_doc_count[term] += 1
        
        # Compute IDF
        self.idf = {
            term: math.log(doc_count / count)
            for term, count in term_doc_count.items()
        }
    
    def _compute_tfidf(self, tokens: List[str]) -> Dict[str, float]:
        """Compute TF-IDF vector."""
        tf = self._compute_tf(tokens)
        tfidf = {
            term: tf_val * self.idf.get(term, 0)
            for term, tf_val in tf.items()
        }
        return tfidf
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Compute cosine similarity between two TF-IDF vectors."""
        # Get common terms
        common_terms = set(vec1.keys()) & set(vec2.keys())
        
        if not common_terms:
            return 0.0
        
        # Compute dot product
        dot_product = sum(vec1[term] * vec2[term] for term in common_terms)
        
        # Compute magnitudes
        mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot_product / (mag1 * mag2)
    
    def ingest_data(self, documents_dir: str = "data/documents") -> int:
        """Ingest documents from directory."""
        print("\n" + "=" * 70)
        print("STARTING DOCUMENT INGESTION (Simple RAG)")
        print("=" * 70)
        
        if not os.path.exists(documents_dir):
            print(f"❌ Documents directory not found: {documents_dir}")
            return 0
        
        # Collect all text files
        text_files = []
        for root, dirs, files in os.walk(documents_dir):
            for file in files:
                if file.endswith('.txt'):
                    text_files.append(os.path.join(root, file))
        
        print(f"Found {len(text_files)} text files")
        
        # Process documents
        self.documents = []
        for idx, filepath in enumerate(text_files, 1):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if not content.strip():
                    continue
                
                filename = os.path.basename(filepath)
                relative_path = os.path.relpath(filepath, documents_dir)
                doc_type = "email" if "email" in relative_path.lower() else "sop"
                
                self.documents.append({
                    'id': f"doc_{idx}",
                    'content': content,
                    'metadata': {
                        'source': filename,
                        'filepath': relative_path,
                        'doc_type': doc_type,
                        'char_count': len(content)
                    }
                })
                
                print(f"  [{idx}/{len(text_files)}] ✅ {filename}")
            
            except Exception as e:
                print(f"  [{idx}/{len(text_files)}] ❌ {filepath}: {str(e)}")
        
        # Compute IDF
        print("\nComputing TF-IDF vectors...")
        self._compute_idf()
        
        # Compute TF-IDF for all documents
        self.tfidf_vectors = []
        for doc in self.documents:
            tokens = self._tokenize(doc['content'])
            tfidf = self._compute_tfidf(tokens)
            self.tfidf_vectors.append(tfidf)
        
        # Save to storage
        self._save()
        
        print(f"\n✅ Successfully ingested {len(self.documents)} documents")
        print("=" * 70)
        
        return len(self.documents)
    
    def query(self, question: str, top_k: int = 3) -> List[Dict]:
        """Query the RAG system."""
        print("\n" + "=" * 70)
        print(f"PROCESSING QUERY: {question}")
        print("=" * 70)
        
        if not self.documents:
            print("⚠️  No documents in database")
            return []
        
        # Compute TF-IDF for query
        query_tokens = self._tokenize(question)
        query_tfidf = self._compute_tfidf(query_tokens)
        
        # Compute similarities
        similarities = []
        for idx, doc_tfidf in enumerate(self.tfidf_vectors):
            similarity = self._cosine_similarity(query_tfidf, doc_tfidf)
            similarities.append((idx, similarity))
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Get top-K results
        results = []
        for rank, (idx, similarity) in enumerate(similarities[:top_k], 1):
            doc = self.documents[idx]
            results.append({
                'content': doc['content'],
                'distance': 1 - similarity,  # Convert similarity to distance
                'similarity': similarity,
                'rank': rank,
                'metadata': doc['metadata']
            })
            
            print(f"\n  Result #{rank}:")
            print(f"    Source: {doc['metadata']['source']}")
            print(f"    Type: {doc['metadata']['doc_type']}")
            print(f"    Similarity: {similarity:.4f}")
        
        print("\n" + "=" * 70)
        print(f"✅ Returned {len(results)} results")
        print("=" * 70)
        
        return results
    
    def _save(self):
        """Save documents to storage."""
        data = {
            'documents': self.documents,
            'idf': self.idf
        }
        
        os.makedirs(os.path.dirname(self.storage_path) if os.path.dirname(self.storage_path) else '.', exist_ok=True)
        
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def _load(self):
        """Load documents from storage."""
        with open(self.storage_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.documents = data['documents']
        self.idf = data['idf']
        
        # Recompute TF-IDF vectors
        self.tfidf_vectors = []
        for doc in self.documents:
            tokens = self._tokenize(doc['content'])
            tfidf = self._compute_tfidf(tokens)
            self.tfidf_vectors.append(tfidf)
    
    def get_stats(self) -> Dict:
        """Get statistics."""
        doc_types = {}
        for doc in self.documents:
            doc_type = doc['metadata']['doc_type']
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        
        return {
            'total_documents': len(self.documents),
            'document_types': doc_types,
            'unique_terms': len(self.idf),
            'engine_type': 'SimpleRAG (TF-IDF)'
        }


def run_demo():
    """Run demonstration of Simple RAG."""
    print("\n" + "=" * 70)
    print("SIMPLE RAG ENGINE - DEMONSTRATION")
    print("(Lightweight version using TF-IDF)")
    print("=" * 70)
    
    # Initialize
    print("\n📦 Step 1: Initializing RAG Engine...")
    rag = SimpleRAG()
    
    # Ingest documents
    print("\n📥 Step 2: Ingesting Documents...")
    doc_count = rag.ingest_data()
    
    if doc_count == 0:
        print("\n⚠️  No documents found.")
        print("Please run: python src/utils/doc_generator.py")
        return
    
    # Display statistics
    print("\n📊 Step 3: System Statistics...")
    stats = rag.get_stats()
    print(f"\n  Total Documents: {stats['total_documents']}")
    print(f"  Engine Type: {stats['engine_type']}")
    print(f"  Unique Terms: {stats['unique_terms']}")
    print(f"  Document Types: {stats['document_types']}")
    
    # Test queries
    print("\n🔍 Step 4: Running Test Queries...")
    
    test_queries = [
        "What is the policy for hurricanes?",
        "Why is shipment SHP-TCG-003 delayed?",
        "What should we do during a port strike?"
    ]
    
    for query_num, test_query in enumerate(test_queries, 1):
        print("\n" + "-" * 70)
        print(f"TEST QUERY #{query_num}: {test_query}")
        print("-" * 70)
        
        results = rag.query(test_query, top_k=3)
        
        if results:
            print(f"\n✅ Top result:")
            top = results[0]
            print(f"  Source: {top['metadata']['source']}")
            print(f"  Type: {top['metadata']['doc_type']}")
            print(f"  Similarity: {top['similarity']:.2%}")
            print(f"\n  Preview:\n{top['content'][:300]}...")
    
    print("\n" + "=" * 70)
    print("✅ DEMONSTRATION COMPLETE")
    print("=" * 70)
    print("\nNote: This demo uses TF-IDF instead of neural embeddings.")
    print("For production use, install full RAG engine:")
    print("  pip install sentence-transformers chromadb torch")
    print("  Then use: python src/rag/engine.py")


if __name__ == "__main__":
    run_demo()
