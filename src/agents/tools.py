"""
Multi-Agent System Tools
=========================
Senior AI Engineer Implementation
Date: December 22, 2025

Purpose:
- Define tools for LangChain multi-agent systems
- Provide shipment lookup and policy consultation capabilities
- Enable agents to access structured data and RAG system

Tools:
1. lookup_shipment_status: Query shipment data from CSV
2. consult_policy_documents: Query RAG engine for policy information
"""

import pandas as pd
import os
from typing import Optional
from langchain_core.tools import tool
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def lookup_shipment_status(shipment_id: str) -> str:
    """
    Look up the current status and details of a shipment by its ID.
    
    Use this tool when you need to find information about a specific shipment,
    including its status, location, ETA, transport mode, and carbon emissions.
    
    Args:
        shipment_id: The unique shipment identifier (e.g., "SHP-0001", "SHP-TCG-123")
    
    Returns:
        A formatted string with shipment details including:
        - Status (In-Transit, Delayed, Delivered)
        - Current Location (coordinates)
        - ETA (Estimated Time of Arrival)
        - Transport Mode (Air, Sea, Road)
        - CO2 Emissions (in kg)
        - Additional risk information if applicable
    
    Example:
        >>> lookup_shipment_status("SHP-0001")
        "Shipment SHP-0001:
        Status: In-Transit
        Current Location: (35.12, -118.45)
        ETA: 2025-12-30 14:30:00
        Transport Mode: Air
        CO2 Emissions: 45,230.50 kg
        Progress: 67%"
    """
    try:
        # Define the path to the shipments CSV
        csv_path = os.path.join("data", "synthetic", "shipments.csv")
        
        # Check if file exists
        if not os.path.exists(csv_path):
            logger.error(f"Shipments CSV not found at: {csv_path}")
            return f"Error: Shipments database not found. Please ensure data has been generated."
        
        # Load the shipments data
        logger.info(f"Loading shipments data from: {csv_path}")
        df = pd.read_csv(csv_path)
        
        # Search for the shipment ID (case-insensitive)
        shipment = df[df['ShipmentID'].str.upper() == shipment_id.upper()]
        
        # Check if shipment was found
        if shipment.empty:
            logger.warning(f"Shipment ID not found: {shipment_id}")
            return f"""❌ **Shipment Not Found**

I couldn't find any shipment with ID: **{shipment_id}**

Please verify:
• The shipment ID is correct (format: SHP-XXXX)
• The shipment exists in the system
• There are no typos in the ID

Try searching with a different shipment ID or check our records for the correct identifier."""
        
        # Extract shipment details
        ship = shipment.iloc[0]
        
        # Format the response with bullet points for better readability
        result = f"""**Shipment Tracking Result:**

**{ship['ShipmentID']}**

• **Status:** {ship['Status']}
• **Route:** {ship['Source']} to {ship['Destination']}
• **Current Location:** ({ship['Current_Lat']:.4f}, {ship['Current_Long']:.4f})
• **Progress:** {ship['Progress_Pct']:.0f}%
• **Transport Mode:** {ship['Transport_Mode']}
• **Carrier:** {ship['Carrier']}
• **ETA Original:** {ship['ETA_Original']}
• **ETA Current:** {ship['ETA_Current']}
• **CO2 Emissions:** {ship['CO2_Emissions_Kg']:,.2f} kg
• **Weight:** {ship['Weight_Kg']:,.0f} kg"""
        
        # Add risk information if shipment is delayed
        if ship['Status'] == 'Delayed' and pd.notna(ship['Risk_Zone']):
            result += f"""

**⚠️ Risk Alert:**
• **Status:** DELAYED
• **Risk Zone:** {ship['Risk_Zone']}
• **Risk Factor:** {ship['Risk_Factor_Log']}"""
        
        logger.info(f"Successfully retrieved shipment: {shipment_id}")
        return result
        
    except Exception as e:
        error_msg = f"Error looking up shipment {shipment_id}: {str(e)}"
        logger.error(error_msg)
        return error_msg


