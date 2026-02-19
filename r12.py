import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

# Clean the URL
raw_url = os.getenv("KIBANA_URL", "").strip().strip('"').lstrip('=')
KIBANA_URL = raw_url.rstrip('/')
API_KEY = os.getenv("ELASTIC_API_KEY")

headers = {
    "Authorization": f"ApiKey {API_KEY}",
    "Content-Type": "application/json",
    "kbn-xsrf": "true"
}

def inspect_existing_tools():
    # This endpoint lists all tools registered in Agent Builder
    url = f"{KIBANA_URL}/api/agent_builder/tools"
    
    print(f"--- Fetching existing tools from {url} ---")
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            tools = response.json()
            # Print with indent=4 so you can clearly see the 'flat' vs 'nested' structure
            print(json.dumps(tools, indent=4))
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    inspect_existing_tools()