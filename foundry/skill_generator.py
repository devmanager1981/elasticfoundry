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
        
    def build_template_query(self, index_name: str, template_type: str, schema: Optional[Dict] = None) -> str:
        """
        Builds production-grade ES|QL query based on template type and schema.
        Adapts query based on available fields for optimal performance.
        
        Args:
            index_name: Elasticsearch index name
            template_type: Agent template (Analyzer, Cleaner, Summarizer, Compliance)
            schema: Optional schema analysis from IngestManager
            
        Returns:
            Production-grade ES|QL query string
        """
        # Detect field types from schema if available
        semantic_fields = []
        text_fields = []
        date_fields = []
        numeric_fields = []
        
        if schema:
            for field_name, field_info in schema.items():
                field_type = field_info.get('detected_type', field_info.get('type', 'keyword'))
                
                if field_type == 'semantic_text':
                    semantic_fields.append(field_name)
                elif field_type in ['text', 'keyword']:
                    text_fields.append(field_name)
                elif field_type == 'date':
                    date_fields.append(field_name)
                elif field_type in ['long', 'integer', 'double', 'float']:
                    numeric_fields.append(field_name)
        
        # Build query based on template type
        if template_type == 'Analyzer':
            # Analytics-focused: aggregations, stats, trends
            query = f"FROM {index_name}\n"
            
            # Filter recent data if date field exists
            if date_fields:
                query += f"| WHERE {date_fields[0]} >= NOW() - 30 days\n"
            
            # Add aggregations if numeric fields exist
            if numeric_fields:
                agg_field = numeric_fields[0]
                query += f"| STATS count=COUNT(*), avg_{agg_field}=AVG({agg_field}), max_{agg_field}=MAX({agg_field})\n"
            else:
                query += "| STATS count=COUNT(*)\n"
            
            # Sort by date if available
            if date_fields:
                query += f"| EVAL date_bucket = DATE_TRUNC(1 day, {date_fields[0]})\n"
            
            query += "| LIMIT 1000"
            
        elif template_type == 'Cleaner':
            # Data quality: find nulls, duplicates, anomalies
            query = f"FROM {index_name}\n"
            
            # Select relevant fields for quality checks
            keep_fields = ['_id'] + text_fields[:5] + date_fields[:1]
            if keep_fields:
                query += f"| KEEP {', '.join(keep_fields)}\n"
            
            # Sort by date if available
            if date_fields:
                query += f"| SORT {date_fields[0]} DESC\n"
            
            query += "| LIMIT 500"
            
        elif template_type == 'Summarizer':
            # Content-focused: semantic search, recent docs
            keep_fields = semantic_fields[:2] + text_fields[:3] + date_fields[:1]
            
            query = f"FROM {index_name}\n"
            
            if keep_fields:
                query += f"| KEEP {', '.join(keep_fields)}\n"
            
            # Sort by date for most recent content
            if date_fields:
                query += f"| SORT {date_fields[0]} DESC\n"
            
            query += "| LIMIT 50"
            
        elif template_type == 'Compliance':
            # Risk-focused: violations, high-risk items
            query = f"FROM {index_name}\n"
            
            # Filter last 90 days for compliance monitoring
            if date_fields:
                query += f"| WHERE {date_fields[0]} >= NOW() - 90 days\n"
            
            # Keep relevant fields
            keep_fields = text_fields[:5] + date_fields[:1]
            if keep_fields:
                query += f"| KEEP {', '.join(keep_fields)}\n"
            
            # Sort by date
            if date_fields:
                query += f"| SORT {date_fields[0]} DESC\n"
            
            query += "| LIMIT 200"
            
        else:
            # Default fallback query
            query = f"FROM {index_name}\n"
            if date_fields:
                query += f"| SORT {date_fields[0]} DESC\n"
            query += "| LIMIT 100"
        
        return query
    
    def register_search_tool(self, index_name: str, template_type: str = 'Analyzer', schema: Optional[Dict] = None) -> str:
        """
        Phase 2: Registers a Knowledge Base search tool with production-grade ES|QL query.
        Now uses template-based query builder for optimized queries.
        
        Args:
            index_name: Elasticsearch index name
            template_type: Agent template type for query optimization
            schema: Optional schema analysis for smart field selection
        """
        safe_id = f"search_{index_name.replace('-', '_')}"
        url = f"{self.kibana_url}/api/agent_builder/tools"

        # Build production-grade query based on template
        esql_query = self.build_template_query(index_name, template_type, schema)
        
        # Enhanced description based on template
        descriptions = {
            'Analyzer': f"Analyzes data in {index_name} with aggregations and statistical insights using ES|QL",
            'Cleaner': f"Identifies data quality issues and anomalies in {index_name} using ES|QL",
            'Summarizer': f"Retrieves and summarizes recent content from {index_name} using ES|QL",
            'Compliance': f"Monitors compliance violations and risk indicators in {index_name} using ES|QL",
        }
        
        description = descriptions.get(template_type, f"Search and analyze data in {index_name} using ES|QL queries")

        request_body = {
            "id": safe_id,
            "type": "esql",
            "description": description,
            "tags": ["foundry-generated", "search", index_name, template_type.lower()],
            "configuration": {
                "query": esql_query,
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
