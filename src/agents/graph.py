"""
LangGraph Multi-Agent Orchestration
====================================
Senior AI Architect Implementation
Date: December 22, 2025

Purpose:
- Orchestrate multiple agents using LangGraph state machine
- Route user queries to specialized agents based on keywords
- Provide unified interface for multi-agent system

Architecture:
- Supervisor: Keyword-based routing (fast, no LLM required)
- Tracker Node: Shipment status lookups
- Knowledge Base Node: Policy/procedure consultation
- Sales Node: Quote generation and pricing
- General Chat Node: Fallback for general queries

State Flow:
User Input -> Supervisor (Router) -> [Tracker | Knowledge_Base | Sales | General_Chat] -> Response
"""

import re
import logging
import sys
import os
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

# Import our custom tools (handle both module and script execution)
try:
    from src.agents.tools import lookup_shipment_status, consult_policy_documents, calculate_quote
except ImportError:
    # Fallback for when running as standalone script
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from src.agents.tools import lookup_shipment_status, consult_policy_documents, calculate_quote

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# STATE DEFINITION
# ============================================================================

class AgentState(TypedDict):
    """
    State object passed between nodes in the graph.
    
    Contains:
        messages: List of conversation messages (user and AI)
        is_priority: Boolean flag indicating urgent/priority request (for revenue mode)
    """
    messages: Sequence[BaseMessage]
    is_priority: bool


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def extract_shipment_id(text: str) -> str:
    """
    Extract shipment ID from text using regex.
    
    Looks for patterns like SHP-0001, SHP-TCG-123, etc.
    
    Args:
        text: Input text to search
        
    Returns:
        Shipment ID if found, empty string otherwise
    """
    # Pattern: SHP- followed by alphanumeric and hyphens
    pattern = r'(SHP-[A-Z0-9-]+)'
    match = re.search(pattern, text.upper())
    
    if match:
        return match.group(1)
    return ""


# ============================================================================
# SUPERVISOR NODE (KEYWORD-BASED ROUTER)
# ============================================================================

def supervisor_node(state: AgentState) -> str:
    """
    Supervisor node that routes queries to appropriate specialized agents.
    
    Uses keyword-based routing for fast, reliable local execution without LLM.
    Performance: Sub-100ms routing decisions (keyword-based, no LLM calls).
    
    Routing Logic:
    - Contains "quote", "price", "cost" -> "sales"
    - Contains "SHP-" or "shipment" or "where" -> "tracker"
    - Contains "policy", "rules", "customs", "why" -> "knowledge_base"
    - Otherwise -> "general_chat"
    
    Urgency Detection:
    - Detects urgency keywords: "fast", "urgent", "emergency", "asap", "rush", "priority"
    - Sets is_priority=True in state for revenue mode activation
    
    Args:
        state: Current agent state with messages
        
    Returns:
        Name of the next node to route to
    """
    # Get the last user message
    messages = state["messages"]
    last_message = messages[-1].content.lower() if messages else ""
    
    logger.info(f"[SUPERVISOR] Routing query: '{last_message[:100]}'")
    
    # ========================================================================
    # URGENCY DETECTION (Keyword-based, sub-100ms)
    # ========================================================================
    urgency_keywords = ["fast", "urgent", "emergency", "asap", "rush", "priority", "express"]
    
    is_priority = False
    for keyword in urgency_keywords:
        if keyword in last_message:
            is_priority = True
            logger.info(f"[SUPERVISOR] Urgency detected ('{keyword}') -> is_priority=True")
            break
    
    # Update state with priority flag
    state["is_priority"] = is_priority
    
    # ========================================================================
    # ROUTING KEYWORDS
    # ========================================================================
    tracker_keywords = ["shp-", "shipment", "where", "status", "track", "location"]
    knowledge_keywords = ["policy", "rules", "customs", "why", "procedure", "sop", "hurricane", "strike"]
    sales_keywords = ["quote", "price", "cost", "how much", "pricing", "rate", "buy", "fastest", "cheapest", "quickest", "economical", "budget"]
    
    # Check for sales/quote queries (highest priority for commercial queries)
    for keyword in sales_keywords:
        if keyword in last_message:
            priority_label = " [PRIORITY MODE]" if is_priority else ""
            logger.info(f"[SUPERVISOR] -> Routing to SALES (matched: '{keyword}'){priority_label}")
            return "sales"
    
    # Check for shipment tracking queries
    for keyword in tracker_keywords:
        if keyword in last_message:
            logger.info(f"[SUPERVISOR] -> Routing to TRACKER (matched: '{keyword}')")
            return "tracker"
    
    # Check for policy/knowledge queries
    for keyword in knowledge_keywords:
        if keyword in last_message:
            logger.info(f"[SUPERVISOR] -> Routing to KNOWLEDGE_BASE (matched: '{keyword}')")
            return "knowledge_base"
    
    # Default to general chat
    logger.info("[SUPERVISOR] -> Routing to GENERAL_CHAT (no specific keywords)")
    return "general_chat"


