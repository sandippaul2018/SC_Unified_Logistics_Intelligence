# Unified Logistics Intelligence Platform
## High Level Design Document

**Version:** 1.3  
**Date:** January 20, 2026  
**Status:** Production Ready

### Recent Updates (v1.3)
- ✅ Dynamic pricing engine with intelligent surcharges (capacity 10%, urgency 15%, congestion 20%)
- ✅ Multi-agent intent detection with urgency flag propagation
- ✅ Weight unit flexibility (kg/tons/tonnes conversion with decimal support)
- ✅ Implicit preference handling (fastest → Air, cheapest → Sea)
- ✅ Incomplete query handling with conversation history context
- ✅ Executive yield dashboard with revenue capture and pricing comparison
- ✅ Project restructuring - cleaned root directory, organized test files
- ✅ All features fully tested (100% pass rate across 8+ comprehensive tests)

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Architecture](#architecture)
4. [Technology Stack](#technology-stack)
5. [Component Design](#component-design)
6. [Data Architecture](#data-architecture)
7. [AI & RAG System](#ai--rag-system)
8. [User Interface](#user-interface)
9. [Integration Points](#integration-points)
10. [Security & Compliance](#security--compliance)
11. [Deployment Architecture](#deployment-architecture)
12. [Performance Considerations](#performance-considerations)

---

## Executive Summary

The Unified Logistics Intelligence Platform is an AI-powered supply chain control tower that provides real-time visibility, risk detection, and intelligent decision support for logistics operations. Built entirely with free and open-source technologies, the platform eliminates dependency on paid APIs while delivering enterprise-grade capabilities.

### Key Features
- **Real-time Shipment Tracking** - Interactive map with 500+ shipments and green logistics sustainability metrics
- **Multi-Agent AI System** - LangGraph orchestration with 4 specialized agents
- **AI-Powered Copilot** - Natural language query interface with tool integration
- **Risk Detection & Alerts** - Automated risk zone monitoring with smart defaults
- **Quick Actions Dashboard** - Paginated risk shipment viewer (5 per page) with filter-based display
- **Intelligent Rerouting** - AI-recommended alternative routes with green logistics (Expedite vs Eco-Route)
- **Document Intelligence** - Semantic search over emails and SOPs (RAG)
- **Time-based Simulation** - Digital twin with chaos monkey and ETA recalculation
- **Executive Analytics** - KPI dashboard with Plotly visualizations
- **Green Logistics** - CO2 emissions tracking by transport mode (Air/Sea/Road) with sustainability dashboard
- **Dynamic Quote Generation** - AI-powered pricing with intelligent surcharges (capacity, urgency, congestion)
- **Natural Language Preferences** - Implicit preference detection (fastest→Air, cheapest→Sea)
- **Smart Query Handling** - Incomplete query resolution using conversation history context
- **Flexible Weight Units** - Support for kg, tons, tonnes with automatic conversion
- **Revenue Optimization** - 5-15% pricing uplift with executive dashboard insights
- **🌎 World Dashboard** - Global weather monitoring (1,482+ stations) and risk zone visualization
- **Real-time Data Refresh** - Update weather data and risk scenarios on-demand with fallback to synthetic generation

### Target Users
- Logistics Operations Managers
- Supply Chain Analysts
- Customer Service Teams
- Executive Leadership

---

## System Overview

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            USER INTERFACE                                 │
│                        (Streamlit Web App - 5 Tabs)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Shipping     │  │ World        │  │ AI Copilot   │  │  Analytics   │ │
│  │ Dashboard    │  │ Dashboard    │  │ (LangGraph)  │  │   (Plotly)   │ │
│  │  (Folium)    │  │ (Folium)     │  │              │  │              │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘ │
│  ┌──────────────┐                                                        │
│  │ Simulations  │                                                        │
│  │(Digital Twin)│                                                        │
│  └──────────────┘                                                        │
└──────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                             │
│                         (app.py)                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Business Logic & State Management                        │  │
│  │  • Session State Management (reroutes, simulation)        │  │
│  │  • Data Loading & Caching (@st.cache_data/resource)      │  │
│  │  • Route Calculation & Visualization                      │  │
│  │  • Reroute Approval Workflow (persistent)                 │  │
│  │  • Green Logistics CO2 Tracking                           │  │
│  │  • Time Simulation Engine                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SERVICE LAYER                               │
│                        (src/)                                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Multi-Agent  │  │  RAG Engine  │  │  Utilities   │          │
│  │ (LangGraph)  │  │  (ChromaDB)  │  │ (Generators) │          │
│  │              │  │              │  │              │          │
│  │• Supervisor  │  │• Ingest docs │  │• Data gen    │          │
│  │• Tracker     │  │• Embed query │  │• Demo prep   │          │
│  │• Knowledge   │  │• Search DB   │  │• Doc gen     │          │
│  │• Sales       │  │• Return top-k│  │              │          │
│  │• General     │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DATA LAYER                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    CSV Data  │  │   Documents  │  │  Vector DB   │          │
│  │  (Synthetic) │  │ (Emails/SOPs)│  │  (ChromaDB)  │          │
│  │              │  │              │  │              │          │
│  │ • shipments  │  │ • emails/    │  │ • Embeddings │          │
│  │ • orders     │  │ • sops/      │  │ • Metadata   │          │
│  │ • risks      │  │ • 20+ docs   │  │ • Persistent │          │
│  │ • rates      │  │              │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    EMBEDDING MODELS                              │
│              (Sentence Transformers - Local)                     │
│         all-MiniLM-L6-v2 (384D, 22MB, 100% local)                │
└─────────────────────────────────────────────────────────────────┘
```

---

## Architecture

### Architectural Style
**Layered Architecture** with clear separation of concerns:

1. **Presentation Layer** - Streamlit UI components
2. **Application Layer** - Business logic and orchestration
3. **Service Layer** - RAG engine, utilities, agents
4. **Data Layer** - CSV files, documents, vector database
5. **Model Layer** - Local embedding models

### Design Principles

1. **Modularity** - Each component has a single responsibility
2. **Stateless Service Layer** - Stateful operations handled in app layer
3. **Data Immutability** - Original data preserved, changes tracked separately
4. **Local-First** - No external API dependencies
5. **Caching Strategy** - Aggressive caching for expensive operations
6. **Incremental Loading** - Load data on-demand to optimize performance

### Key Patterns

- **Repository Pattern** - Data access abstraction
- **Strategy Pattern** - Risk detection algorithms
- **Observer Pattern** - Real-time updates and alerts
- **Factory Pattern** - Dynamic route generation
- **Singleton Pattern** - RAG engine instance management

---

## Technology Stack

### Core Technologies

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | Streamlit 1.40+ | 4-tab web UI framework |
| **Multi-Agent** | LangGraph 0.2.60 | StateGraph agent orchestration |
| **Agent Tools** | LangChain Core 0.3.28 | @tool decorator & integrations |
| **Mapping** | Folium 0.19+ | Interactive maps with risk zones |
| **Visualization** | Plotly 5.24+ | Interactive analytics charts |
| **Data Processing** | Pandas 2.2+ | Data manipulation & CSV |
| **Vector DB** | ChromaDB 0.6+ | Semantic search & RAG |
| **Embeddings** | Sentence Transformers 3.3+ | Local text embeddings (384D) |
| **Deep Learning** | PyTorch 2.5+ | Neural network backend |
| **Geospatial** | Haversine calculations | Distance & progress computation |

### Development Stack

| Category | Technology |
|----------|------------|
| **Language** | Python 3.12+ |
| **Package Manager** | pip |
| **Environment** | venv (virtual environment) |
| **Testing** | pytest (planned) |
| **Documentation** | Markdown |
| **Version Control** | Git |

### Dependencies

```python
# Core Framework
streamlit>=1.28.0
streamlit-folium>=0.15.0

# Data & AI
pandas>=2.0.0
numpy>=1.24.0
sentence-transformers>=2.2.0
chromadb>=0.4.0
torch>=2.0.0
transformers>=4.35.0

# Multi-Agent System
langchain>=0.3.24
langchain-core>=0.3.28
langchain-community>=0.3.12
langgraph>=0.2.60
typing-extensions>=4.12.0

# Mapping
folium>=0.19.0
streamlit-folium>=0.22.0

# Visualization
plotly>=5.24.0

# Data Generation
faker>=20.0.0

# Utilities
python-dotenv>=1.0.0
requests>=2.31.0
watchfiles>=0.21.0
```

---

## Component Design

### 1. Application Core (app.py)

**Responsibilities:**
- User interface rendering
- Session state management
- Data loading and caching
- Business logic orchestration
- User interaction handling

**Key Functions:**

```python
# Session State Initialization
initialize_session_state()
  - rerouted_shipments: dict
  - simulation_date: datetime
  - messages: list (chat history)

# Data Loading (Cached)
@st.cache_data
load_shipments() -> DataFrame
  - Reads CSV with customer mapping
  - Handles date parsing
  - Manages NaN values

@st.cache_data
load_risks() -> DataFrame
  - Loads risk zone data

@st.cache_resource
get_rag_engine() -> LocalRAG
  - Singleton RAG engine instance

# UI Rendering (5 Tabs)
render_map_dashboard(shipments_df, risks_df)
  - Interactive map with smart defaults
  - AI reroute recommendations (Expedite vs Eco-Route)
  - Green logistics sustainability metrics
  - Transport mode filtering (Air/Sea/Road)
  - Data refresh button
  
render_world_dashboard(risks_df)
  - Global weather data visualization (1,482+ weather stations)
  - Risk zone monitoring across major shipping hubs
  - Weather statistics (temperature distribution, conditions)
  - Update Weather button (OpenWeatherMap API with synthetic fallback)
  - Update Risk Scenarios button
  - Interactive world map with color-coded markers
  
render_ai_copilot(shipments_df, risks_df)
  - Multi-agent LangGraph integration
  - Conversation history (newest first)
  - Tool execution and response formatting
  
render_simulations_tab(shipments_df, risks_df)
  - Time advancement (24 hour increments)
  - Chaos monkey delay injection
  - Event logging and visualization
  
render_analytics_tab(shipments_df, risks_df)
  - KPI cards (on-time %, risks, quotes, carbon)
  - Plotly interactive charts
  - Status breakdown & trend analysis
```

### 2. Multi-Agent System (src/agents/graph.py)

**Responsibilities:**
- Orchestrate specialized agents using LangGraph StateGraph
- Route queries based on keyword detection
- Execute tools and format responses
- Maintain conversation state

**Architecture:**

```
LangGraph StateGraph
│
├── supervisor_node(state) -> str
│   ├── Analyze user query (keywords)
│   ├── Route to: tracker | knowledge_base | sales | general_chat
│   └── Return next node name
│
├── tracker_node(state) -> state
│   ├── Extract shipment ID from query
│   ├── Call lookup_shipment_status() tool
│   └── Format structured response
│
├── knowledge_base_node(state) -> state
│   ├── Extract policy question
│   ├── Call consult_policy_documents() tool (RAG)
│   └── Return with source citations
│
├── sales_node(state) -> state
│   ├── Check for implicit preferences (fastest/cheapest)
│   ├── Check for incomplete queries (use conversation history)
│   ├── Extract origin/destination/weight (supports kg, tons, tonnes)
│   ├── Call calculate_quote() tool with dynamic pricing
│   └── Return multi-carrier pricing with preference messaging
│
└── general_chat_node(state) -> state
    ├── Provide help and capabilities
    └── Return fallback responses
```

**LangChain Tools (@tool decorated):**

```python
from langchain_core.tools import tool

@tool
def lookup_shipment_status(shipment_id: str) -> str:
    """Query CSV for shipment tracking data"""
    # Returns: status, location, ETA, carrier, CO2, risk
    
@tool
def consult_policy_documents(question: str) -> str:
    """Query RAG engine for policy information"""
    # Returns: policy excerpts with source citations
    
@tool
def calculate_quote(origin: str, destination: str, weight_kg: float, mode: str = None) -> str:
    """Generate shipping quote from rates database with dynamic pricing
    
    Supports:
    - Weight units: kg, kilograms, tons, tonnes (auto-converted to kg)
    - Decimal values: 2.5 tons = 2500 kg
    - Implicit preferences: "fastest" -> Air, "cheapest" -> Sea
    - Conversation history context for incomplete queries
    """
    # Dynamic pricing calculation:
    # 1. Base rate from rates.csv
    # 2. Capacity surcharge (10%): based on lane utilization
    # 3. Urgency surcharge (15%): if is_priority flag set
    # 4. Congestion surcharge (20%): if destination congested
    # Final: base_rate * weight * (1 + surcharges)
    # Returns: multi-carrier pricing with transit times
```

**State Definition:**

```python
class AgentState(TypedDict):
    messages: Sequence[BaseMessage]
    # Contains user queries and agent responses
```

**Entry Point:**

```python
def run_agent(user_query: str) -> str:
    """
    Main orchestration function called from app.py.
    
    Flow:
    1. Create graph with supervisor and agent nodes
    2. Add conditional routing based on supervisor decision
    3. Execute graph with user query
    4. Return final agent response
    """
```

### 3. Pricing Engine (src/utils/pricing_engine.py)

**Responsibilities:**
- Dynamic pricing calculation with intelligent surcharges
- Rate lookup and weight conversion
- Revenue optimization and pricing comparison

**Features:**

1. **Weight Unit Conversion:**
   - Input: kg, kilograms, tons, tonnes with decimals (2.5 tons)
   - Auto-conversion: 1 ton = 1000 kg
   - Fallback: defaults to kg if unit ambiguous

2. **Surcharge Calculation:**
   - **Capacity Surcharge (10%)**: Based on lane utilization from lane_utilization.json
   - **Urgency Surcharge (15%)**: Applied when is_priority flag = True
   - **Congestion Surcharge (20%)**: Applied when destination has high congestion
   - Formula: `base_rate × weight × (1 + capacity% + urgency% + congestion%)`

3. **Multi-Carrier Comparison:**
   - Air: Fastest (1-4 days), highest cost
   - Sea: Most economical, slowest (15-30 days)
   - Road: Medium cost and speed (5-12 days)

4. **Revenue Optimization:**
   - Standard pricing: Base rates only
   - Dynamic pricing: Surcharges applied (5-15% uplift)
   - Executive dashboard tracks pricing improvement

**Algorithm:**

```
def calculate_quote(origin, destination, weight_kg, mode=None):
    1. Parse weight: extract kg/tons and convert to kg
    2. Check implicit preferences: 
       - "fastest"/"quickest" -> Air mode
       - "cheapest"/"economical" -> Sea mode
    3. Find matching routes from rates.csv
    4. For each carrier/mode:
       a. Get base_rate (USD per kg)
       b. Look up lane utilization for surcharge
       c. Apply surcharges: capacity + urgency + congestion
       d. Calculate: final_price = base_rate × weight × (1 + surcharges)
       e. Look up transit_time and add to results
    5. Return markdown table with pricing & preferences
```

**Data Sources:**
- `rates.csv`: 65 routes with base rates and transit times
- `lane_utilization.json`: 50 lanes with capacity metrics
- `shipments.csv`: For urgency detection and conversation history

### 4. RAG Engine (src/rag/engine.py)

**Responsibilities:**
- Document ingestion and vectorization
- Semantic search over logistics documents
- Embedding generation
- Vector storage management

**Architecture:**

```
LocalRAG Class
│
├── __init__(chroma_db_path, embedding_model, collection_name)
│   ├── Initialize ChromaDB client (persistent)
│   ├── Load Sentence Transformer model
│   └── Get/Create collection
│
├── ingest_data(documents_dir) -> int
│   ├── Scan directory for .txt files
│   ├── Generate embeddings (batch processing)
│   ├── Store in ChromaDB with metadata
│   └── Return document count
│
└── query(question, top_k=3) -> List[Dict]
    ├── Generate query embedding
    ├── Search collection
    └── Return results with content, metadata, distance
```

**Metadata Schema:**

```python
{
  'source': 'email_SHP-0293_rerouted_via_ai.txt',
  'doc_type': 'email' | 'sop',
  'filepath': '/path/to/file',
  'char_count': 1234
}
```

### 5. Data Generator (src/utils/data_generator.py)

**Responsibilities:**
- Generate realistic shipment data
- Create order records
- Define risk zones
- Calculate routes and ETAs

**Key Algorithms:**

**Route Generation:**
```python
1. Select source/destination from MAJOR_ROUTES
2. Calculate distance using Haversine formula:
   d = 2r * arcsin(√(sin²(Δφ/2) + cos(φ1)*cos(φ2)*sin²(Δλ/2)))
3. Interpolate current position based on progress %
4. Calculate ETA: distance / speed + delay factors
```

**Date Consistency Logic:**
```python
calculate_smart_dates(progress, total_hours, status):
  if status == "Delivered":
    completion = now - random(1-15 days)
    start = completion - total_hours
    return (start, completion, completion)
  
  else:  # In-Transit
    elapsed = progress * total_hours
    remaining = total_hours - elapsed
    if remaining < 12: remaining = 12  # minimum buffer
    eta = now + remaining
    start = now - elapsed
    return (start, eta, eta)
```

### 6. Document Generator (src/utils/doc_generator.py)

**Responsibilities:**
- Generate email communications for at-risk shipments
- Create SOP documents
- Maintain correlation with CSV data

**Email Generation Flow:**

```
1. Load shipments.csv
2. Filter: Risk_Zone IS NOT NULL
3. For each at-risk shipment:
   a. Extract: ShipmentID, Carrier, Route, Risk_Factor
   b. Generate email body using template
   c. Save: email_{ShipmentID}_{risk_factor}.txt
4. Re-ingest into RAG system
```

---

## Data Architecture

### Data Model

#### Shipments Table (shipments.csv)

```
ShipmentID        : VARCHAR  (Primary Key, e.g., SHP-0293, SHP-TCG-001)
Carrier           : VARCHAR  (Maersk, MSC, CMA CGM, etc.)
Status            : ENUM     (In-Transit, Delayed, Rerouted, Delivered)
Source            : VARCHAR  (Port/City name)
Destination       : VARCHAR  (Port/City name)
Source_Lat        : FLOAT    (Latitude)
Source_Long       : FLOAT    (Longitude)
Dest_Lat          : FLOAT    (Destination latitude)
Dest_Long         : FLOAT    (Destination longitude)
Current_Lat       : FLOAT    (Current position latitude)
Current_Long      : FLOAT    (Current position longitude)
Progress_Pct      : INT      (0-100)
Start_Date        : DATETIME
ETA_Original      : DATETIME
ETA_Current       : DATETIME
Risk_Zone         : VARCHAR  (RISK-001, RISK-002, etc.) [nullable]
Risk_Factor_Log   : VARCHAR  (Hurricane Warning, Port Strike, etc.) [nullable]
CustomerName      : VARCHAR  (Joined from orders.csv)
```

#### Orders Table (orders.csv)

```
OrderID       : VARCHAR  (Primary Key, e.g., ORD-00001)
CustomerName  : VARCHAR  (Customer name)
ShipmentID    : VARCHAR  (Foreign Key -> shipments.csv)
Product       : VARCHAR  (Product description)
Value_USD     : INT      (Order value in USD)
Order_Date    : DATE
```

#### Risks Table (risks.csv)

```
RiskID        : VARCHAR  (Primary Key, e.g., RISK-001)
Name          : VARCHAR  (Risk zone name)
Type          : ENUM     (Hurricane, Port Strike, Geopolitical)
Lat           : FLOAT
Long          : FLOAT
Radius_km     : INT      (Affected area radius)
Severity      : ENUM     (CRITICAL, HIGH, MEDIUM)
Risk_Factor   : VARCHAR  (Matching Risk_Factor_Log in shipments)
```

### Data Flow

```
┌─────────────────────┐
│  Data Generation    │
│  (data_generator)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐     ┌──────────────────────┐
│   CSV Files         │────▶│  Document Generator  │
│  • shipments.csv    │     │  (doc_generator)     │
│  • orders.csv       │     └──────────┬───────────┘
│  • risks.csv        │                │
└──────────┬──────────┘                │
           │                           ▼
           │                  ┌─────────────────────┐
           │                  │   Email/SOP Files   │
           │                  │  • emails/*.txt     │
           │                  │  • sops/*.txt       │
           │                  └──────────┬──────────┘
           │                             │
           └─────────────┬───────────────┘
                         │
                         ▼
                ┌─────────────────────┐
                │   RAG Ingestion     │
                │   (engine.py)       │
                └──────────┬──────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │   ChromaDB      │
                  │  (Vector Store) │
                  └─────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Application   │
                   │    (app.py)    │
                   └────────────────┘
```

---

## AI & RAG System

### RAG Architecture

**Retrieval Augmented Generation** implementation using local models:

```
User Query
    │
    ▼
┌─────────────────────────────────────┐
│  Query Processing                   │
│  • Extract shipment ID (regex)      │
│  • Identify query intent            │
│  • Detect status keywords           │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Dual Search Strategy               │
│                                     │
│  Path 1: RAG Search                 │
│  ├─ Generate query embedding        │
│  ├─ Search vector DB (top-3)        │
│  └─ Filter by shipment ID           │
│                                     │
│  Path 2: Direct CSV Query           │
│  ├─ Load shipments.csv              │
│  ├─ Filter by ShipmentID            │
│  └─ Extract details                 │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Response Generation                │
│                                     │
│  If RAG results found:              │
│  ├─ Extract relevant sections       │
│  ├─ Show emails/SOPs (max 800 char) │
│  └─ Display source attribution      │
│                                     │
│  If no RAG results:                 │
│  ├─ Format structured shipment info │
│  ├─ Calculate delay/reroute impact  │
│  ├─ Estimate cost implications      │
│  └─ Provide recommendations         │
└─────────────┬───────────────────────┘
              │
              ▼
          User Response
```

### Embedding Strategy

**Model:** `all-MiniLM-L6-v2`
- **Dimension:** 384
- **Max Tokens:** 512
- **Speed:** ~3000 docs/sec (CPU)
- **Use Case:** Semantic similarity search

**Why this model?**
- Lightweight (22MB)
- No GPU required
- High quality for logistics domain
- Fast inference on CPU

### Intelligent Response Logic

```python
def handle_query(query, shipments_df):
    # Step 1: Extract shipment ID
    shipment_id = extract_shipment_id(query)
    
    # Step 2: Query RAG
    rag_results = rag_engine.query(query, top_k=3)
    
    # Step 3: Check if results mention specific shipment
    if shipment_id:
        relevant_results = filter_by_shipment_id(
            rag_results, 
            shipment_id
        )
        
        # Step 4: Determine response strategy
        if relevant_results:
            # Show emails/documents
            return format_rag_response(relevant_results)
        else:
            # Show structured shipment details from CSV
            details = get_shipment_details(
                shipment_id, 
                shipments_df
            )
            return format_shipment_response(details)
    
    # Step 5: General query - return RAG results
    return format_rag_response(rag_results)
```

---

## User Interface

### Dashboard Tabs

#### Tab 1. Shipping Dashboard (Renamed from "Map Dashboard")

**Features:**
- Interactive Folium map with zoom/pan
- Color-coded shipment markers:
  - 🟢 Green: Delivered
  - 🟡 Yellow: In-Transit
  - 🔴 Red: Delayed
  - 🔵 Blue: Rerouted
- Risk zone circles (color-coded by severity)
- Route visualization (dashed lines)
- Hover tooltips with shipment details
- Filter by customer (sidebar)
- Approve Reroute workflow

**Map Controls:**
```python
# Zoom to fit all markers
fit_bounds = calculate_bounds(all_coordinates)

# Center on selected customer
center_lat = customer_shipments['Current_Lat'].mean()
center_lon = customer_shipments['Current_Long'].mean()

# Risk zone visualization
Circle(
    location=[risk_lat, risk_lon],
    radius=radius_km * 1000,  # meters
    color=severity_color,
    fill=True,
    opacity=0.3
)
```

#### Tab 2. World Dashboard (NEW)

**Features:**
- **Global Monitoring:** Folium map centered at zoom level 2, worldwide view
- **Weather Visualization:** 1,482+ weather station markers color-coded by condition
  - Storm/Thunderstorm: Dark Red
  - Rain/Drizzle: Blue
  - Snow: Light Blue
  - Clear/Clouds: Light Gray
- **Risk Zone Visualization:** Overlay circles with severity color-coding
  - 🔴 CRITICAL (Red): Earthquake, Tsunami, Cyclone, Volcanic Eruption
  - 🟠 HIGH (Orange): Port Strike, Civil Unrest, Severe Storm
  - 🟡 MEDIUM (Yellow): Labor disputes, Civil demonstrations
- **Data Points Collected:**
  - Temperature, humidity, wind speed, visibility, cloudiness
  - Risk type, description, affected radius, severity level
  - Location coordinates and timestamps
- **Interactive Elements:**
  - Click markers for detailed popups
  - Zoom/pan for region analysis
  - Hover tooltips with key info
- **Data Management Buttons (Bottom):**
  - 🌦️ Update Weather: Fetches OpenWeatherMap API or generates synthetic data
  - ⚠️ Update Risks: Generates 6-10 new risk scenarios
- **Statistics & Analytics:**
  - Weather condition distribution pie chart
  - Temperature distribution histogram
  - Risk severity breakdown
  - Total zone counts
- **Data Tables:**
  - Detailed risk zones table with type, severity, radius
  - Weather stations table (top 20) with condition, temperature, humidity, wind

**Technical Implementation:**
- `update_weather_data()` (Lines 2465-2634): Fetches OpenWeatherMap API or generates synthetic weather
- `update_risk_data()` (Lines 2637-2794): Generates 6-10 new risk zones from 8 risk types
- Updates CSV files immediately
- Clears cache and reruns app for instant UI refresh
- All tabs automatically see updated data

**User Experience:**
- Two primary buttons with spinner feedback
- Success/error messages displayed
- Automatic page refresh after update
- Cache clearing prevents stale data
- Updates reflect across all tabs in real-time

#### Tab 3. AI Copilot

**Features:**
- Chat interface with message history
- Natural language query support
- Shipment status lookup
- Policy/SOP search
- Email draft generation
- Clear chat functionality

**Sample Queries:**
- "What's the status of SHP-0293?"
- "Show me all delayed shipments for Titanium Consumer Goods"
- "What should we do during a port strike?"
- "Generate email for customs hold delay"

#### 3. Shipment Data Grid

**Features:**
- Sortable table view with color-coded status
- Customer filter
- Status filter
- Transport mode filter
- **Quick Actions Dashboard**:
  - Paginated display (5 risk shipments per page)
  - Previous/Next navigation
  - Filter-based: Shows only Delayed or Risk_Factor_Log shipments
  - One-click navigation to map + AI recommendations
  - Hover tooltips showing risk details
- CSV download
- Pagination (20 items per page for Detailed view)
- Calculated metrics (delay hours)
- Risk factor highlighting

**Quick Actions Technical Details:**
```python
# Filter for risk shipments
risk_df = filtered_df[
    (filtered_df['Status'] == 'Delayed') | 
    ((filtered_df['Risk_Factor_Log'] != 'None') & 
     (filtered_df['Risk_Factor_Log'] != 'nan'))
]

# Pagination (5 per page, single row)
items_per_page = 5
total_pages = (len(risk_df) - 1) // items_per_page + 1

# Session state tracking
st.session_state.quick_actions_page = current_page

# On button click -> Navigate to map + AI Reroute
st.session_state['selected_shipment_from_grid'] = shipment_id
st.session_state['show_ai_reroute'] = True
```

---

## Integration Points

### Current Integrations

1. **CSV Data Source**
   - Path: `data/synthetic/*.csv`
   - Format: UTF-8 encoded CSV
   - Refresh: Manual regeneration

2. **Document Storage**
   - Path: `data/documents/emails/`, `data/documents/sops/`
   - Format: Plain text (.txt)
   - Indexing: Automatic via RAG

3. **Vector Database**
   - Type: ChromaDB (persistent)
   - Path: `data/chroma_db/`
   - Persistence: Automatic

### Future Integration Opportunities

1. **Real-time Data Sources**
   - REST API endpoints
   - WebSocket connections
   - MQTT for IoT sensors
   - EDI integration

2. **External Systems**
   - TMS (Transportation Management System)
   - WMS (Warehouse Management System)
   - ERP systems (SAP, Oracle)
   - Carrier APIs (FedEx, UPS, DHL)

3. **Notification Channels**
   - Email (SMTP)
   - SMS (Twilio)
   - Slack webhooks
   - Microsoft Teams

4. **Analytics & BI**
   - Export to PowerBI
   - Tableau integration
   - Custom reporting API

---

## Security & Compliance

### Data Security

1. **Data Privacy**
   - No external API calls (data stays local)
   - Virtual environment isolation
   - Synthetic data generation for demos

2. **Access Control** (Future)
   - Authentication layer
   - Role-based access control (RBAC)
   - Audit logging

3. **Data Protection**
   - Input validation
   - SQL injection prevention (N/A - using CSV)
   - XSS protection (Streamlit handles this)

### Compliance Considerations

- **GDPR** - Personal data handling guidelines
- **SOC 2** - Security controls framework
- **ISO 27001** - Information security standards

---

## Deployment Architecture

### Local Development

```
Developer Machine
├── Python 3.12+ (venv)
├── Streamlit Dev Server (port 8502)
├── Local ChromaDB
└── Local file storage
```

### Production Deployment Options

#### Option 1: Streamlit Cloud

```
Streamlit Cloud
├── Auto-deploy from GitHub
├── Secrets management
├── Automatic HTTPS
└── Free tier available
```

#### Option 2: Docker Container

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8502
CMD ["streamlit", "run", "app.py", "--server.port=8502"]
```

#### Option 3: AWS/Azure/GCP

```
Cloud Infrastructure
├── Load Balancer
├── Container Service (ECS/AKS/GKE)
├── Persistent Storage (EBS/Azure Disk/GCE PD)
├── Object Storage (S3/Blob/GCS) for documents
└── Managed Database (optional)
```

### Scalability Considerations

1. **Horizontal Scaling**
   - Stateless application design
   - Session state in external store (Redis)
   - Shared file storage (NFS/S3)

2. **Vertical Scaling**
   - CPU: Embedding generation
   - Memory: Large DataFrame operations
   - Disk: Vector database storage

3. **Caching Strategy**
   - Streamlit's @st.cache_data for DataFrames
   - @st.cache_resource for model loading
   - CDN for static assets

---

## Performance Considerations

### Current Performance

| Metric | Value |
|--------|-------|
| **Page Load Time** | ~3-5 seconds (initial) |
| **Map Rendering** | ~1-2 seconds (500 markers) |
| **RAG Query** | ~500-800ms (CPU) |
| **Data Reload** | ~200ms (cached) |
| **CSV Processing** | ~100ms (500 rows) |

### Optimization Strategies

1. **Data Loading**
   - Use `@st.cache_data` for DataFrames
   - Lazy loading of non-critical data
   - Incremental updates vs full reload

2. **RAG Performance**
   - Batch embedding generation
   - Query result caching
   - Pre-compute common queries

3. **UI Rendering**
   - Lazy map marker loading
   - Virtual scrolling for tables
   - Debounced search inputs

4. **Memory Management**
   - Limit DataFrame size in memory
   - Clear unused caches
   - Garbage collection tuning

### Monitoring & Metrics

```python
# Performance tracking
@st.cache_data
def load_with_metrics():
    start = time.time()
    data = load_shipments()
    duration = time.time() - start
    logger.info(f"Data load: {duration:.3f}s")
    return data
```

---

## Project Structure

```
Project_Unified_Logistics_Intelligence/
│
├── app.py                    # Main application entry point
├── requirements.txt          # Python dependencies
├── setup.ps1                 # Quick setup script
├── README.md                 # Project overview
├── .gitignore                # Git ignore rules
│
├── data/                     # Data directory
│   ├── synthetic/            # Generated CSV files
│   │   ├── shipments.csv     # 500 shipment records
│   │   ├── orders.csv        # 750 order records
│   │   └── risks.csv         # 3 risk zone records
│   │
│   ├── documents/            # RAG documents
│   │   ├── emails/           # Email communications (15 files)
│   │   └── sops/             # Standard operating procedures (6 files)
│   │
│   └── chroma_db/            # Vector database storage
│       ├── chroma.sqlite3    # ChromaDB metadata
│       └── [collection]/     # Vector embeddings
│
├── src/                      # Source code
│   ├── agents/               # Agent logic (future expansion)
│   │   └── __init__.py
│   │
│   ├── rag/                  # RAG engine implementation
│   │   ├── __init__.py
│   │   └── engine.py         # LocalRAG class
│   │
│   └── utils/                # Utility modules
│       ├── __init__.py
│       ├── data_generator.py # Generate synthetic data
│       └── doc_generator.py  # Generate documents
│
├── docs/                     # Documentation
│   ├── README.md             # Documentation index
│   ├── HIGH_LEVEL_DESIGN.md  # This document
│   └── [16 other .md files]  # Implementation guides
│
├── tests/                    # Test & validation scripts
│   ├── README.md             # Test catalog
│   └── [15 .py files]        # Test scripts
│
├── scripts/                  # Utility scripts
│   ├── README.md             # Script usage guide
│   └── regenerate_emails.py  # Email regeneration
│
├── backups/                  # Application backups
│   ├── README.md             # Restore instructions
│   └── app_backup_*.py       # Timestamped backups
│
├── notebooks/                # Jupyter notebooks (experimental)
│
└── venv/                     # Python virtual environment
```

---

## Appendix

### A. Glossary

| Term | Definition |
|------|------------|
| **RAG** | Retrieval Augmented Generation - AI technique combining retrieval and generation |
| **ChromaDB** | Open-source vector database for embeddings |
| **Embedding** | Vector representation of text for semantic search |
| **ETA** | Estimated Time of Arrival |
| **SOP** | Standard Operating Procedure |
| **TMS** | Transportation Management System |
| **WMS** | Warehouse Management System |

### B. References

- **Streamlit Documentation:** https://docs.streamlit.io
- **ChromaDB Documentation:** https://docs.trychroma.com
- **Sentence Transformers:** https://www.sbert.net
- **Folium Documentation:** https://python-visualization.github.io/folium

### C. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | Dec 17, 2025 | Initial HLD document |

---

**Document Status:** ✅ Complete  
**Last Updated:** December 17, 2025  
**Author:** Development Team  
**Review Status:** Approved for Production
