# Quick Start Guide - RAG-Enabled Logistics App

## ✅ App is Running!

**Access the app at:** http://localhost:8502

## What's New?

### Two Tabs Available:

#### 1. 🗺️ Map Dashboard (Original Features)
- View shipment locations on interactive map
- Monitor delayed shipments with red markers
- See risk zones (hurricanes, port strikes, customs holds)
- Use time simulation to advance 24 hours
- Generate AI reroute recommendations
- Approve/reject alternative routes
- Track shipment progress

#### 2. 🤖 AI Copilot (NEW!)
- **Chat interface** powered by RAG engine
- Ask questions about logistics policies
- Get instant answers from internal documents
- Request email drafts automatically

## How to Use AI Copilot

### Example Questions:
```
What is the policy for customs holds?
How do we handle hurricane warnings?
Explain port strike procedures
What are crew management policies?
Send me an email about shipment delays
```

### Email Draft Feature:
Simply include the word "email" in your question:
```
Can you draft an email about customs delays?
```

The system will:
1. Search relevant policy documents
2. Generate a formatted email draft
3. Include subject, body, and signature

## Features Overview

### Map Dashboard Tab
- ⏰ **Time Simulation**: Advance by 24 hours to see shipment movement
- 🚨 **Risk Detection**: Automatic identification of delayed shipments
- 🤖 **AI Rerouting**: Generate alternative routes avoiding risk zones
- 📊 **Real-time Metrics**: Track delays, deliveries, and transit status
- 🗺️ **Interactive Maps**: View routes, risk zones, and waypoints

### AI Copilot Tab
- 💬 **Chat Interface**: Natural language questions and answers
- 📚 **Document Search**: Semantic search across emails and policies
- 📧 **Email Drafts**: Automatic email generation
- 🗑️ **Clear Chat**: Reset conversation anytime
- 📊 **Message Counter**: Track chat history

## Technical Info

### Data Sources:
- **Shipments**: `data/synthetic/shipments.csv`
- **Orders**: `data/synthetic/orders.csv`
- **Risks**: `data/synthetic/risks.csv`
- **Documents**: `data/documents/` (emails & SOPs)
- **Vector DB**: `data/chroma_db/` (RAG embeddings)

### Performance:
- RAG engine cached (loads once)
- Fast semantic search
- Local processing (no API calls)
- Session state persistence

## Troubleshooting

### If RAG Engine Fails:
1. Check if ChromaDB exists: `data/chroma_db/chroma.sqlite3`
2. Regenerate documents:
   ```bash
   python src/utils/doc_generator.py
   python src/rag/engine.py
   ```

### If App Won't Start:
1. Ensure virtual environment is activated
2. Install dependencies: `pip install -r requirements.txt`
3. Check Python version: `python --version` (should be 3.11+)

### If No Shipment Data:
Run data generator:
```bash
python src/utils/data_generator.py
```

## Tips for Best Experience

1. **Start with Map Dashboard**: Familiarize yourself with shipments and risks
2. **Use Time Simulation**: See how shipments progress over time
3. **Try AI Rerouting**: Select a delayed shipment and generate alternative routes
4. **Switch to AI Copilot**: Ask specific questions about policies
5. **Request Email Drafts**: Use for customer communication templates

## Example Workflow

### Scenario: Customs Hold Issue
1. **Map Dashboard Tab**:
   - Select a shipment with customs hold
   - View its current location
   - Check risk zone details
   
2. **AI Copilot Tab**:
   - Ask: "What is the policy for customs holds?"
   - Get relevant procedures
   - Request: "Draft an email about customs delays"
   - Get formatted email template

3. **Take Action**:
   - Copy email draft
   - Apply policy guidelines
   - Generate reroute if needed

## Key Benefits

✅ **Unified View**: All shipment data and AI in one app  
✅ **Smart Search**: RAG finds relevant info instantly  
✅ **Time Saving**: Auto-generated emails and recommendations  
✅ **Risk Mitigation**: Proactive rerouting and monitoring  
✅ **Decision Support**: Policy-backed answers on demand  

---

**App URL:** http://localhost:8502  
**Status:** ✅ Running and Ready  
**Last Updated:** December 17, 2025  