# ============================================================================
# AGENT NODES
# ============================================================================

def tracker_node(state: AgentState) -> AgentState:
    """
    Tracker agent node - handles shipment status queries.
    
    Extracts shipment ID from the query and uses lookup_shipment_status tool.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with tracker's response
    """
    messages = state["messages"]
    is_priority = state.get("is_priority", False)
    last_message = messages[-1].content
    
    logger.info("[TRACKER] Processing shipment query...")
    
    # Extract shipment ID
    shipment_id = extract_shipment_id(last_message)
    
    if not shipment_id:
        response = """I'd be happy to help you track a shipment! 
        
Please provide a shipment ID in the format SHP-XXXX or SHP-XXX-XXX.

Example: "What is the status of SHP-TCG-001?"
"""
        logger.warning("[TRACKER] No shipment ID found in query")
    else:
        # Use the lookup tool
        try:
            result = lookup_shipment_status.invoke({"shipment_id": shipment_id})
            response = f"**Shipment Tracking Result:**\n\n{result}"
            logger.info(f"[TRACKER] Successfully looked up {shipment_id}")
        except Exception as e:
            response = f"Error looking up shipment {shipment_id}: {str(e)}"
            logger.error(f"[TRACKER] Error: {str(e)}")
    
    # Add AI response to messages, preserve is_priority
    return {
        "messages": messages + [AIMessage(content=response)],
        "is_priority": is_priority
    }


def knowledge_base_node(state: AgentState) -> AgentState:
    """
    Knowledge base agent node - handles policy and procedure queries.
    
    Uses RAG system via consult_policy_documents tool.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with knowledge base's response
    """
    messages = state["messages"]
    is_priority = state.get("is_priority", False)
    last_message = messages[-1].content
    
    logger.info("[KNOWLEDGE_BASE] Processing policy query...")
    
    try:
        # Use the RAG consultation tool
        result = consult_policy_documents.invoke({"query": last_message})
        response = f"**Policy & Procedures:**\n\n{result}"
        logger.info("[KNOWLEDGE_BASE] Successfully retrieved policy documents")
    except Exception as e:
        response = f"I encountered an error accessing policy documents: {str(e)}"
        logger.error(f"[KNOWLEDGE_BASE] Error: {str(e)}")
    
    # Add AI response to messages, preserve is_priority
    return {
        "messages": messages + [AIMessage(content=response)],
        "is_priority": is_priority
    }


