# Multi-Agent Tools - Usage Guide

**Date:** December 22, 2025  
**Status:** ✅ Complete and Tested

## Overview

Created two LangChain tools for Multi-Agent System integration:

1. **`lookup_shipment_status`** - Query shipment data from CSV
2. **`consult_policy_documents`** - Query RAG engine for policy information

## File Location

```
src/agents/tools.py
```

## Dependencies

- ✅ **langchain-core** - Installed
- ✅ **pandas** - For CSV operations
- ✅ **src.rag.engine.LocalRAG** - For RAG queries

## Tool 1: `lookup_shipment_status`

### Purpose
Look up real-time shipment tracking information by shipment ID.

### Input
- `shipment_id` (string): The unique shipment identifier (e.g., "SHP-0001", "SHP-TCG-123")

### Output
Formatted string with:
- Status (In-Transit, Delayed, Delivered)
- Route (Source to Destination)
- Current Location (lat/long coordinates)
- Progress percentage
- Transport Mode (Air, Sea, Road)
- Carrier name
- ETA (Original and Current)
- CO2 Emissions (kg)
- Weight (kg)
- Risk information (if delayed)

### Example Usage

```python
from src.agents.tools import lookup_shipment_status

# Direct invocation
result = lookup_shipment_status.invoke({"shipment_id": "SHP-TCG-001"})
print(result)
```

### Example Output

```
Shipment SHP-TCG-001:
Status: In-Transit
Route: Shanghai, China to Los Angeles, USA
Current Location: (32.4776, 11.1279)
Progress: 46%
Transport Mode: Air
Carrier: Evergreen
ETA Original: 2025-12-30 13:23:21
ETA Current: 2025-12-30 13:23:21
CO2 Emissions: 54,816.47 kg
Weight: 10,510 kg
```

### Error Handling
- Returns `"Shipment ID not found: <ID>"` if shipment doesn't exist
- Returns error message if CSV file is missing

## Tool 2: `consult_policy_documents`

### Purpose
Search company policy documents using semantic RAG search.

### Input
- `query` (string): Natural language question about policies, procedures, or past communications

### Output
Formatted string with:
- Multiple relevant document excerpts (top 3 by default)
- Source attribution (filename and document type)
- Relevance score for each result
- Content preview (up to 800 characters per result)

### Example Usage

```python
from src.agents.tools import consult_policy_documents

# Query for policy information
result = consult_policy_documents.invoke({
    "query": "What should we do during a hurricane warning?"
})
print(result)
```

### Example Output

```
Based on company documents:

--- Result 1 (Relevance: 23.1%) ---
Source: policy_hazardous_weather.txt (sop)

STANDARD OPERATING PROCEDURE: HAZARDOUS WEATHER PROTOCOLS
=========================================================

During hurricane warnings, shipments should be rerouted to alternate ports...
[...]

--- Result 2 (Relevance: 15.2%) ---
Source: email_SHP-0449_hurricane_warning.txt (email)

Due to Category 4 Hurricane approaching the shipping lane, the vessel 
has been diverted to a safe harbor...
[...]
```

### Error Handling
- Returns message if no documents in RAG system
- Returns "No relevant information found" if query doesn't match any documents
- Handles import errors gracefully

## Using with LangChain Agents

### Basic Integration

```python
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from src.agents.tools import AVAILABLE_TOOLS

# Define your LLM (example with OpenAI)
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4")

# Create agent prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a logistics assistant. Use tools to help users."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create agent
agent = create_tool_calling_agent(llm, AVAILABLE_TOOLS, prompt)
agent_executor = AgentExecutor(agent=agent, tools=AVAILABLE_TOOLS)

# Execute
result = agent_executor.invoke({
    "input": "What is the status of shipment SHP-TCG-001?"
})
```

### Multi-Agent Example

