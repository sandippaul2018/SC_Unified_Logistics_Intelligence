# Logistics Neural Center POC

**Free & Open-Source AI-Powered Supply Chain Intelligence Platform**

## Project Structure

```
Project_Unified_Logistics_Intelligence/
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── setup.ps1            # Quick setup script
├── README.md            # This file
├── .gitignore           # Git ignore rules
│
├── data/                # Data files
│   ├── synthetic/       # Generated CSVs (shipments, orders, risks)
│   ├── documents/       # RAG documents (emails, SOPs)
│   └── chroma_db/       # Vector database storage
│
├── src/                 # Source code
│   ├── agents/          # Agent logic (future expansion)
│   ├── rag/             # RAG engine implementation
│   └── utils/           # Utilities (data generation, doc generation)
│
├── docs/                # 📚 Documentation & summaries
│   ├── README.md
│   └── *.md             # Implementation guides, completion summaries
│
├── tests/               # 🧪 Test & validation scripts
│   ├── README.md
│   ├── test_*.py        # Feature tests
│   ├── validate_*.py    # Validation scripts
│   └── verify_*.py      # Verification scripts
│
├── scripts/             # 🛠️ Utility scripts
│   ├── README.md
│   └── regenerate_emails.py
│
├── backups/             # 💾 Application backups
│   ├── README.md
│   └── app_backup_*.py
│
├── notebooks/           # Jupyter notebooks (experimental)
└── venv/                # Python virtual environment
```

## Technology Stack

- **UI Framework:** Streamlit
- **Agent Orchestration:** LangGraph, LangChain
- **Local Embeddings:** sentence-transformers (no OpenAI needed)
- **Vector Database:** ChromaDB
- **Local LLM:** HuggingFace models (via transformers)
- **Data Generation:** Faker, Pandas
- **Visualization:** Plotly, Folium
- **Document Processing:** PyPDF2

## Setup Instructions

### 1. Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run the Application

```powershell
streamlit run app.py
```

## Features

- **AI Agents:** Supervisor, Sales, and Visibility agents for autonomous decision-making
- **Local RAG:** Document search without external APIs
- **Shipment Tracking:** Real-time logistics visualization
- **Synthetic Data:** Generated TMS, ERP, and risk data for testing
- **100% Open-Source:** No paid API keys required

## Author

Sandip Paul - December 2025