def general_chat_node(state: AgentState) -> AgentState:
    """
    General chat agent node - handles general queries and fallback.
    
    Provides helpful guidance when query doesn't match specific agents.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with general chat response
    """
    messages = state["messages"]
    is_priority = state.get("is_priority", False)
    
    logger.info("[GENERAL_CHAT] Processing general query...")
    
    response = """Hello! I'm your Unified Logistics Intelligence assistant. 👋

I can help you with:

📦 **Shipment Tracking**
   - Ask about any shipment using its ID (e.g., "What's the status of SHP-TCG-001?")
   - Get location, ETA, transport mode, and CO2 emissions
   - View risk alerts for delayed shipments

� **Quote Generation**
   - Get instant shipping quotes (e.g., "Quote Shanghai to LA Air 500kg")
   - Compare rates for different transport modes
   - View carrier options and transit times
   - Pricing includes 15% margin

�📋 **Policy & Procedures**
   - Ask about company policies (e.g., "What's the hurricane policy?")
   - Get information on customs procedures
   - Learn about port strike contingencies
   - Review standard operating procedures (SOPs)

💬 **General Help**
   - Ask me anything about logistics operations
   - Request information about routes and carriers
   - Learn about our green logistics initiatives

What would you like to know?"""
    
    logger.info("[GENERAL_CHAT] Provided help menu")
    
    # Add AI response to messages, preserve is_priority
    return {
        "messages": messages + [AIMessage(content=response)],
        "is_priority": is_priority
    }


