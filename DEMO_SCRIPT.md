# Demo Script - Elastic Agent Foundry

**Target Duration:** 3 minutes  
**Goal:** Show complete workflow from data upload to working AI agent

---

## 🎬 Pre-Demo Checklist

- [ ] Backend running: `python api/server.py`
- [ ] Frontend running: `npm start` (in ui/ directory)
- [ ] Browser open to `http://localhost:3000`
- [ ] Sample file ready: `data/samples/finance_transactions.csv`
- [ ] Kibana tab open (for final agent testing)
- [ ] Screen recording software ready
- [ ] Close unnecessary browser tabs/windows

---

## 📝 Script Timeline

### 0:00-0:15 - Introduction (15 seconds)

**Say:**
> "Hi! I'm demonstrating Elastic Agent Foundry - a platform that transforms raw data into production-ready AI agents in under 60 seconds. Watch as I turn a CSV file into a fraud detection agent."

**Show:**
- Dashboard with hero section
- Highlight: "From CSV to Fraud Detection Agent in 60 seconds"

---

### 0:15-0:45 - Data Upload (30 seconds)

**Say:**
> "First, I'll upload financial transaction data. The system automatically detects the schema and identifies field types."

**Do:**
1. Click "Create Agent" button
2. Click "Upload Dataset" section
3. Drag `finance_transactions.csv` into upload area
4. Wait for schema detection (2-3 seconds)

**Show:**
- File preview table (10 transactions)
- Schema detection results with confidence scores
- Point out: "timestamp detected as date, amount as numeric, status as keyword"

**Say:**
> "Notice the intelligent schema detection - it identified date fields, numeric amounts, and text categories automatically."

---

### 0:45-1:15 - Template Selection (30 seconds)

**Say:**
> "Now I'll select an industry template. Agent Foundry has templates for Finance, Healthcare, and general use cases."

**Do:**
1. Scroll to "Select Template" section
2. Click "Finance" badge (💰)
3. Click "Fraud Detection" card

**Show:**
- Industry selector with badges
- Template cards with use cases
- Fraud Detection template details

**Say:**
> "The Fraud Detection template comes pre-configured with production-grade instructions for identifying suspicious transactions and calculating risk scores."

**Do:**
1. Enter agent name: "Fraud Detection Agent"
2. Domain auto-fills: "financial transactions"
3. Click "Create Agent" button

---

### 1:15-2:15 - Real-Time Workflow (60 seconds)

**Say:**
> "Watch the automated workflow execute in real-time. Each phase shows detailed logs of what's happening behind the scenes."

**Show:**
- Horizontal phase cards updating in real-time
- Point to each phase as it completes:

**Phase 1 - Health Check (5 seconds):**
- "Verifying Elasticsearch cluster connectivity..."
- "Checking Kibana Agent Builder availability..."
- ✅ "All systems operational"

**Phase 2 - Infrastructure Setup (10 seconds):**
- "Creating Elasticsearch index..."
- "Analyzing data schema and detecting field types..."
- "Configuring semantic search mappings..."
- ✅ "Index ready with 8 fields detected"

**Phase 3 - Tool Registration (10 seconds):**
- "Generating production-grade ES|QL search tool..."
- "Optimizing query for Fraud Detection template..."
- ✅ "Tool registered with schema-aware field selection"

**Phase 4 - Agent Creation (10 seconds):**
- "Creating AI agent 'Fraud Detection Agent'..."
- "Configuring FraudDetection behavior patterns..."
- "Adding essential Elastic platform tools..."
- ✅ "Agent ready to answer questions about your data"

**Say:**
> "The workflow automatically created an Elasticsearch index, generated an optimized ES|QL query, and deployed a fully configured agent to Kibana."

**Show:**
- ES|QL logs panel at bottom
- Scroll through detailed logs
- Point out: "Notice the production-grade ES|QL query with date filtering and aggregations"

---

### 2:15-2:45 - Agent Testing (30 seconds)

**Say:**
> "Let's test the agent. I'll ask it to find suspicious transactions."

**Do:**
1. Click "View in Kibana" button (opens new tab)
2. In Kibana Agent Builder, type: "Show me all flagged transactions"
3. Wait for agent response (5-10 seconds)

**Show:**
- Agent uses ES|QL tool to query data
- Results show flagged transactions (TXN005, TXN010)
- Agent provides risk analysis

**Alternative (if Kibana slow):**
- Use built-in chat interface in UI
- Same query, faster response

**Say:**
> "The agent intelligently queries the data using ES|QL and provides structured analysis with transaction IDs, amounts, and risk factors."

---

### 2:45-3:00 - Closing (15 seconds)

**Say:**
> "That's Elastic Agent Foundry - from CSV to intelligent AI agent in under 60 seconds. The platform supports multiple industries, generates production-grade ES|QL queries, and provides real-time visibility into the entire workflow. Thank you!"

**Show:**
- Quick pan back to Dashboard
- Show list of created agents
- Highlight industry templates

---

## 🎯 Key Points to Emphasize

1. **Speed:** "60 seconds from data to agent"
2. **Automation:** "Zero manual configuration required"
3. **ES|QL:** "Production-grade queries generated automatically"
4. **Real-time:** "Watch every step with detailed logs"
5. **Industry-specific:** "Templates for Finance, Healthcare, and more"
6. **Production-ready:** "Agents include error handling, boundaries, quality standards"

---

## 🔧 Troubleshooting

### If upload is slow:
- Use smaller sample file (first 5 rows of CSV)
- Pre-upload before recording

### If workflow fails:
- Check `.env` configuration
- Verify Elasticsearch/Kibana connectivity
- Use Health Check endpoint first

### If agent doesn't respond in Kibana:
- Use built-in chat interface instead
- Pre-test agent before recording
- Have backup screenshots ready

### If demo runs over 3 minutes:
- Skip detailed log scrolling (1:30-2:00)
- Reduce template selection explanation (0:45-1:00)
- Focus on workflow phases and final testing

---

## 📸 Backup Screenshots

If live demo fails, have these ready:
1. Schema detection results
2. Template selection screen
3. Completed workflow with all phases green
4. Agent response in Kibana
5. ES|QL query in logs

---

## 🎥 Recording Tips

- **Resolution:** 1920x1080 minimum
- **Frame rate:** 30 fps
- **Audio:** Clear microphone, no background noise
- **Cursor:** Make cursor visible and movements smooth
- **Pace:** Speak clearly, not too fast
- **Practice:** Do 2-3 dry runs before final recording
- **Backup:** Record 2-3 takes, pick the best one

---

## ✅ Post-Recording Checklist

- [ ] Video is under 3 minutes
- [ ] Audio is clear throughout
- [ ] All key features demonstrated
- [ ] No sensitive data visible (API keys, URLs)
- [ ] Video exported in MP4 format
- [ ] Upload to YouTube/Vimeo
- [ ] Add link to README.md

---

**Good luck with your demo! 🚀**
