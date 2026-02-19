import os
import requests
import json
from dotenv import load_dotenv

# Load credentials from your .env file
load_dotenv()

class SkillGenerator:
    def __init__(self):
        # Cleans the URL of accidental characters common in Windows env files
        raw_url = os.getenv("KIBANA_URL", "").strip().strip('"').strip("'").lstrip('=')
        self.kibana_url = raw_url.rstrip('/')
        self.api_key = os.getenv("ELASTIC_API_KEY")
        
        self.headers = {
            "Authorization": f"ApiKey {self.api_key}",
            "Content-Type": "application/json",
            "kbn-xsrf": "true"
        }

    def register_tool(self, index_name):
        url = f"{self.kibana_url}/api/agent_builder/tools"
        safe_id = f"search_{index_name.replace('-', '_')}"
        
        # SCHEMA 1: The standard flat GA schema (Try this first)
        payload_flat = {
            "id": safe_id,
            "name": f"Search tool for {index_name}",
            "type": "index_search",
            "description": f"Finds factual info in the {index_name} index.",
            "configuration": {
                "indices": [index_name]
            }
        }

        # SCHEMA 2: The nested 'tool' wrapper (Common fallback for 8.x/9.x)
        payload_nested = { "tool": payload_flat }

        print(f"--- Attempting Tool Registration for: {safe_id} ---")

        for attempt, payload in enumerate([payload_flat, payload_nested], 1):
            try:
                print(f"Attempt {attempt}: Using {'flat' if attempt==1 else 'nested'} schema...")
                response = requests.post(url, headers=self.headers, json=payload)
                
                if response.status_code in [200, 201]:
                    print(f"SUCCESS: Tool '{safe_id}' registered successfully.")
                    return True
                elif response.status_code == 409:
                    print(f"INFO: Tool '{safe_id}' already exists.")
                    return True
                else:
                    print(f"FAILED (Attempt {attempt}): {response.status_code} - {response.text}")
            except Exception as e:
                print(f"ERROR: {str(e)}")
        
        return False

if __name__ == "__main__":
    # Ensure this matches the index created in Phase 1
    target_index = "agent-knowledge-base"
    
    gen = SkillGenerator()
    gen.register_tool(target_index)