def sales_agent_node(state: AgentState) -> AgentState:
    """
    Sales agent node - handles pricing quotes and rate inquiries.
    
    Processes customer requests for shipping quotes by extracting
    route details and calculating pricing with margin.
    
    Enhanced Features:
    - Handles incomplete queries (e.g., "to Dallas" without source)
    - Checks conversation history for recent shipments
    - Auto-extracts Source and Weight from previous shipments
    - Falls back to user prompt if no history available
    
    Activates revenue mode when is_priority=True (urgency detected).
    
    Args:
        state: Current agent state with is_priority flag
        
    Returns:
        Updated state with quote response
    """
    messages = state["messages"]
    is_priority = state.get("is_priority", False)
    user_query = messages[-1].content if messages else ""
    
    # Log priority mode activation
    if is_priority:
        logger.info("[SALES] *** PRIORITY/REVENUE MODE ACTIVATED ***")
    
    logger.info("[SALES] Processing quote request...")
    
    # ========================================================================
    # HANDLE INCOMPLETE QUERIES
    # ========================================================================
    
    # Check if query is potentially incomplete (has destination but no origin/weight)
    query_lower = user_query.lower()
    has_mode = any(mode in query_lower for mode in ["air", "sea", "road", "ocean", "truck"])
    has_weight = re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|tons?|tonnes?|kilograms?)', query_lower)
    has_origin = re.search(r'\bfrom\s+\w+', query_lower) or re.search(r'(shanghai|mumbai|london|los angeles|rotterdam|singapore|hamburg|bangkok|kuala lumpur|new york|dubai|chicago|dallas|seattle|amsterdam|paris|delhi|beijing|jakarta)', query_lower)
    has_destination = re.search(r'\bto\s+\w+', query_lower) or re.search(r'(shanghai|mumbai|london|los angeles|rotterdam|singapore|hamburg|bangkok|kuala lumpur|new york|dubai|chicago|dallas|seattle|amsterdam|paris|delhi|beijing|jakarta)', query_lower)
    
    # Query is incomplete if it matches these patterns:
    # 1. Only has "to <dest>" without source (e.g., "to Dallas Air")
    # 2. Has mode but no weight (e.g., "Air route to LA")
    # Both conditions must be true AND we need origin/weight
    is_only_destination = re.search(r'^\s*(?:quote\s+)?to\s+\w+', query_lower) is not None
    is_vague_query = has_mode and not has_weight and not has_origin and len(query_lower) < 30
    
    incomplete_indicators = [
        is_only_destination,
        is_vague_query,
    ]
    
    enhanced_query = user_query
    
    if any(incomplete_indicators):
        logger.info("[SALES] Incomplete query detected - checking conversation history...")
        
        # Search for recent shipment IDs in conversation history
        last_shipment_id = None
        last_shipment_source = None
        last_shipment_weight = None
        
        for msg in reversed(messages[:-1]):  # Check all messages except current query
            msg_content = msg.content.upper()
            shipment_match = re.search(r'(SHP-[A-Z0-9-]+)', msg_content)
            
            if shipment_match:
                last_shipment_id = shipment_match.group(1)
                logger.info(f"[SALES] Found recent shipment in history: {last_shipment_id}")
                
                # Try to load shipment details from CSV
                try:
                    import pandas as pd
                    csv_path = os.path.join("data", "synthetic", "shipments.csv")
                    if os.path.exists(csv_path):
                        df = pd.read_csv(csv_path)
                        shipment = df[df['ShipmentID'].str.upper() == last_shipment_id.upper()]
                        
                        if not shipment.empty:
                            ship = shipment.iloc[0]
                            last_shipment_source = ship['Source']
                            last_shipment_weight = ship['Weight_Kg']
                            logger.info(f"[SALES] Extracted source='{last_shipment_source}', weight={last_shipment_weight}kg from {last_shipment_id}")
                            break
                except Exception as e:
                    logger.warning(f"[SALES] Could not retrieve shipment details: {str(e)}")
        
        # If we found a previous shipment, enhance the query
        if last_shipment_source and last_shipment_weight:
            enhanced_query = f"{user_query} from {last_shipment_source} {last_shipment_weight}kg"
            logger.info(f"[SALES] Enhanced incomplete query: '{enhanced_query}'")
        elif any(incomplete_indicators):
            # Query still incomplete and no history found
            logger.warning("[SALES] Query incomplete and no shipment history found")
            response = """❌ **Incomplete Quote Request**

I couldn't find all the details needed for your quote. You're missing:

"""
            if not has_weight:
                response += "• **Weight** (e.g., 500kg, 2.5 tons)\n"
            if "from" not in query_lower:
                response += "• **Origin/Source** city or location\n"
            
            response += """
**Suggestions:**

1. **Complete the quote details:**
   Example: "Quote from Shanghai to Dallas Air 500kg"

2. **Reference a recent shipment:**
   If you mentioned a shipment ID earlier (e.g., SHP-0034), I can automatically use its source and weight!

Please provide the missing information or reference a previous shipment."""
            
            return {
                "messages": messages + [AIMessage(content=response)],
                "is_priority": is_priority
            }
    
    # ========================================================================
    # GENERATE QUOTE
    # ========================================================================
    
    try:
        # Invoke the calculate_quote tool with original or enhanced query
        result = calculate_quote.invoke({"query": enhanced_query})
        response = f"**Sales Quote:**\n\n{result}"
        logger.info("[SALES] Successfully generated quote")
    except Exception as e:
        response = f"I encountered an error generating your quote: {str(e)}"
        logger.error(f"[SALES] Error: {str(e)}")
    
    # Add AI response to messages, preserve is_priority
    return {
        "messages": messages + [AIMessage(content=response)],
        "is_priority": is_priority
    }


# ============================================================================
# CONDITIONAL ROUTING FUNCTION
# ============================================================================

