# Testing Guide - Index Name Fix

## Prerequisites
- Backend server running: `.venv\Scripts\python.exe api/server.py`
- Frontend running: `cd ui && npm start`
- Elasticsearch and Kibana accessible

## Test Scenario 1: Fresh Upload

### Step 1: Clean Environment
```bash
# In Kibana Dev Tools, delete old indices
DELETE /financial_news
DELETE /finance_news
DELETE /support_tickets
DELETE /support_tickets1
```

### Step 2: Upload File
1. Go to http://localhost:3000
2. Click "Upload Dataset"
3. Select `data/raw/financial_news.json`
4. Verify index name shows: `financial_news` (not `financial_news_json`)
5. Click "Upload & Continue"

### Step 3: Check Backend Logs
Look for these log messages:
```
Processing file: financial_news.json
Sanitized index name: financial_news
Upload result: 30 succeeded, 0 failed
```

### Step 4: Verify Index in Elasticsearch
```bash
# In Kibana Dev Tools
GET /financial_news/_count
# Should return: {"count": 30}

GET /financial_news/_search
{
  "size": 1
}
# Should return actual document
```

### Step 5: Create Agent
1. Select "Data Analyzer" template
2. Enter agent name: "Financial News Analyzer"
3. Enter domain: "financial news"
4. Click "Create Agent"

### Step 6: Check Workflow Logs
Look for these log messages:
```
[Workflow <id>] Starting with index_name: financial_news
[Tool Registration] Registering tool for index: financial_news
[Tool Registration] Tool ID: search_financial_news
```

### Step 7: Verify Tool in Kibana
1. Go to Kibana Agent Builder > Tools
2. Find tool: `search_financial_news`
3. Check configuration:
   - Query should be: `FROM financial_news | LIMIT 100`
   - NOT: `FROM finance_news` or `FROM financial_news_json`

### Step 8: Test Agent
1. In Kibana Agent Builder, open the agent
2. Send message: "What news do you have about federal reserve?"
3. Should return actual data from the uploaded file

## Test Scenario 2: Manual Index Name

### Step 1: Upload with Custom Name
1. Go to http://localhost:3000
2. Click "Upload Dataset"
3. Select `data/raw/support_tickets.csv`
4. Change index name to: `my_custom_tickets`
5. Click "Upload & Continue"

### Step 2: Verify Backend Logs
```
Processing file: support_tickets.csv
Sanitized index name: my_custom_tickets
```

### Step 3: Verify Index
```bash
GET /my_custom_tickets/_count
# Should return document count
```

### Step 4: Create Agent
Create agent and verify tool is registered as: `search_my_custom_tickets`

## Test Scenario 3: Special Characters in Filename

### Step 1: Create Test File
Create a file named: `customer-data 2024.json` with sample data

### Step 2: Upload
1. Upload the file
2. Backend should sanitize to: `customer_data_2024`
3. Tool should be: `search_customer_data_2024`

### Step 3: Verify
```bash
GET /customer_data_2024/_count
# Should have data
```

## Expected Results Summary

| Filename | Index Name | Tool ID |
|----------|------------|---------|
| financial_news.json | financial_news | search_financial_news |
| support_tickets.csv | support_tickets | search_support_tickets |
| customer-data.json | customer_data | search_customer_data |
| sales data 2024.csv | sales_data_2024 | search_sales_data_2024 |

## Troubleshooting

### Issue: Index name still mismatched
**Check**: Did you restart the backend server after applying the fix?
**Solution**: Restart backend with `.venv\Scripts\python.exe api/server.py`

### Issue: UI not using backend index name
**Check**: Browser cache might have old code
**Solution**: Hard refresh (Ctrl+Shift+R) or clear cache

### Issue: Tool not found
**Check**: Tool might have been registered with old name
**Solution**: Delete tool in Kibana Agent Builder and re-upload file

### Issue: Agent returns no data
**Check**: 
1. Verify index has data: `GET /<index_name>/_count`
2. Verify tool uses correct index: Check tool configuration in Kibana
3. Check backend logs for index name used

## Debug Endpoints

```bash
# Check all indices
curl http://localhost:8000/api/debug/indices

# Check specific index
curl http://localhost:8000/api/debug/index/financial_news

# Check all tools
curl http://localhost:8000/api/debug/tools

# Check agent config
curl http://localhost:8000/api/debug/agent/analyzer_financial_news

# Delete index
curl -X DELETE http://localhost:8000/api/debug/index/financial_news

# Delete agent
curl -X DELETE http://localhost:8000/api/debug/agent/analyzer_financial_news
```

## Success Criteria

✅ Backend logs show correct sanitized index name
✅ Index exists in Elasticsearch with data
✅ Tool is registered with matching index name
✅ Agent can query and return data
✅ No reindexing workarounds needed