@tool
def consult_policy_documents(query: str) -> str:
    """
    Search and retrieve information from company policy documents using RAG.
    
    Use this tool when you need to find information from:
    - Standard Operating Procedures (SOPs)
    - Email correspondence and communications
    - Company policies and guidelines
    - Historical decisions and precedents
    
    This tool uses semantic search to find the most relevant documents
    that answer your question.
    
    Args:
        query: A natural language question about company policies, procedures, or past communications
    
    Returns:
        A text response containing relevant information from the document corpus,
        including source attribution showing which documents were referenced.
    
    Example:
        >>> consult_policy_documents("What is the policy for hurricane delays?")
        "Based on company documents:
        
        According to SOP-HURRICANE-001:
        During hurricane warnings, shipments should be rerouted to alternate ports...
        
        Source: sop_hurricane_procedures.txt"
    """
    try:
        # Import the LocalRAG engine
        # Try both absolute and relative imports to support different execution contexts
        try:
            from src.rag.engine import LocalRAG
        except ImportError:
            # Fallback for when running as standalone script
            import sys
            import os
            # Add project root to path
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            from src.rag.engine import LocalRAG
        
        logger.info(f"Initializing RAG engine for query: {query}")
        
        # Initialize the RAG engine
        # Using default paths that match the project structure
        engine = LocalRAG(
            chroma_db_path="data/chroma_db",
            embedding_model="all-MiniLM-L6-v2",
            collection_name="logistics_documents"
        )
        
        # Check if the RAG system has been initialized with documents
        doc_count = engine.collection.count()
        if doc_count == 0:
            return """No documents found in the RAG system. 
            
Please run the document ingestion process first:
1. Ensure documents exist in data/documents/
2. Run: python -c "from src.rag.engine import LocalRAG; rag = LocalRAG(); rag.ingest_data()"
"""
        
        logger.info(f"Querying RAG engine with {doc_count} documents available")
        
        # Query the RAG engine
        results = engine.query(query, top_k=3)
        
        # Check if results were found
        if not results:
            return f"No relevant information found for query: {query}"
        
        # Extract relevant sections based on query keywords
        def extract_relevant_section(content: str, query: str, max_lines: int = 15) -> str:
            """Extract the most relevant section from document content."""
            lines = content.split('\n')
            query_lower = query.lower()
            
            # Check for specific level/section requests (e.g., "level 1", "level 2")
            import re
            level_match = re.search(r'level\s*(\d+)', query_lower)
            
            if level_match:
                # User is asking for a specific level - extract only that section
                level_num = level_match.group(1)
                level_pattern = f"LEVEL {level_num}"
                
                # Find the start of the requested level
                start_idx = -1
                for i, line in enumerate(lines):
                    if level_pattern in line.upper():
                        start_idx = i
                        break
                
                if start_idx >= 0:
                    # Find the end (next LEVEL heading or end of content)
                    end_idx = len(lines)
                    for i in range(start_idx + 1, len(lines)):
                        if re.match(r'^LEVEL \d+', lines[i].strip()):
                            end_idx = i
                            break
                    
                    # Return only the requested level section
                    return '\n'.join(lines[start_idx:end_idx])
            
            # Original scoring logic for non-level queries
            query_words = set(query_lower.split())
            
            # Score each line by relevance to query
            scored_lines = []
            for i, line in enumerate(lines):
                line_lower = line.lower()
                # Count matching words
                line_words = set(line_lower.split())
                matches = len(query_words & line_words)
                if matches > 0 or any(word in line_lower for word in query_words):
                    scored_lines.append((matches, i, line))
            
            if not scored_lines:
                # No specific matches, return first section
                return '\n'.join(lines[:max_lines])
            
            # Get the line with highest score
            scored_lines.sort(reverse=True)
            best_line_idx = scored_lines[0][1]
            
            # Extract context around the best matching line
            start_idx = max(0, best_line_idx - 3)
            end_idx = min(len(lines), best_line_idx + max_lines)
            
            return '\n'.join(lines[start_idx:end_idx])
        
        # Format the response with only the most relevant result
        # For most queries, showing the top result is sufficient
        result = results[0]
        content = result['content']
        
        # Properly extract metadata from nested structure
        metadata = result.get('metadata', {})
        source = metadata.get('source', 'Unknown')
        doc_type = metadata.get('doc_type', 'document')
        distance = result.get('distance', 0)
        
        # Extract relevant section
        relevant_section = extract_relevant_section(content, query)
        
        response = f"""**Policy Information:**

*Source: {source}*
*Document Type: {doc_type.upper()}*
*Relevance: {(1-distance)*100:.0f}%*

{relevant_section}
"""
        
        # Add a note if there are more relevant documents
        if len(results) > 1:
            response += f"\n*({len(results)-1} additional related document(s) available)*"
        
        logger.info(f"Successfully retrieved relevant section from {source}")
        
        return response
        
    except ImportError as e:
        error_msg = f"Error: Could not import RAG engine. Ensure src.rag.engine is available. Details: {str(e)}"
        logger.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error consulting policy documents: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for agent registration
AVAILABLE_TOOLS = [
    lookup_shipment_status,
    consult_policy_documents
]


# Tool descriptions for agent prompts
TOOL_DESCRIPTIONS = {
    "lookup_shipment_status": """
        Use this when you need real-time shipment tracking information.
        Input: A shipment ID (e.g., SHP-0001)
        Output: Complete shipment details including status, location, ETA, transport mode, and emissions.
    """,
    "consult_policy_documents": """
        Use this when you need to reference company policies, SOPs, or historical communications.
        Input: A natural language question
        Output: Relevant excerpts from documents with source attribution.
    """
}


if __name__ == "__main__":
    """
    Test the tools to ensure they work correctly.
    """
    print("=" * 70)
    print("TESTING MULTI-AGENT TOOLS")
    print("=" * 70)
    
    # Test 1: lookup_shipment_status
    print("\n[TEST 1] lookup_shipment_status")
    print("-" * 70)
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-TCG-001"})
    print(result)
    
    print("\n[TEST 2] lookup_shipment_status (non-existent)")
    print("-" * 70)
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-FAKE-999"})
    print(result)
    
    # Test 3: consult_policy_documents
    print("\n[TEST 3] consult_policy_documents")
    print("-" * 70)
    result = consult_policy_documents.invoke({"query": "What should we do during a hurricane warning?"})
    print(result)
    
    print("\n" + "=" * 70)
    print("TOOL TESTING COMPLETE")
    print("=" * 70)
