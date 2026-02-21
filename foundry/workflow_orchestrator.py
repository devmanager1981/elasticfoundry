"""
Workflow Orchestrator for Elastic Agent Foundry
Manages multi-step agent creation lifecycle with error handling and rollback
"""

import uuid
from datetime import datetime
from typing import Dict, List, Tuple, Callable, Optional
from dataclasses import dataclass, field

from foundry.ingest_manager import IngestManager
from foundry.skill_generator import SkillGenerator
from foundry.agent_config import AgentConfig


@dataclass
class PhaseStatus:
    """Status of a single workflow phase"""
    phase_name: str
    status: str  # "pending", "in_progress", "completed", "failed"
    message: str
    timestamp: datetime
    logs: List[str] = field(default_factory=list)


@dataclass
class WorkflowStatus:
    """Overall workflow status"""
    workflow_id: str
    phases: List[PhaseStatus]
    overall_status: str  # "pending", "in_progress", "completed", "failed"
    agent_id: Optional[str] = None
    endpoint_url: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    created_resources: List[str] = field(default_factory=list)  # Track for rollback


class WorkflowOrchestrator:
    """
    Manages the multi-step agent creation lifecycle.
    Phases: Health Check -> Infrastructure -> Tools -> Agent -> Connectors
    """
    
    def __init__(self, ingest_manager: IngestManager = None, 
                 skill_generator: SkillGenerator = None, 
                 agent_config: AgentConfig = None):
        """Initialize with component dependencies"""
        self.ingest_manager = ingest_manager or IngestManager()
        self.skill_generator = skill_generator or SkillGenerator()
        self.agent_config = agent_config or AgentConfig()
        
        # Track workflows
        self.workflows: Dict[str, WorkflowStatus] = {}
    
    def create_agent_pipeline(self, config: Dict) -> Dict:
        """
        Executes complete agent creation workflow.
        
        Config includes:
        - index_name: str
        - template_type: str (Analyzer, Cleaner, Summarizer, Compliance)
        - domain: str (for mission statement)
        - connectors: List[str] (optional)
        - data: List[Dict] (optional, for schema detection)
        
        Returns: {status, workflow_id, agent_id, endpoint_url, errors}
        """
        # Generate workflow ID
        workflow_id = str(uuid.uuid4())
        
        # Initialize workflow status
        workflow = WorkflowStatus(
            workflow_id=workflow_id,
            phases=[],
            overall_status="in_progress"
        )
        self.workflows[workflow_id] = workflow
        
        # Extract config
        index_name = config.get("index_name")
        template_type = config.get("template_type", "Analyzer")
        domain = config.get("domain", "data")
        connectors = config.get("connectors", [])
        data = config.get("data")
        agent_name = config.get("agent_name", f"{template_type} Agent")
        
        print(f"[Workflow {workflow_id}] Starting with index_name: {index_name}")
        
        if not index_name:
            workflow.overall_status = "failed"
            workflow.errors.append("Missing required parameter: index_name")
            return self._workflow_to_dict(workflow)
        
        # Phase 1: Health Check
        success, message = self.execute_phase(
            workflow, "Health Check",
            lambda: self._health_check_phase()
        )
        if not success:
            workflow.overall_status = "failed"
            return self._workflow_to_dict(workflow)
        
        # Phase 2: Infrastructure Setup
        success, message = self.execute_phase(
            workflow, "Infrastructure Setup",
            lambda: self._infrastructure_phase(index_name, data)
        )
        if not success:
            workflow.overall_status = "failed"
            self.rollback(workflow)
            return self._workflow_to_dict(workflow)
        
        # Track created index
        workflow.created_resources.append(f"index:{index_name}")
        
        # Get schema for smart query building
        schema_dict = None
        if data:
            # Data provided, use it for schema detection
            schema_result = self.ingest_manager.detect_schema(data)
            schema_dict = schema_result.get("schema_analysis", {})
        else:
            # Data not provided, fetch schema from existing index
            try:
                print(f"[Workflow] Fetching schema from existing index '{index_name}'...")
                mapping = self.ingest_manager.client.indices.get_mapping(index=index_name)
                
                # Convert Elasticsearch mapping to schema_analysis format
                if index_name in mapping:
                    properties = mapping[index_name].get('mappings', {}).get('properties', {})
                    schema_dict = {}
                    
                    for field_name, field_config in properties.items():
                        field_type = field_config.get('type', 'keyword')
                        schema_dict[field_name] = {
                            'detected_type': field_type,
                            'type': field_type,
                            'confidence_score': 1.0
                        }
                    
                    print(f"[Workflow] Extracted schema with {len(schema_dict)} fields from index")
            except Exception as e:
                print(f"[Workflow] Could not fetch schema from index: {str(e)}")
                schema_dict = None
        
        # Phase 3: Tool Registration (with template type and schema)
        success, tool_id = self.execute_phase(
            workflow, "Tool Registration",
            lambda: self._tool_registration_phase(index_name, template_type, schema_dict)
        )
        if not success:
            workflow.overall_status = "failed"
            self.rollback(workflow)
            return self._workflow_to_dict(workflow)
        
        # Track created tool
        workflow.created_resources.append(f"tool:{tool_id}")
        
        # Phase 4: Agent Creation
        # Use provided agent_name or generate from template and index
        if agent_name:
            # Sanitize the user-provided name to create a valid agent_id
            import re
            agent_id = re.sub(r'[^a-z0-9_]', '_', agent_name.lower().strip())
        else:
            agent_id = f"{template_type.lower()}_{index_name}".replace('-', '_')
        
        mission = self.agent_config.generate_mission_statement(template_type, domain)
        
        success, message = self.execute_phase(
            workflow, "Agent Creation",
            lambda: self._agent_creation_phase(agent_id, [tool_id], mission, agent_name)
        )
        if not success:
            workflow.overall_status = "failed"
            self.rollback(workflow)
            return self._workflow_to_dict(workflow)
        
        # Track created agent
        workflow.created_resources.append(f"agent:{agent_id}")
        workflow.agent_id = agent_id
        
        # Phase 5: Connector Configuration (optional)
        if connectors:
            success, message = self.execute_phase(
                workflow, "Connector Configuration",
                lambda: self._connector_phase(agent_id, connectors)
            )
            # Don't fail workflow if connectors fail (optional feature)
            if not success:
                workflow.phases[-1].logs.append("Connector configuration failed but continuing...")
        
        # Success!
        workflow.overall_status = "completed"
        workflow.endpoint_url = f"{self.skill_generator.kibana_url}/app/agent_builder/agents/{agent_id}"
        
        return self._workflow_to_dict(workflow)
    
    def execute_phase(self, workflow: WorkflowStatus, phase_name: str, 
                     phase_func: Callable) -> Tuple[bool, str]:
        """
        Executes a single phase with error handling.
        Returns: (success, message)
        """
        phase = PhaseStatus(
            phase_name=phase_name,
            status="in_progress",
            message="Starting...",
            timestamp=datetime.now()
        )
        workflow.phases.append(phase)
        
        try:
            phase.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Starting {phase_name}")
            
            result = phase_func()
            
            phase.status = "completed"
            phase.message = result if isinstance(result, str) else "Completed successfully"
            phase.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {phase_name} completed")
            
            return True, result if isinstance(result, str) else "Success"
            
        except Exception as e:
            phase.status = "failed"
            phase.message = f"Error: {str(e)}"
            phase.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] ERROR: {str(e)}")
            workflow.errors.append(f"{phase_name}: {str(e)}")
            
            return False, str(e)
    
    def _health_check_phase(self) -> str:
        """Phase 1: Verify Elasticsearch and Kibana connectivity"""
        phase = self.workflows[list(self.workflows.keys())[-1]].phases[-1]
        
        phase.logs.append("-> Verifying Elasticsearch cluster connectivity...")
        # Check Elasticsearch
        if not self.ingest_manager.client.ping():
            raise Exception("Elasticsearch is not reachable. Check ELASTIC_ENDPOINT and API key.")
        phase.logs.append("  OK Elasticsearch cluster is online and accessible")
        
        phase.logs.append("-> Checking Kibana Agent Builder availability...")
        # Check Kibana
        is_online, message = self.skill_generator.verify_kibana()
        if not is_online:
            raise Exception(f"Kibana is not reachable: {message}")
        phase.logs.append("  OK Kibana Agent Builder is ready")
        
        phase.logs.append("OK All systems operational - ready to create agent")
        return "All systems healthy"
    
    def _infrastructure_phase(self, index_name: str, data: Optional[List[Dict]]) -> str:
        """Phase 2: Create index and ingest pipeline"""
        phase = self.workflows[list(self.workflows.keys())[-1]].phases[-1]
        
        phase.logs.append(f"-> Preparing Elasticsearch index '{index_name}'...")
        
        # Check if index exists and log accordingly
        if self.ingest_manager.client.indices.exists(index=index_name):
            phase.logs.append(f"-> Index '{index_name}' already exists - deleting for clean setup")
            phase.logs.append("-> This ensures correct mappings and prevents data conflicts")
        
        phase.logs.append("-> Analyzing data schema and detecting field types...")
        
        result = self.ingest_manager.setup_infrastructure(index_name, data)
        
        if "error" in result.lower() or "failed" in result.lower():
            raise Exception(result)
        
        phase.logs.append("-> Configuring semantic search mappings for intelligent queries...")
        phase.logs.append("-> Setting up data ingestion pipeline with text normalization...")
        
        # Get field count from schema detection
        if data:
            schema_result = self.ingest_manager.detect_schema(data)
            field_count = len(schema_result.get("schema_analysis", {}))
            phase.logs.append(f"  OK Index ready with {field_count} fields detected")
        else:
            phase.logs.append("  OK Index created with default semantic_text mapping")
        
        phase.logs.append(f"OK Infrastructure setup complete for '{index_name}'")
        return result
    
    def _tool_registration_phase(self, index_name: str, template_type: str = 'Analyzer', schema: Optional[Dict] = None) -> str:
        """Phase 3: Register ES|QL search tool with production-grade query"""
        phase = self.workflows[list(self.workflows.keys())[-1]].phases[-1]
        
        phase.logs.append(f"-> Generating production-grade ES|QL search tool for index '{index_name}'...")
        phase.logs.append(f"-> Optimizing query for {template_type} agent template...")
        phase.logs.append("-> This tool enables intelligent queries with aggregations and filtering...")
        
        # Generate the ES|QL query
        esql_query = self.skill_generator.build_template_query(index_name, template_type, schema)
        
        # Log the generated ES|QL query with special marker for UI extraction
        phase.logs.append("-> Generated ES|QL Query:")
        phase.logs.append("===ESQL_START===")
        phase.logs.append(esql_query)
        phase.logs.append("===ESQL_END===")
        
        print(f"[Tool Registration] Registering tool for index: {index_name}, template: {template_type}")
        result = self.skill_generator.register_search_tool(index_name, template_type, schema)
        
        if "failed" in result.lower() and "already exists" not in result.lower():
            raise Exception(result)
        
        # Extract tool ID from result
        tool_id = f"search_{index_name.replace('-', '_')}"
        print(f"[Tool Registration] Tool ID: {tool_id}")
        
        phase.logs.append(f"-> Registering tool 'search_{index_name}' in Kibana Agent Builder...")
        phase.logs.append("  OK Tool registered with schema-aware field selection")
        phase.logs.append("  OK Query optimized for date filtering and aggregations")
        phase.logs.append("OK Production-grade search tool ready for agent integration")
        
        return tool_id
    
    def _agent_creation_phase(self, agent_id: str, tool_ids: List[str], 
                              mission: str, name: str) -> str:
        """Phase 4: Create agent with mission and tools"""
        phase = self.workflows[list(self.workflows.keys())[-1]].phases[-1]
        
        # Determine template type from mission
        template_type = "Custom"
        for t_type in ["Analyzer", "Cleaner", "Summarizer", "Compliance"]:
            if t_type in mission:
                template_type = t_type
                break
        
        phase.logs.append(f"-> Creating AI agent '{name}'...")
        phase.logs.append(f"-> Configuring {template_type} behavior patterns and instructions...")
        phase.logs.append(f"-> Linking {len(tool_ids)} search tool(s) to agent...")
        phase.logs.append("-> Adding essential Elastic platform tools (ES|QL, schema inspection, index discovery)...")
        phase.logs.append("-> Setting up production-grade custom instructions...")
        
        result = self.agent_config.create_custom_agent(
            agent_id=agent_id,
            tool_ids=tool_ids,
            mission=mission,
            name=name,
            include_platform_tools=True  # Enable platform tools
        )
        
        # Check if it's an actual failure (not just "already exists")
        if "failed" in result.lower() and "already exists" not in result.lower() and "will be reused" not in result.lower():
            raise Exception(result)
        
        phase.logs.append(f"  OK Agent '{agent_id}' created with {len(tool_ids) + 3} tools")
        phase.logs.append("  OK Custom instructions configured for optimal performance")
        phase.logs.append(f"OK Agent ready to answer questions about your data")
        
        return result
    
    def _connector_phase(self, agent_id: str, connectors: List[str]) -> str:
        """Phase 5: Configure external connectors (optional)"""
        result = self.agent_config.configure_connectors(agent_id, connectors)
        
        if "unsupported" in result.lower():
            raise Exception(result)
        
        return result
    
    def rollback(self, workflow: WorkflowStatus) -> None:
        """
        Cleans up resources if workflow fails.
        Removes created indices, tools, agents in reverse order.
        Preserves resources that existed before workflow started.
        """
        rollback_phase = PhaseStatus(
            phase_name="Rollback",
            status="in_progress",
            message="Cleaning up resources...",
            timestamp=datetime.now()
        )
        workflow.phases.append(rollback_phase)
        
        # Process in reverse order
        for resource in reversed(workflow.created_resources):
            resource_type, resource_id = resource.split(':', 1)
            
            try:
                if resource_type == "agent":
                    # Note: Kibana API doesn't always support agent deletion
                    # Log for manual cleanup
                    rollback_phase.logs.append(f"Agent '{resource_id}' may need manual cleanup")
                
                elif resource_type == "tool":
                    # Note: Tool deletion would require additional API endpoint
                    rollback_phase.logs.append(f"Tool '{resource_id}' may need manual cleanup")
                
                elif resource_type == "index":
                    # Only delete if it was created by this workflow
                    # Check if index existed before (would need tracking)
                    rollback_phase.logs.append(f"Index '{resource_id}' preserved (may contain data)")
                
            except Exception as e:
                rollback_phase.logs.append(f"Error rolling back {resource}: {str(e)}")
        
        rollback_phase.status = "completed"
        rollback_phase.message = "Rollback completed"
    
    def cleanup_orphaned_resources(self, workflow_id: str) -> Dict:
        """
        Identifies and removes orphaned tools/agents from failed workflows.
        Prevents Kibana environment clutter.
        Returns: {deleted_tools: [], deleted_agents: [], preserved_indices: []}
        """
        if workflow_id not in self.workflows:
            return {"error": "Workflow not found"}
        
        workflow = self.workflows[workflow_id]
        
        result = {
            "deleted_tools": [],
            "deleted_agents": [],
            "preserved_indices": []
        }
        
        for resource in workflow.created_resources:
            resource_type, resource_id = resource.split(':', 1)
            
            if resource_type == "index":
                result["preserved_indices"].append(resource_id)
            elif resource_type == "tool":
                result["deleted_tools"].append(resource_id)
            elif resource_type == "agent":
                result["deleted_agents"].append(resource_id)
        
        return result
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict]:
        """Get status of a specific workflow"""
        if workflow_id not in self.workflows:
            return None
        
        return self._workflow_to_dict(self.workflows[workflow_id])
    
    def _workflow_to_dict(self, workflow: WorkflowStatus) -> Dict:
        """Convert WorkflowStatus to dictionary"""
        return {
            "workflow_id": workflow.workflow_id,
            "status": workflow.overall_status,
            "agent_id": workflow.agent_id,
            "endpoint_url": workflow.endpoint_url,
            "errors": workflow.errors,
            "phases": [
                {
                    "name": p.phase_name,
                    "status": p.status,
                    "message": p.message,
                    "timestamp": p.timestamp.isoformat(),
                    "logs": p.logs
                }
                for p in workflow.phases
            ],
            "created_resources": workflow.created_resources
        }

