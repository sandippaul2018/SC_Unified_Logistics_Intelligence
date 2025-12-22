# Scripts Directory

Utility scripts for the Unified Logistics Intelligence platform.

## Available Scripts

### Email Management
- **[regenerate_emails.py](regenerate_emails.py)** - Regenerate email documents based on current at-risk shipments
  - Clears old emails
  - Generates new emails for all shipments with risk zones
  - Ensures perfect correlation between emails and CSV data

### Test Outputs
- **[rag_test_output.txt](rag_test_output.txt)** - RAG engine test output log

## Usage

Run scripts from the project root:

```bash
# Regenerate emails
python scripts/regenerate_emails.py

# With virtual environment
.\venv\Scripts\python.exe scripts/regenerate_emails.py
```

## Navigation

- [← Back to Project Root](../README.md)
- [View Documentation](../docs/)
- [View Tests](../tests/)