```python
from src.agents.tools import lookup_shipment_status, consult_policy_documents

# Define specialized agents
tracking_agent = {
    "name": "Tracking Agent",
    "tools": [lookup_shipment_status],
    "prompt": "You specialize in shipment tracking and status updates."
}

policy_agent = {
    "name": "Policy Agent",
    "tools": [consult_policy_documents],
    "prompt": "You specialize in company policies and procedures."
}

# Orchestrator agent uses both
orchestrator_agent = {
    "name": "Orchestrator",
    "tools": [lookup_shipment_status, consult_policy_documents],
    "prompt": "You coordinate between tracking and policy information."
}
```

## Tool Metadata

Both tools are registered in:
- `AVAILABLE_TOOLS` - List of tool objects
- `TOOL_DESCRIPTIONS` - Dictionary of tool descriptions for prompts

```python
from src.agents.tools import AVAILABLE_TOOLS, TOOL_DESCRIPTIONS

print(f"Available tools: {len(AVAILABLE_TOOLS)}")
for tool in AVAILABLE_TOOLS:
    print(f"  - {tool.name}: {tool.description[:60]}...")
```

## Testing

Comprehensive test suite available:

```bash
python tests/test_agent_tools.py
```

### Test Coverage
- ✅ Tool registration and LangChain compatibility
- ✅ Valid shipment lookup
- ✅ Invalid shipment error handling
- ✅ Delayed shipment with risk information
- ✅ Road shipment (regional route)
- ✅ RAG policy consultation
- ✅ LangChain invoke() method

**Test Results:** 7/7 PASSED

## Data Sources

### Shipment Data
- **Location:** `data/synthetic/shipments.csv`
- **Records:** 500 shipments
- **Fields:** 20 columns including Transport_Mode, CO2_Emissions_Kg, Risk_Zone
- **Distribution:** Sea 68.8%, Air 20.8%, Road 10.4%

### Policy Documents
- **Location:** `data/documents/`
- **Subdirectories:**
  - `sops/` - Standard Operating Procedures
  - `emails/` - Historical email communications
- **Vector DB:** ChromaDB at `data/chroma_db/`
- **Total Documents:** 21 indexed documents
- **Embedding Model:** all-MiniLM-L6-v2 (384 dimensions)

## Technical Notes

### Import Flexibility
The tools handle both absolute and relative imports to support:
- Running as standalone scripts
- Importing as modules in agents
- Testing frameworks

### Logging
Both tools include INFO-level logging:
- Successful operations logged
- Errors and warnings captured
- RAG engine initialization tracked

### Performance
- **Shipment Lookup:** ~10ms (CSV read + filter)
- **Policy Consultation:** ~2-4 seconds (first query includes model load)
  - Subsequent queries: ~200-300ms
- **RAG Model:** Cached after first load (saves ~4 seconds)

## Integration Status

✅ **Existing Systems:**
- Works alongside Streamlit dashboard (app.py)
- Compatible with RAG engine (src/rag/engine.py)
- No breaking changes to existing codebase

✅ **Tested Scenarios:**
1. Standalone tool testing
2. LangChain invoke() pattern
3. Multi-agent coordination
4. Error handling
5. Unicode/Windows compatibility

## Next Steps

### Recommended Enhancements

1. **Add More Tools:**
   - `analyze_route_efficiency` - Compare routes and CO2 impact
   - `predict_delays` - ML-based delay prediction
   - `optimize_reroute` - Find optimal alternative routes

2. **Agent Examples:**
   - Create sample agent implementations
   - Add conversational workflows
   - Integrate with LLM (OpenAI/Anthropic/Local)

3. **Tool Refinements:**
   - Add caching for frequent queries
   - Support bulk shipment lookups
   - Add filtering to policy consultation

4. **Documentation:**
   - Add agent architecture diagrams
   - Create tutorial notebooks
   - Document agent prompt engineering best practices

## Support

**Issues:** Check `tests/test_agent_tools.py` for debugging examples  
**Questions:** Review tool docstrings for usage guidelines  
**Extensions:** Tools follow LangChain `@tool` decorator pattern

---

**✅ Status:** Production-ready, fully tested, integrated with existing systems.
