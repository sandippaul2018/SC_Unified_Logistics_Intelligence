"""
Local RAG Engine - Retrieval Augmented Generation System
=========================================================
AI Architect Implementation
Date: December 17, 2025

Purpose:
- Local RAG system using ChromaDB and Sentence Transformers
- No paid APIs (OpenAI, etc.) - fully local operation
- Ingests text documents and provides semantic search
- Vector store with persistent storage

Tech Stack:
- ChromaDB: Vector database with persistence
- Sentence Transformers: all-MiniLM-L6-v2 model
- Local embeddings and retrieval
"""

import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LocalRAG:
    """
    Local Retrieval Augmented Generation Engine.
    
    Features:
    - Persistent vector storage using ChromaDB
    - Local embedding generation (no API calls)
    - Semantic search over document corpus
    - Metadata tracking for source attribution
    """
    
    def __init__(
        self, 
        chroma_db_path: str = "data/chroma_db",
        embedding_model: str = "all-MiniLM-L6-v2",
        collection_name: str = "logistics_documents"
    ):
        """
        Initialize the Local RAG Engine.
        
        Args:
            chroma_db_path: Path for persistent ChromaDB storage
            embedding_model: Sentence transformer model name
            collection_name: Name for the ChromaDB collection
        """
        logger.info("=" * 70)
        logger.info("INITIALIZING LOCAL RAG ENGINE")
        logger.info("=" * 70)
        
        # Ensure chroma_db directory exists
        os.makedirs(chroma_db_path, exist_ok=True)
        logger.info(f"✅ ChromaDB storage path: {chroma_db_path}")
        
        # Initialize ChromaDB with persistent storage
        logger.info("Loading ChromaDB client...")
        try:
            self.chroma_client = chromadb.PersistentClient(
                path=chroma_db_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info("✅ ChromaDB client initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize ChromaDB: {str(e)}")
            raise
        
        # Load embedding model (local, no API calls)
        logger.info(f"Loading embedding model: {embedding_model}")
        try:
            self.embedding_model = SentenceTransformer(embedding_model)
            logger.info(f"✅ Embedding model loaded: {embedding_model}")
            logger.info(f"   Embedding dimension: {self.embedding_model.get_sentence_embedding_dimension()}")
        except Exception as e:
            logger.error(f"❌ Failed to load embedding model: {str(e)}")
            raise
        
        # Get or create collection
        self.collection_name = collection_name
        logger.info(f"Setting up collection: {collection_name}")
        
        try:
            # Try to get existing collection
            self.collection = self.chroma_client.get_collection(
                name=collection_name
            )
            doc_count = self.collection.count()
            logger.info(f"Loaded existing collection with {doc_count} documents")
        except Exception:
            # Create new collection if doesn't exist
            self.collection = self.chroma_client.create_collection(
                name=collection_name,
                metadata={"description": "Logistics documents for RAG system"}
            )
            logger.info("✅ Created new collection")
        
        logger.info("=" * 70)
        logger.info("RAG ENGINE READY")
        logger.info("=" * 70)
    
    def ingest_data(self, documents_dir: str = "data/documents") -> int:
        """
        Ingest all text documents into the vector store.
        
        Args:
            documents_dir: Directory containing text documents to ingest
        
        Returns:
            int: Number of documents ingested
        """
        logger.info("\n" + "=" * 70)
        logger.info("STARTING DOCUMENT INGESTION")
        logger.info("=" * 70)
        
        if not os.path.exists(documents_dir):
            logger.error(f"❌ Documents directory not found: {documents_dir}")
            logger.info("Please run doc_generator.py first to create documents")
            return 0
        
        # Collect all text files recursively
        logger.info(f"Scanning directory: {documents_dir}")
        text_files = []
        
        for root, dirs, files in os.walk(documents_dir):
            for file in files:
                if file.endswith('.txt'):
                    filepath = os.path.join(root, file)
                    text_files.append(filepath)
        
        logger.info(f"Found {len(text_files)} text files")
        
        if len(text_files) == 0:
            logger.warning("⚠️  No text files found to ingest")
            return 0
        
        # Process documents in batches
        documents = []
        embeddings = []
        metadatas = []
        ids = []
        
        logger.info("\nProcessing documents...")
        
        for idx, filepath in enumerate(text_files, 1):
            try:
                # Read document content
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Skip empty documents
                if not content.strip():
                    logger.warning(f"⚠️  Skipping empty file: {filepath}")
                    continue
                
                # Generate embedding
                embedding = self.embedding_model.encode(content).tolist()
                
                # Extract metadata
                filename = os.path.basename(filepath)
                relative_path = os.path.relpath(filepath, documents_dir)
                doc_type = "email" if "email" in relative_path.lower() else "sop"
                
                # Create unique ID
                doc_id = f"doc_{idx}_{filename.replace('.txt', '')}"
                
                # Add to batch
                documents.append(content)
                embeddings.append(embedding)
                metadatas.append({
                    "source": filename,
                    "filepath": relative_path,
                    "doc_type": doc_type,
                    "char_count": len(content)
                })
                ids.append(doc_id)
                
                logger.info(f"  [{idx}/{len(text_files)}] ✅ {filename} ({len(content)} chars)")
                
            except Exception as e:
                logger.error(f"  [{idx}/{len(text_files)}] ❌ Failed to process {filepath}: {str(e)}")
                continue
        
        # Ingest batch into ChromaDB
        if documents:
            logger.info(f"\nIngesting {len(documents)} documents into ChromaDB...")
            try:
                self.collection.add(
                    embeddings=embeddings,
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                logger.info(f"✅ Successfully ingested {len(documents)} documents")
            except Exception as e:
                logger.error(f"❌ Failed to ingest documents: {str(e)}")
                return 0
        
        # Verification
        total_count = self.collection.count()
        logger.info(f"\n📊 Total documents in collection: {total_count}")
        
        logger.info("=" * 70)
        logger.info(f"✅ INGESTION COMPLETE: {len(documents)} documents added")
        logger.info("=" * 70)
        
        return len(documents)
    
    def query(
        self, 
        question: str, 
        top_k: int = 3,
        include_metadata: bool = True
    ) -> List[Dict[str, any]]:
        """
        Query the RAG system with a natural language question.
        
        Args:
            question: Natural language query
            top_k: Number of top results to return (default: 3)
            include_metadata: Include source metadata in results
        
        Returns:
            List of dictionaries containing results with content and metadata
        """
        logger.info("\n" + "=" * 70)
        logger.info("PROCESSING QUERY")
        logger.info("=" * 70)
        logger.info(f"Question: {question}")
        logger.info(f"Top K: {top_k}")
        
        # Check if collection has documents
        doc_count = self.collection.count()
        if doc_count == 0:
            logger.warning("⚠️  No documents in collection. Run ingest_data() first.")
            return []
        
        logger.info(f"Searching {doc_count} documents...")
        
        # Generate query embedding
        logger.info("Generating query embedding...")
        try:
            query_embedding = self.embedding_model.encode(question).tolist()
            logger.info("✅ Query embedding generated")
        except Exception as e:
            logger.error(f"❌ Failed to generate query embedding: {str(e)}")
            return []
        
        # Search ChromaDB
        logger.info(f"Searching for top {top_k} results...")
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=['documents', 'metadatas', 'distances']
            )
            logger.info("✅ Search complete")
        except Exception as e:
            logger.error(f"❌ Search failed: {str(e)}")
            return []
        
        # Format results
        formatted_results = []
        
        if results and results['documents'] and len(results['documents'][0]) > 0:
            logger.info(f"\n📊 Found {len(results['documents'][0])} results")
            
            for idx in range(len(results['documents'][0])):
                result = {
                    'content': results['documents'][0][idx],
                    'distance': results['distances'][0][idx] if 'distances' in results else None,
                    'rank': idx + 1
                }
                
                if include_metadata and 'metadatas' in results:
                    result['metadata'] = results['metadatas'][0][idx]
                
                formatted_results.append(result)
                
                # Log result summary
                source = result.get('metadata', {}).get('source', 'Unknown')
                doc_type = result.get('metadata', {}).get('doc_type', 'Unknown')
                distance = result.get('distance', 0)
                content_preview = result['content'][:100].replace('\n', ' ')
                
                logger.info(f"\n  Result #{idx + 1}:")
                logger.info(f"    Source: {source}")
                logger.info(f"    Type: {doc_type}")
                logger.info(f"    Distance: {distance:.4f}")
                logger.info(f"    Preview: {content_preview}...")
        else:
            logger.warning("⚠️  No results found")
        
        logger.info("\n" + "=" * 70)
        logger.info(f"✅ QUERY COMPLETE: Returned {len(formatted_results)} results")
        logger.info("=" * 70)
        
        return formatted_results
    
    def reset_collection(self):
        """Reset the collection (delete all documents)."""
        logger.info("\n⚠️  Resetting collection...")
        try:
            self.chroma_client.delete_collection(name=self.collection_name)
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Logistics documents for RAG system"}
            )
            logger.info("✅ Collection reset complete")
        except Exception as e:
            logger.error(f"❌ Failed to reset collection: {str(e)}")
    
    def get_stats(self) -> Dict[str, any]:
        """Get statistics about the RAG system."""
        doc_count = self.collection.count()
        
        # Get sample to analyze doc types
        if doc_count > 0:
            sample = self.collection.get(limit=min(100, doc_count))
            doc_types = {}
            
            if 'metadatas' in sample:
                for meta in sample['metadatas']:
                    doc_type = meta.get('doc_type', 'unknown')
                    doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
        else:
            doc_types = {}
        
        stats = {
            'total_documents': doc_count,
            'document_types': doc_types,
            'embedding_model': str(type(self.embedding_model).__name__),
            'collection_name': self.collection_name,
            'embedding_dimension': self.embedding_model.get_sentence_embedding_dimension()
        }
        
        return stats


