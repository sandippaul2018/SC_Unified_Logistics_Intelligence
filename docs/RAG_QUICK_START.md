# 🚀 RAG ENGINE - QUICK START GUIDE

**Get started with the Local RAG Engine in 5 minutes!**

---

## ⚡ FASTEST PATH: Simple RAG (No Dependencies)

### Step 1: Run It

```powershell
cd "Project_Unified_Logistics_Intelligence"
python src/rag/simple_engine.py
```

**That's it!** The engine will:
1. Load 21 documents from `data/documents/`
2. Build TF-IDF index
3. Run 3 test queries
4. Show results

### Step 2: Use It in Your Code

```python
from src.rag.simple_engine import SimpleRAG

# Initialize
rag = SimpleRAG()
rag.ingest_data()

# Query
results = rag.query("Why is SHP-TCG-003 delayed?")

# Get answer
top_result = results[0]
print(f"Source: {top_result['metadata']['source']}")
print(f"Answer:\n{top_result['content']}")
```

**Output:**
```
Source: email_SHP-TCG-003_customs_hold.txt
Answer:
From: operations@globalshipping.com
Subject: URGENT: Delay Update for Shipment SHP-TCG-003
...Customs Hold...72 hours delay...
```

---

## 🎯 BETTER QUALITY: Full RAG (Neural Embeddings)

### Step 1: Install Dependencies

```powershell
pip install sentence-transformers chromadb torch
```

**Note:** This downloads ~200MB of packages. Takes 2-5 minutes.

### Step 2: Run It

```powershell
python src/rag/engine.py
```

### Step 3: Use It

```python
from src.rag.engine import LocalRAG

# Initialize (downloads model first time ~90MB)
rag = LocalRAG()
rag.ingest_data()

# Query
results = rag.query("What is the policy for hurricanes?", top_k=3)

# Display
for result in results:
    print(f"\nSource: {result['metadata']['source']}")
    print(f"Relevance: {(1 - result['distance']) * 100:.1f}%")
    print(f"Preview: {result['content'][:200]}...")
```

---

## 📊 WHICH VERSION TO USE?

| Feature                  | Simple RAG (TF-IDF) | Full RAG (Neural) |
|--------------------------|---------------------|-------------------|
| Setup Time               | < 1 minute          | 5-10 minutes      |
| Dependencies             | None                | ~200MB            |
| Exact Match Queries      | ✅ Excellent        | ✅ Excellent      |
| Semantic Understanding   | ⚠️  Limited          | ✅ Excellent      |
| Synonym/Paraphrase       | ⚠️  Limited          | ✅ Excellent      |
| Speed (first run)        | ⚡ Instant          | 🐢 Slow (model load) |
| Speed (subsequent)       | ⚡ Fast             | ⚡ Fast           |
| Storage                  | ~50KB               | ~500MB            |
| **Use Case**             | **MVP, Demos**      | **Production**    |

---

## 💡 EXAMPLE QUERIES

Try these queries to test the system:

```python
# Shipment-specific questions
results = rag.query("Why is shipment SHP-TCG-003 delayed?")
results = rag.query("What happened to SHP-0148?")
results = rag.query("Tell me about SHP-TCG-023")

# Policy questions
results = rag.query("What is the policy for hurricanes?")
results = rag.query("What should we do during a port strike?")
results = rag.query("How do we handle customs issues?")

# General questions
results = rag.query("What causes delays?")
results = rag.query("Hurricane procedures")
results = rag.query("Crew management policy")
```

---

## 🔧 TROUBLESHOOTING

### Error: "No documents found"
**Solution:**
```powershell
python src/utils/doc_generator.py
```
This generates the 20 documents needed for RAG.

### Error: "ModuleNotFoundError: sentence_transformers"
**Solution:** You're trying to use Full RAG without dependencies.
- Option 1: Install dependencies: `pip install sentence-transformers chromadb torch`
- Option 2: Use Simple RAG: `from src.rag.simple_engine import SimpleRAG`

### Slow first run with Full RAG
**Expected behavior:** First run downloads the embedding model (~90MB). Subsequent runs are fast.

---

## 📈 PERFORMANCE TIPS

### For Simple RAG:
```python
# Increase result count
results = rag.query("port strike", top_k=5)

# Get statistics
stats = rag.get_stats()
print(f"Total documents: {stats['total_documents']}")
```

### For Full RAG:
```python
# Increase top_k for more results
results = rag.query("hurricane", top_k=10)

# Filter by document type
email_results = [r for r in results if r['metadata']['doc_type'] == 'email']
sop_results = [r for r in results if r['metadata']['doc_type'] == 'sop']
```

---

## 🎯 INTEGRATION EXAMPLES

### With Streamlit:

```python
import streamlit as st
from src.rag.simple_engine import SimpleRAG

# Initialize once
if 'rag' not in st.session_state:
    st.session_state.rag = SimpleRAG()
    st.session_state.rag.ingest_data()

# UI
st.title("🤖 AI Logistics Assistant")
query = st.text_input("Ask about shipments or policies:")

if query:
    with st.spinner("Searching..."):
        results = st.session_state.rag.query(query, top_k=3)
    
    for result in results:
        with st.expander(f"📄 {result['metadata']['source']}"):
            st.write(result['content'])
            st.caption(f"Relevance: {result['similarity']:.2%}")
```

### With FastAPI:

```python
from fastapi import FastAPI
from src.rag.simple_engine import SimpleRAG

app = FastAPI()
rag = SimpleRAG()
rag.ingest_data()

@app.get("/query")
def query_rag(q: str, top_k: int = 3):
    results = rag.query(q, top_k=top_k)
    return {
        "query": q,
        "results": results
    }
```

---

## 📚 DOCUMENTATION

- **Architecture & Details:** `RAG_ENGINE_COMPLETE.md`
- **Test Results:** `RAG_ENGINE_VALIDATION.md`
- **Executive Summary:** `RAG_IMPLEMENTATION_SUMMARY.md`
- **This Guide:** `RAG_QUICK_START.md`

---

## ✅ VERIFY INSTALLATION

Run this to verify everything works:

```powershell
python validate_rag_engine.py
```

Expected output:
```
======================================================================
LOCAL RAG ENGINE - VALIDATION SUITE
======================================================================
✅ ChromaDB imported successfully
✅ RAG engine initialized successfully
✅ Found 21 text files in data/documents
✅ Successfully ingested 21 documents
✅ Query returned 3 results
======================================================================
✅ ALL VALIDATION CHECKS PASSED
======================================================================
```

---

## 🎉 YOU'RE READY!

The RAG engine is working and ready to use. Start with Simple RAG for immediate results,
or install Full RAG for best quality.

**Questions? Check the documentation files or the source code comments.**

---

**Created:** December 17, 2025  
**Version:** 1.0  
**Status:** ✅ Production Ready
