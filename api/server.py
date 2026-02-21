"""
FastAPI Server for Elastic Agent Foundry
Provides REST API endpoints for UI integration
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
import csv
import io
import sys
from pathlib import Path
import requests

# Add parent directory to path to import foundry module
sys.path.insert(0, str(Path(__file__).parent.parent))

from foundry.ingest_manager import IngestManager
from foundry.skill_generator import SkillGenerator
from foundry.agent_config import AgentConfig
from foundry.workflow_orchestrator import WorkflowOrchestrator

# Initialize FastAPI app
app = FastAPI(
    title="Elastic Agent Foundry API",
    description="Automated AI Agent Creation Platform",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
ingest_manager = IngestManager()
skill_generator = SkillGenerator()
agent_config = AgentConfig()
orchestrator = WorkflowOrchestrator(ingest_manager, skill_generator, agent_config)

# Pydantic models
class WorkflowConfig(BaseModel):
    index_name: str
    template_type: str
    domain: str
    agent_name: Optional[str] = None
    connectors: List[str] = []

class TestMessage(BaseModel):
    message: str

class SchemaDetectionRequest(BaseModel):
    data: List[Dict]

# Health check endpoint
@app.get("/")
async def root():
    return {
        "name": "Elastic Agent Foundry API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/api/health")
async def health_check():
    """Check Elasticsearch and Kibana connectivity"""
    try:
        # Check Elasticsearch
        es_healthy = ingest_manager.client.ping()
        
        # Check Kibana
        kibana_healthy, kibana_message = skill_generator.verify_kibana()
        
        return {
            "elasticsearch": {
                "status": "healthy" if es_healthy else "unhealthy",
                "reachable": es_healthy
            },
            "kibana": {
                "status": "healthy" if kibana_healthy else "unhealthy",
                "message": kibana_message
            },
            "overall": "healthy" if (es_healthy and kibana_healthy) else "unhealthy"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Dataset Upload Endpoints
@app.post("/api/upload")
async def upload_dataset(file: UploadFile = File(...), index_name: str = None):
    """Upload and process dataset file"""
    try:
        # Read file content
        content = await file.read()
        
        # Parse based on file type
        if file.filename.endswith('.json'):
            data = json.loads(content.decode('utf-8'))
            if not isinstance(data, list):
                data = [data]
        elif file.filename.endswith('.csv'):
            # Parse CSV
            text = content.decode('utf-8')
            reader = csv.DictReader(io.StringIO(text))
            data = list(reader)
        elif file.filename.endswith('.ndjson'):
            # Parse NDJSON
            text = content.decode('utf-8')
            data = [json.loads(line) for line in text.split('\n') if line.strip()]
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Use provided index name or generate from filename
        if not index_name:
            # Remove file extension and sanitize
            import re
            index_name = file.filename.rsplit('.', 1)[0].lower()
            index_name = re.sub(r'[^a-z0-9_]', '_', index_name)
        
        print(f"Processing file: {file.filename}")
        print(f"Sanitized index name: {index_name}")
        
        # Detect schema
        schema_result = ingest_manager.detect_schema(data)
        
        # Setup infrastructure
        infra_result = ingest_manager.setup_infrastructure(index_name, data)
        
        # Upload data
        upload_result = ingest_manager.upload_dataset(index_name, data)
        
        return {
            "success": True,
            "index_name": index_name,
            "schema": schema_result,
            "infrastructure": infra_result,
            "upload": upload_result,
            "records_count": len(data)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/detect-schema")
async def detect_schema(request: SchemaDetectionRequest):
    """Detect schema from data sample"""
    try:
        print(f"Received schema detection request with {len(request.data)} records")
        result = ingest_manager.detect_schema(request.data)
        print(f"Schema detection successful: {len(result.get('schema_analysis', {}))} fields detected")
        return result
    except Exception as e:
        print(f"Schema detection error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# Workflow Endpoints
@app.post("/api/workflows")
async def create_workflow(config: WorkflowConfig):
    """Start agent creation workflow"""
    try:
        result = orchestrator.create_agent_pipeline(config.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/workflows/{workflow_id}")
async def get_workflow_status(workflow_id: str):
    """Get workflow status"""
    try:
        status = orchestrator.get_workflow_status(workflow_id)
        if not status:
            raise HTTPException(status_code=404, detail="Workflow not found")
        return status
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Agent Management Endpoints
@app.get("/api/agents")
async def list_agents():
    """List all created agents"""
    try:
        # Use dict to deduplicate by agent_id, keeping most recent
        agents_dict = {}
        for workflow_id, workflow in orchestrator.workflows.items():
            if workflow.overall_status == "completed" and workflow.agent_id:
                agent_id = workflow.agent_id
                agent_data = {
                    "id": agent_id,
                    "name": workflow.config.get("agent_name", agent_id.replace('_', ' ').title()),
                    "template": workflow.config.get("template_type", "Analyzer"),
                    "status": "active",
                    "created": workflow.phases[0].timestamp.isoformat() if workflow.phases else None,
                    "endpoint_url": workflow.endpoint_url
                }
                
                # Keep most recent (compare timestamps if agent already exists)
                if agent_id not in agents_dict:
                    agents_dict[agent_id] = agent_data
                else:
                    # Compare timestamps and keep newer
                    existing_created = agents_dict[agent_id]["created"]
                    new_created = agent_data["created"]
                    if new_created and (not existing_created or new_created > existing_created):
                        agents_dict[agent_id] = agent_data
        
        return list(agents_dict.values())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/agents/{agent_id}")
async def get_agent(agent_id: str):
    """Get agent details"""
    try:
        # Find agent in workflows
        for workflow_id, workflow in orchestrator.workflows.items():
            if workflow.agent_id == agent_id:
                return {
                    "id": agent_id,
                    "name": agent_id.replace('_', ' ').title(),
                    "workflow_id": workflow_id,
                    "endpoint_url": workflow.endpoint_url,
                    "status": workflow.overall_status,
                    "created_resources": workflow.created_resources
                }
        raise HTTPException(status_code=404, detail="Agent not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/agents/{agent_id}/test")
async def test_agent(agent_id: str, message: TestMessage):
    """Send test message to agent"""
    try:
        print(f"[Agent Test] Testing agent: {agent_id}")
        print(f"[Agent Test] Message: {message.message}")
        
        result = agent_config.send_message_to_agent(agent_id, message.message)
        
        print(f"[Agent Test] Result: {result}")
        
        if result["success"]:
            return {
                "agent_id": agent_id,
                "message": result["message"],
                "timestamp": result.get("timestamp", "")
            }
        else:
            print(f"[Agent Test] Error: {result['error']}")
            raise HTTPException(status_code=500, detail=result["error"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"[Agent Test] Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/agents/{agent_id}/export")
async def export_agent(agent_id: str):
    """Export agent configuration as ZIP"""
    try:
        # Find agent workflow
        workflow = None
        for wf_id, wf in orchestrator.workflows.items():
            if wf.agent_id == agent_id:
                workflow = wf
                break
        
        if not workflow:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        # Generate export package (simplified for now)
        export_data = {
            "agent_id": agent_id,
            "configuration": {
                "workflow_id": workflow.workflow_id,
                "resources": workflow.created_resources,
                "endpoint": workflow.endpoint_url
            },
            "readme": f"# Agent: {agent_id}\n\nThis agent was created by Elastic Agent Foundry.\n\n## Resources\n" + "\n".join(f"- {r}" for r in workflow.created_resources)
        }
        
        # Return as JSON for now (would be ZIP in production)
        return export_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Debug Endpoints
@app.get("/api/debug/indices")
async def list_indices():
    """Debug endpoint to list all Elasticsearch indices"""
    try:
        # Try different methods to list indices
        indices_cat = ingest_manager.client.cat.indices(format="json")
        indices_list = ingest_manager.client.indices.get_alias(index="*")
        
        return {
            "indices_cat": indices_cat,
            "indices_list": list(indices_list.keys()) if indices_list else []
        }
    except Exception as e:
        import traceback
        return {
            "error": str(e),
            "traceback": traceback.format_exc()
        }

@app.get("/api/debug/index/{index_name}")
async def check_index(index_name: str):
    """Debug endpoint to check if an index exists and get its document count"""
    try:
        exists = ingest_manager.client.indices.exists(index=index_name)
        if not exists:
            return {"exists": False, "index_name": index_name}
        
        count = ingest_manager.client.count(index=index_name)
        mapping = ingest_manager.client.indices.get_mapping(index=index_name)
        
        return {
            "exists": True,
            "index_name": index_name,
            "document_count": count["count"],
            "mapping": mapping
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/debug/tools")
async def list_tools():
    """Debug endpoint to list all registered tools in Kibana"""
    try:
        url = f"{skill_generator.kibana_url}/api/agent_builder/tools"
        response = requests.get(url, headers=skill_generator.headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Failed to fetch tools: {response.status_code}", "details": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/debug/agent/{agent_id}")
async def get_agent_config(agent_id: str):
    """Debug endpoint to get agent configuration from Kibana"""
    try:
        url = f"{agent_config.kibana_url}/api/agent_builder/agents/{agent_id}"
        response = requests.get(url, headers=agent_config.headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Failed to fetch agent: {response.status_code}", "details": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/debug/index/{index_name}")
async def delete_index(index_name: str):
    """Debug endpoint to delete an index"""
    try:
        if ingest_manager.client.indices.exists(index=index_name):
            ingest_manager.client.indices.delete(index=index_name)
            return {"success": True, "message": f"Index '{index_name}' deleted"}
        else:
            return {"success": False, "message": f"Index '{index_name}' does not exist"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/debug/agent/{agent_id}")
async def delete_agent_debug(agent_id: str):
    """Debug endpoint to delete an agent"""
    try:
        result = agent_config.delete_agent(agent_id)
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=404 if "not found" in result["message"].lower() else 500, detail=result["message"])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/debug/agent/{agent_id}/chat")
async def test_agent_chat_debug(agent_id: str, message: TestMessage):
    """Debug endpoint to test different chat API formats"""
    try:
        # Try different possible API endpoints
        endpoints_to_try = [
            f"/api/agent_builder/agents/{agent_id}/chat",
            f"/api/agent_builder/agents/{agent_id}/execute",
            f"/api/agent_builder/agents/{agent_id}/invoke",
            f"/api/agents/{agent_id}/chat",
            f"/api/agents/{agent_id}/execute",
        ]
        
        results = []
        for endpoint in endpoints_to_try:
            url = f"{agent_config.kibana_url}{endpoint}"
            try:
                response = requests.post(
                    url, 
                    headers=agent_config.headers, 
                    json={"message": message.message},
                    timeout=5
                )
                results.append({
                    "endpoint": endpoint,
                    "status_code": response.status_code,
                    "response": response.text[:200] if response.text else "Empty"
                })
            except Exception as e:
                results.append({
                    "endpoint": endpoint,
                    "error": str(e)
                })
        
        return {"results": results}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