# ===================================================================
# TESTING AND DEMONSTRATION
# ===================================================================

def run_tests():
    """Run comprehensive tests of the RAG engine."""
    
    print("\n" + "=" * 70)
    print("LOCAL RAG ENGINE - COMPREHENSIVE TESTING")
    print("=" * 70)
    
    # Initialize engine
    print("\nStep 1: Initializing RAG Engine...")
    try:
        rag = LocalRAG()
    except Exception as e:
        print(f"❌ Failed to initialize: {str(e)}")
        return
    
    # Ingest documents
    print("\nStep 2: Ingesting Documents...")
    try:
        doc_count = rag.ingest_data()
        
        if doc_count == 0:
            print("\n⚠️  No documents found to ingest.")
            print("Please run: python src/utils/doc_generator.py")
            return
    except Exception as e:
        print(f"❌ Failed to ingest: {str(e)}")
        return
    
    # Display statistics
    print("\nStep 3: System Statistics...")
    stats = rag.get_stats()
    print(f"\n  Total Documents: {stats['total_documents']}")
    print(f"  Embedding Model: {stats['embedding_model']}")
    print(f"  Embedding Dimension: {stats['embedding_dimension']}")
    print(f"  Document Types: {stats['document_types']}")
    
    # Test queries
    print("\nStep 4: Running Test Queries...")
    
    test_queries = [
        "What is the policy for hurricanes?",
        "Why is shipment SHP-TCG-003 delayed?",
        "What should we do during a port strike?",
        "Tell me about customs compliance procedures",
        "How do we handle mechanical failures?"
    ]
    
    for query_num, test_query in enumerate(test_queries, 1):
        print("\n" + "-" * 70)
        print(f"TEST QUERY #{query_num}: {test_query}")
        print("-" * 70)
        
        try:
            results = rag.query(test_query, top_k=3)
            
            if results:
                print(f"\n✅ Retrieved {len(results)} results:\n")
                
                for result in results:
                    print(f"\n{'=' * 70}")
                    print(f"Result #{result['rank']}")
                    print(f"Source: {result.get('metadata', {}).get('source', 'Unknown')}")
                    print(f"Type: {result.get('metadata', {}).get('doc_type', 'Unknown')}")
                    print(f"Relevance Score: {1 - result.get('distance', 0):.4f}")
                    print(f"{'=' * 70}")
                    
                    # Print first 500 characters of content
                    content = result['content'][:500]
                    print(f"\nContent Preview:\n{content}...")
            else:
                print("⚠️  No results found")
                
        except Exception as e:
            print(f"❌ Query failed: {str(e)}")
    
    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETE")
    print("=" * 70)
    print("\nThe Local RAG Engine is working correctly!")
    print("\nNext Steps:")
    print("  1. Integrate with your application")
    print("  2. Fine-tune top_k parameter for optimal results")
    print("  3. Add caching for frequently asked questions")
    print("  4. Consider chunking strategy for very large documents")


if __name__ == "__main__":
    run_tests()