def route_query(state: AgentState) -> str:
    """
    Conditional edge function that determines next node based on supervisor.
    
    Args:
        state: Current agent state
        
    Returns:
        Name of next node ("tracker", "knowledge_base", or "general_chat")
    """
    return supervisor_node(state)


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def create_agent_graph():
    """
    Create and compile the LangGraph agent workflow.
    
    Graph Structure:
        START -> supervisor -> [tracker | knowledge_base | general_chat] -> END
    
    Returns:
        Compiled runnable graph
    """
    logger.info("="*70)
    logger.info("BUILDING LANGGRAPH MULTI-AGENT SYSTEM")
    logger.info("="*70)
    
    # Initialize state graph
    workflow = StateGraph(AgentState)
    
    # Add agent nodes
    workflow.add_node("tracker", tracker_node)
    workflow.add_node("knowledge_base", knowledge_base_node)
    workflow.add_node("general_chat", general_chat_node)
    workflow.add_node("sales", sales_agent_node)
    
    logger.info("✓ Added 4 agent nodes: tracker, knowledge_base, general_chat, sales")
    
    # Set entry point with conditional routing
    workflow.set_conditional_entry_point(
        route_query,
        {
            "tracker": "tracker",
            "knowledge_base": "knowledge_base",
            "general_chat": "general_chat",
            "sales": "sales"
        }
    )
    
    logger.info("✓ Set conditional entry point with supervisor routing")
    
    # All nodes end after executing
    workflow.add_edge("tracker", END)
    workflow.add_edge("knowledge_base", END)
    workflow.add_edge("general_chat", END)
    workflow.add_edge("sales", END)
    
    logger.info("✓ Added terminal edges")
    
    # Compile the graph
    app = workflow.compile()
    
    logger.info("✓ Graph compiled successfully")
    logger.info("="*70)
    logger.info("MULTI-AGENT SYSTEM READY")
    logger.info("="*70)
    
    return app


# ============================================================================
# GLOBAL GRAPH INSTANCE (Lazy initialization)
# ============================================================================

_agent_graph = None


def get_agent_graph():
    """
    Get or create the global agent graph instance.
    
    Uses lazy initialization to avoid building graph on import.
    
    Returns:
        Compiled agent graph
    """
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = create_agent_graph()
    return _agent_graph


# ============================================================================
# PUBLIC API
# ============================================================================

def run_agent(user_input: str) -> str:
    """
    Run the multi-agent system with user input.
    
    This is the main public API function for the agent system.
    
    Args:
        user_input: User's natural language query
        
    Returns:
        Agent's response as a string
        
    Example:
        >>> response = run_agent("What is the status of SHP-TCG-001?")
        >>> print(response)
        Shipment SHP-TCG-001:
        Status: In-Transit
        Route: Shanghai, China to Los Angeles, USA
        ...
    """
    logger.info("\n" + "="*70)
    logger.info("AGENT INVOCATION")
    logger.info("="*70)
    logger.info(f"User Input: {user_input}")
    
    # Get the graph
    app = get_agent_graph()
    
    # Create initial state with is_priority flag (will be set by supervisor)
    initial_state = {
        "messages": [HumanMessage(content=user_input)],
        "is_priority": False  # Default; supervisor_node will update if urgency detected
    }
    
    # Run the graph
    try:
        result = app.invoke(initial_state)
        
        # Extract final AI message
        final_messages = result["messages"]
        if final_messages and len(final_messages) > 1:
            # Get the last AI message
            final_response = final_messages[-1].content
            logger.info("✓ Agent execution completed successfully")
            logger.info("="*70)
            return final_response
        else:
            logger.warning("No response generated")
            return "I'm sorry, I couldn't process your request."
            
    except Exception as e:
        error_msg = f"Error running agent: {str(e)}"
        logger.error(error_msg)
        logger.error("="*70)
        return error_msg


# ============================================================================
# TESTING & DEBUGGING
# ============================================================================

if __name__ == "__main__":
    """
    Test the agent system with various queries.
    """
    print("\n" + "="*70)
    print("TESTING LANGGRAPH MULTI-AGENT SYSTEM")
    print("="*70)
    
    test_queries = [
        # Tracker queries
        "What is the status of SHP-TCG-001?",
        "Where is shipment SHP-0034?",
        
        # Knowledge base queries
        "What is the policy for hurricane warnings?",
        "What should we do during port strikes?",
        
        # General queries
        "Hello, what can you help me with?",
        "How does your system work?",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*70}")
        print(f"TEST {i}: {query}")
        print("="*70)
        
        response = run_agent(query)
        
        print("\nRESPONSE:")
        print("-"*70)
        print(response[:500])  # Print first 500 chars
        if len(response) > 500:
            print("...[truncated]")
        print()
    
    print("="*70)
    print("TESTING COMPLETE")
    print("="*70)
