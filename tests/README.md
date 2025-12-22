# Tests Directory

This directory contains all test and validation scripts for the Unified Logistics Intelligence platform.

## Test Categories

### Feature Tests
- **[test_application.py](test_application.py)** - Complete application testing
- **[test_ui_features.py](test_ui_features.py)** - UI feature validation
- **[test_3_bug_fixes.py](test_3_bug_fixes.py)** - Three critical bug fixes validation
- **[test_reroute_persistence.py](test_reroute_persistence.py)** - Reroute persistence testing

### Data Tests
- **[test_date_consistency.py](test_date_consistency.py)** - Date consistency validation
- **[verify_time_data.py](verify_time_data.py)** - Time-based data verification
- **[verify_high_volume_data.py](verify_high_volume_data.py)** - High volume data validation
- **[check_risk_log_normal.py](check_risk_log_normal.py)** - Risk log normalization check

### RAG System Tests
- **[test_rag_integration.py](test_rag_integration.py)** - RAG integration testing
- **[test_rag_quick.py](test_rag_quick.py)** - Quick RAG functionality test
- **[validate_rag_engine.py](validate_rag_engine.py)** - RAG engine validation

### Validation Scripts
- **[validate_app_fixes.py](validate_app_fixes.py)** - Application fixes validation
- **[validate_app_integration.py](validate_app_integration.py)** - Integration validation
- **[validate_documents.py](validate_documents.py)** - Document generation validation
- **[verify_installation.py](verify_installation.py)** - Installation verification

## Running Tests

All tests can be run from the project root:

```bash
# Run a specific test
python tests/test_application.py

# Run with virtual environment
.\venv\Scripts\python.exe tests/test_application.py
```

## Navigation

- [← Back to Project Root](../README.md)
- [View Documentation](../docs/)
- [View Scripts](../scripts/)
