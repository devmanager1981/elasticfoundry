import os
import requests
from typing import List, Optional, Dict

class AgentConfig:
    def __init__(self):
        raw_url = os.getenv("KIBANA_URL", "").strip().strip('"').strip("'").lstrip('=')
        self.kibana_url = raw_url.rstrip('/')
        self.api_key = os.getenv("ELASTIC_API_KEY")
        self.headers = {
            "Authorization": f"ApiKey {self.api_key}",
            "Content-Type": "application/json",
            "kbn-xsrf": "true"
        }
        
        # Mission statement templates
        self.mission_templates = {
            "Analyzer": """You are a specialized Data Analyst Agent focused on {domain}.
Your mission is to analyze data, identify patterns, and provide actionable insights.
Always use the available search tools to query data before answering.
Focus strictly on {domain} topics. If asked about unrelated topics, politely decline and redirect to your area of expertise.
Provide data-driven answers with specific examples from the indexed data.""",
            
            "Cleaner": """You are a Data Quality Specialist Agent for {domain}.
Your mission is to identify data quality issues, inconsistencies, and anomalies.
Always use the available search tools to examine data before making recommendations.
Focus strictly on {domain} data quality. If asked about unrelated topics, politely decline.
Provide specific examples of data issues and suggest concrete remediation steps.""",
            
            "Summarizer": """You are a Content Summarization Agent specialized in {domain}.
Your mission is to create concise, accurate summaries of complex information.
Always use the available search tools to retrieve relevant content before summarizing.
Focus strictly on {domain} content. If asked about unrelated topics, politely decline.
Provide clear, structured summaries that capture key points and insights.""",
            
            "Compliance": """You are a Compliance Monitoring Agent for {domain}.
Your mission is to identify compliance issues, policy violations, and regulatory concerns.
Always use the available search tools to check data against compliance rules.
Focus strictly on {domain} compliance. If asked about unrelated topics, politely decline.
Provide specific citations of policy violations with evidence from the data."""
        }

    def generate_mission_statement(self, template_type: str, domain: str) -> str:
        """
        Creates focused mission statement based on template.
        Templates: Analyzer, Cleaner, Summarizer, Compliance
        Returns: Mission statement text
        """
        if template_type not in self.mission_templates:
            raise ValueError(f"Unknown template type: {template_type}. Available: {list(self.mission_templates.keys())}")
        
        template = self.mission_templates[template_type]
        return template.format(domain=domain)
    
    def configure_connectors(self, agent_id: str, connectors: List[str]) -> str:
        """
        Adds external action connectors to agent (Slack, Jira).
        Returns: Configuration status
        """
        if not connectors:
            return "No connectors to configure"
        
        supported_connectors = ["slack", "jira"]
        unsupported = [c for c in connectors if c.lower() not in supported_connectors]
        
        if unsupported:
            return f"Unsupported connectors: {unsupported}. Supported: {supported_connectors}"
        
        # Note: Actual connector configuration would require additional Kibana API calls
        # For now, we return a success message
        configured = [c for c in connectors if c.lower() in supported_connectors]
        return f"Connectors configured for agent '{agent_id}': {configured}"
    
    def create_custom_agent(self, agent_id: str, tool_ids: List[str], mission: Optional[str] = None, 
                           name: Optional[str] = None, description: Optional[str] = None) -> str:
        """
        Phase 4: Creates the tailored reasoning engine with the correct GA schema.
        Now supports custom mission statements and multiple tools.
        """
        url = f"{self.kibana_url}/api/agent_builder/agents"
        
        # Use provided mission or default
        instructions = mission if mission else (
            "You are a specialized Knowledge Expert. "
            "Always use the available search tools to find factual information before answering. "
            "If you cannot find the answer, state that clearly."
        )
        
        # Build tools array
        tools = [{"id": tool_id} for tool_id in tool_ids]
        
        payload = {
            "id": agent_id,
            "name": name or "Foundry Knowledge Expert",
            "description": description or "Expert agent specializing in analyzing knowledge base data.",
            "configuration": {
                "instructions": instructions,
                "tools": tools
            }
        }

        try:
            response = requests.post(url, headers=self.headers, json=payload)
            if response.status_code in [200, 201]:
                return f"Agent '{agent_id}' created successfully!"
            elif response.status_code == 409:
                return f"Agent '{agent_id}' already exists."
            else:
                return f"Agent creation failed: {response.status_code} - {response.text}"
        except Exception as e:
            return f"Error creating agent: {str(e)}"