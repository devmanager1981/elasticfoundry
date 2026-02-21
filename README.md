# Elastic Agent Foundry

**From Data to AI Agent in 60 Seconds**

Elastic Agent Foundry is an automated platform that transforms raw data (CSV, JSON) into production-ready AI agents powered by Elasticsearch and Kibana Agent Builder. Upload your data, select an industry template, and get a fully configured agent with ES|QL-powered search capabilities.

## 🎯 Value Proposition

**Problem:** Creating AI agents requires manual setup of indices, mappings, ES|QL queries, tools, and agent configurations - a complex, error-prone process taking hours.

**Solution:** Agent Foundry automates the entire workflow with:
- Intelligent schema detection with semantic_text mapping
- Production-grade ES|QL query generation based on data patterns
- Industry-specific agent templates (Finance, Healthcare, General)
- Real-time workflow orchestration with detailed logging
- Zero-code agent deployment to Kibana Agent Builder

**Impact:** Democratizes AI agent creation for developers, analysts, and business users - no Elasticsearch expertise required.

## 🏗️ Architecture

```mermaid
graph LR
    A[User Upload CSV/JSON] --> B[IngestManager]
    B --> C[Schema Detection]
    C --> D[Elasticsearch Index]
    D --> E[SkillGenerator]
    E --> F[ES|QL Tool Creation]
    F --> G[AgentConfig]
    G --> H[Kibana Agent]
    I[WorkflowOrchestrator] -.orchestrates.-> B
    I -.orchestrates.-> E
    I -.orchestrates.-> G
    J[React UI] --> K[FastAPI Backend]
    K --> I
```

**Components:**
- **IngestManager**: Schema detection, semantic_text mapping, data ingestion
- **SkillGenerator**: Template-based ES|QL query generation, tool registration
- **AgentConfig**: Mission statement generation, agent deployment with platform tools
- **WorkflowOrchestrator**: Multi-phase workflow with error handling and rollback
- **React UI**: Real-time progress tracking, agent testing interface

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- Elastic Cloud deployment (or local Elasticsearch 8.x + Kibana)
- API key with cluster and Kibana privileges

### Setup

1. **Clone and configure environment:**
```bash
git clone <repository-url>
cd ElasticFoundry
cp .env.example .env
```

2. **Edit `.env` with your credentials:**
```bash
ELASTIC_ENDPOINT=https://your-cluster.elastic.cloud:443
ELASTIC_API_KEY=your_api_key_here
KIBANA_URL=https://your-kibana.elastic.cloud
```

3. **Install backend dependencies:**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

4. **Install frontend dependencies:**
```bash
cd ui
npm install
cd ..
```

### Run the Application

**Terminal 1 - Backend:**
```bash
.venv\Scripts\activate
python api/server.py
```
Backend runs on `http://localhost:8000`

**Terminal 2 - Frontend:**
```bash
cd ui
npm start
```
UI opens at `http://localhost:3000`

## 📊 Demo Workflow

### Step 1: Upload Data
- Navigate to "Create Agent" tab
- Upload sample data: `data/samples/finance_transactions.csv`
- View schema detection results with confidence scores

### Step 2: Select Template
- Choose industry: **Finance** 💰
- Select template: **Fraud Detection**
- Review use case: "From CSV to Fraud Detection Agent in 60 seconds"

### Step 3: Configure Agent
- Enter agent name: "Fraud Detection Agent"
- Domain auto-populated: "financial transactions"
- Click "Create Agent"

### Step 4: Watch Real-Time Progress
Workflow phases execute automatically:
1. ✅ Health Check - Verify Elasticsearch and Kibana connectivity
2. ✅ Infrastructure Setup - Create index with semantic_text mappings
3. ✅ Tool Registration - Generate production-grade ES|QL search tool
4. ✅ Agent Creation - Deploy agent with custom instructions and platform tools

### Step 5: Test Your Agent
- Click "View in Kibana" or use built-in chat interface
- Ask: "Show me all flagged transactions"
- Ask: "What are the highest risk transactions?"
- Agent uses ES|QL to query your data intelligently

## 🎨 Industry Templates

### Finance 💰
- **Fraud Detection**: Identify suspicious transactions with risk scoring
- **Market Intelligence**: Analyze trends, sentiment, and price movements
- **Compliance Monitor**: Track AML/KYC violations and regulatory gaps

### Healthcare 🏥
- **Diagnostic Assistant**: Analyze symptoms and suggest differential diagnoses
- **Clinical Trial Monitor**: Track adverse events and safety signals
- **Medical Summarizer**: Create concise patient record summaries

### General 📊
- **Analyzer**: Statistical analysis with aggregations
- **Cleaner**: Data quality assessment and anomaly detection
- **Summarizer**: Content summarization with semantic search
- **Compliance**: Policy violation detection

## 🔧 Technical Highlights

### ES|QL Query Generation
Template-based queries adapt to your data schema:
```python
# Fraud Detection template generates:
FROM financial_transactions
| WHERE timestamp >= NOW() - 90 days
| WHERE status == "flagged"
| STATS count=COUNT(*), avg_amount=AVG(amount)
| SORT count DESC
| LIMIT 200
```

### Semantic Text Mapping
Automatic detection and configuration:
```json
{
  "mappings": {
    "properties": {
      "content": {
        "type": "semantic_text",
        "inference_id": "elser_model_2"
      }
    }
  }
}
```

### Production-Grade Agent Instructions
Each template includes 25+ lines of operational protocols, quality standards, and error handling guidance.

## 📁 Project Structure

```
ElasticFoundry/
├── foundry/              # Core backend components
│   ├── ingest_manager.py    # Schema detection, data ingestion
│   ├── skill_generator.py   # ES|QL tool generation
│   ├── agent_config.py      # Agent deployment, mission statements
│   └── workflow_orchestrator.py  # Multi-phase workflow management
├── api/
│   └── server.py         # FastAPI backend with CORS
├── ui/                   # React frontend
│   └── src/
│       ├── components/   # EUI-based UI components
│       └── theme.ts      # Vibrant color scheme
├── data/
│   └── samples/          # Demo datasets (finance, healthcare)
└── tests/                # Unit and integration tests
```

## 🎥 Demo Video

[Link to 3-minute demo video - to be added]

**Video highlights:**
- 0:00-0:30: Upload finance_transactions.csv, show schema detection
- 0:30-1:00: Select Fraud Detection template, configure agent
- 1:00-2:00: Watch real-time workflow with detailed logs
- 2:00-2:30: Test agent with live queries in Kibana
- 2:30-3:00: Show ES|QL query execution and results

## 🤝 Contributing

This project was built for the Elastic Search AI Hackathon. Contributions welcome!

**Key areas for enhancement:**
- Additional industry templates (Retail, Legal, Manufacturing)
- Advanced ES|QL patterns (joins, aggregations, time-series)
- Multi-index agent support
- Connector integration (Slack, Jira, PagerDuty)

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

Built with:
- Elasticsearch & Kibana Agent Builder
- ES|QL for intelligent querying
- ELSER for semantic search
- @elastic/eui for native Elastic UI components
- FastAPI for high-performance backend
- React for responsive frontend

## 📞 Support

For issues or questions:
1. Check the [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for common workflows
2. Review workflow logs in the UI for troubleshooting
3. Verify `.env` configuration matches your Elastic deployment

---

**Built for Elastic Search AI Hackathon 2024**

*Transforming data into intelligent agents, one upload at a time.* 🚀
