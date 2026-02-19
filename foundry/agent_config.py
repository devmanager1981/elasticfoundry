import os
import requests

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

    def create_custom_agent(self, agent_id, tool_id):
        """Phase 4: Creates the tailored reasoning engine with the correct GA schema."""
        url = f"{self.kibana_url}/api/agent_builder/agents"
        
        # Consistent with the documentation: 'name' and 'id' at root
        payload = {
            "id": agent_id,
            "name": "Foundry Knowledge Expert", # Updated Agent Name
            "description": "Expert agent specializing in analyzing knowledge base data.",
            "configuration": {
                "instructions": (
                    "You are a specialized Knowledge Expert. "
                    "Always use the available search tools to find factual information before answering. "
                    "If you cannot find the answer, state that clearly."
                ),
                "tools": [{"id": tool_id}] # Link the tool we registered in Phase 2
            }
        }

        try:
            response = requests.post(url, headers=self.headers, json=payload)
            if response.status_code in [200, 201]:
                return f"Agent '{agent_id}' created successfully as 'Foundry Knowledge Expert'!"
            elif response.status_code == 409:
                return f"Agent '{agent_id}' already exists."
            else:
                return f"Agent creation failed: {response.status_code} - {response.text}"
        except Exception as e:
            return f"Error creating agent: {str(e)}"