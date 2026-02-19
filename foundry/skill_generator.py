import os
import requests
from dotenv import load_dotenv

load_dotenv()

class SkillGenerator:
    def __init__(self):
        raw_url = os.getenv("KIBANA_URL", "").strip().strip('"').strip("'").lstrip('=')
        self.kibana_url = raw_url.rstrip('/')
        self.api_key = os.getenv("ELASTIC_API_KEY")
        self.headers = {
            "Authorization": f"ApiKey {self.api_key}",
            "Content-Type": "application/json",
            "kbn-xsrf": "true"
        }
    def verify_kibana(self):
        """Checks if the Kibana API is reachable and authenticated."""
        try:
            url = f"{self.kibana_url}/api/status"
            # We use a 15-second timeout to avoid hanging on network issues
            response = requests.get(url, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                return True, "Kibana is Online (Status: 200)"
            else:
                return False, f"Kibana Offline (Status: {response.status_code})"
        except Exception as e:
            return False, f"Connection Error: {str(e)}"
        
    def register_search_tool(self, index_name):
        """Phase 2: Registers a Knowledge Base search tool using correct Elastic Agent Builder API schema."""
        safe_id = f"search_{index_name.replace('-', '_')}"
        url = f"{self.kibana_url}/api/agent_builder/tools"

        # Correct schema based on official Elastic documentation
        # Tools API does NOT have a 'name' field - only id, type, description, tags, and configuration
        request_body = {
            "id": safe_id,
            "type": "esql",  # Using ES|QL type for flexible querying
            "description": f"Search and analyze data in the {index_name} index using ES|QL queries",
            "tags": ["foundry-generated", "search", index_name],
            "configuration": {
                "query": f"FROM {index_name} | LIMIT 100",
                "params": {}
            }
        }

        response = requests.post(url, headers=self.headers, json=request_body)
        
        if response.status_code in [200, 201]:
            return f"Tool registered successfully: {safe_id}"
        elif response.status_code == 409:
            return f"Tool already exists: {safe_id}"
        else:
            return f"Failed: {response.status_code} - {response.text}"