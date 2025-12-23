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
    """
    messages: Sequence[BaseMessage]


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
    
    Routing Logic:
    - Contains "quote", "price", "cost" -> "sales"
    - Contains "SHP-" or "shipment" or "where" -> "tracker"
    - Contains "policy", "rules", "customs", "why" -> "knowledge_base"
    - Otherwise -> "general_chat"
    
    Args:
        state: Current agent state with messages
        
    Returns:
        Name of the next node to route to
    """
    # Get the last user message
    messages = state["messages"]
    last_message = messages[-1].content.lower() if messages else ""
    
    logger.info(f"[SUPERVISOR] Routing query: '{last_message[:100]}'")
    
    # Routing keywords
    tracker_keywords = ["shp-", "shipment", "where", "status", "track", "location"]
    knowledge_keywords = ["policy", "rules", "customs", "why", "procedure", "sop", "hurricane", "strike"]
    sales_keywords = ["quote", "price", "cost", "how much", "pricing", "rate", "buy"]
    
    # Check for sales/quote queries (highest priority for commercial queries)
    for keyword in sales_keywords:
        if keyword in last_message:
            logger.info(f"[SUPERVISOR] -> Routing to SALES (matched: '{keyword}')")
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
    
    # Add AI response to messages
    return {
        "messages": messages + [AIMessage(content=response)]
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
    
    # Add AI response to messages
    return {
        "messages": messages + [AIMessage(content=response)]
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
    
    # Add AI response to messages
    return {
        "messages": messages + [AIMessage(content=response)]
    }


def sales_agent_node(state: AgentState) -> AgentState:
    """
    Sales agent node - handles pricing quotes and rate inquiries.
    
    Processes customer requests for shipping quotes by extracting
    route details and calculating pricing with margin.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with quote response
    """
    messages = state["messages"]
    user_query = messages[-1].content if messages else ""
    
    logger.info("[SALES] Processing quote request...")
    
    try:
        # Invoke the calculate_quote tool
        result = calculate_quote.invoke({"query": user_query})
        response = f"**Sales Quote:**\n\n{result}"
        logger.info("[SALES] Successfully generated quote")
    except Exception as e:
        response = f"I encountered an error generating your quote: {str(e)}"
        logger.error(f"[SALES] Error: {str(e)}")
    
    # Add AI response to messages
    return {
        "messages": messages + [AIMessage(content=response)]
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
    
    # Create initial state
    initial_state = {
        "messages": [HumanMessage(content=user_input)]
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
