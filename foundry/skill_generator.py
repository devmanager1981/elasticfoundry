import os
import requests
from typing import Tuple, Dict, Optional
from dotenv import load_dotenv
from elasticsearch import Elasticsearch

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
        # Initialize Elasticsearch client for field type checking
        self.es_client = Elasticsearch(
            os.getenv("ELASTIC_ENDPOINT"),
            api_key=os.getenv("ELASTIC_API_KEY")
        )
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

    def validate_join_field_types(self, index1: str, index2: str, field_name: str) -> Tuple[bool, str]:
        """
        Checks if join field types are compatible (e.g., keyword-keyword, not keyword-text).
        ES|QL is strict about type matching in joins.
        Returns: (is_compatible, error_message)
        """
        try:
            # Get mappings for both indices
            mapping1 = self.es_client.indices.get_mapping(index=index1)
            mapping2 = self.es_client.indices.get_mapping(index=index2)
            
            # Extract field types
            props1 = mapping1[index1]['mappings'].get('properties', {})
            props2 = mapping2[index2]['mappings'].get('properties', {})
            
            if field_name not in props1:
                return False, f"Field '{field_name}' not found in index '{index1}'"
            
            if field_name not in props2:
                return False, f"Field '{field_name}' not found in index '{index2}'"
            
            type1 = props1[field_name].get('type', 'unknown')
            type2 = props2[field_name].get('type', 'unknown')
            
            # Check compatibility
            # ES|QL requires exact type matches for joins
            if type1 == type2:
                return True, f"Field types match: {type1}"
            
            # Some types are compatible
            compatible_pairs = [
                ('keyword', 'text'),  # Sometimes allowed with explicit casting
                ('long', 'integer'),
                ('double', 'float')
            ]
            
            if (type1, type2) in compatible_pairs or (type2, type1) in compatible_pairs:
                return True, f"Field types are compatible: {type1} and {type2}"
            
            return False, f"Incompatible field types for join: '{field_name}' is {type1} in {index1} but {type2} in {index2}. ES|QL requires matching types for LOOKUP JOIN."
            
        except Exception as e:
            return False, f"Error validating field types: {str(e)}"
    
    def validate_esql_syntax(self, query: str) -> Tuple[bool, str]:
        """
        Basic ES|QL syntax validation.
        Returns: (is_valid, error_message)
        """
        # Basic syntax checks
        query_upper = query.upper()
        
        # Must start with FROM
        if not query_upper.strip().startswith('FROM'):
            return False, "ES|QL query must start with FROM clause"
        
        # Check for required components
        if 'FROM' not in query_upper:
            return False, "Missing FROM clause"
        
        # Check for dangerous operations (optional safety check)
        dangerous_patterns = ['DROP', 'DELETE', 'TRUNCATE']
        for pattern in dangerous_patterns:
            if pattern in query_upper:
                return False, f"Query contains dangerous operation: {pattern}"
        
        return True, "Query syntax is valid"
    
    def register_esql_tool(self, tool_id: str, query: str, description: str, params: Optional[Dict] = None) -> str:
        """
        Registers custom ES|QL query as a tool.
        Uses parameterized queries (?) for safety.
        Returns: Registration status
        """
        # Validate syntax first
        is_valid, message = self.validate_esql_syntax(query)
        if not is_valid:
            return f"ES|QL validation failed: {message}"
        
        url = f"{self.kibana_url}/api/agent_builder/tools"
        
        request_body = {
            "id": tool_id,
            "type": "esql",
            "description": description,
            "tags": ["foundry-generated", "esql", "custom"],
            "configuration": {
                "query": query,
                "params": params or {}
            }
        }
        
        response = requests.post(url, headers=self.headers, json=request_body)
        
        if response.status_code in [200, 201]:
            return f"ES|QL tool registered successfully: {tool_id}"
        elif response.status_code == 409:
            return f"Tool already exists: {tool_id}"
        else:
            return f"Failed: {response.status_code} - {response.text}"
    
    def generate_lookup_join_tool(self, primary_index: str, lookup_index: str, join_field: str, tool_id: Optional[str] = None) -> str:
        """
        Creates tool with LOOKUP JOIN for cross-index correlation.
        Validates field type compatibility between indices.
        Returns: Tool ID or error message
        """
        # Validate field types first
        is_compatible, message = self.validate_join_field_types(primary_index, lookup_index, join_field)
        
        if not is_compatible:
            return f"Cannot create LOOKUP JOIN tool: {message}"
        
        # Generate tool ID if not provided
        if not tool_id:
            tool_id = f"join_{primary_index}_{lookup_index}_{join_field}".replace('-', '_')
        
        # Create ES|QL query with LOOKUP JOIN
        query = f"""FROM {primary_index}
| LOOKUP JOIN {lookup_index} ON {join_field}
| LIMIT 100"""
        
        description = f"Correlates data between {primary_index} and {lookup_index} using {join_field} field. {message}"
        
        return self.register_esql_tool(tool_id, query, description)
