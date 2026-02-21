import os
import csv
import json
from typing import List, Dict, Tuple
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

class IngestManager:
    def __init__(self):
        # Authenticate using the connection logic from your sample 
        self.client = Elasticsearch(
            os.getenv("ELASTIC_ENDPOINT"),
            api_key=os.getenv("ELASTIC_API_KEY")
        )
        self.confidence_threshold = 0.7  # Threshold for semantic_text confidence

    def setup_infrastructure(self, index_name: str, data: List[Dict] = None):
        """
        Phase 1: Automates mapping and pipeline registration.
        If data is provided, uses schema detection for intelligent mapping.
        Otherwise, uses default semantic_text mapping.
        """
        
        # 1. Register the Generic Ingest Pipeline
        pipeline_body = {
            "description": "Foundry standard cleaning pipeline",
            "processors": [
                {"lowercase": {"field": "text", "ignore_failure": True}},  # Normalize text
                {"trim": {"field": "text", "ignore_failure": True}}       # Basic cleaning
            ]
        }
        self.client.ingest.put_pipeline(id="foundry-clean-pipeline", body=pipeline_body)

        # 2. Determine mappings
        if data:
            # Use schema detection for intelligent mapping
            schema_result = self.detect_schema(data)
            mappings = schema_result["mappings"]
        else:
            # Default to semantic_text for 'text' field
            mappings = {
                "properties": {
                    "text": {"type": "semantic_text"}
                }
            }
        
        # 3. Create index with mappings (only if it doesn't exist)
        if self.client.indices.exists(index=index_name):
            # Index already exists - check if it has data
            doc_count = self.client.count(index=index_name)["count"]
            
            if doc_count > 0:
                # Preserve existing data - don't recreate
                print(f"Index '{index_name}' already exists with {doc_count} documents - preserving data")
                return f"Infrastructure for {index_name} is ready (preserved {doc_count} existing documents)."
            else:
                # Empty index - safe to recreate with correct mappings
                self.client.indices.delete(index=index_name)
                print(f"Deleted empty index '{index_name}' for clean setup")
        
        # Create fresh index
        self.client.indices.create(
            index=index_name, 
            mappings=mappings,
            settings={"index.default_pipeline": "foundry-clean-pipeline"}
        )
        return f"Infrastructure for {index_name} is ready."

    def calculate_field_confidence(self, field_name: str, sample_values: List) -> float:
        """
        Calculates confidence score for field type detection.
        Considers: value length, uniqueness, text patterns.
        Returns: Confidence score (0.0-1.0)
        """
        if not sample_values:
            return 0.0
        
        # Filter out None values
        valid_values = [v for v in sample_values if v is not None]
        if not valid_values:
            return 0.0
        
        # Convert all values to strings for analysis
        str_values = [str(v) for v in valid_values]
        
        # Calculate metrics
        avg_length = sum(len(v) for v in str_values) / len(str_values)
        unique_ratio = len(set(str_values)) / len(str_values)
        
        # Heuristics for semantic_text confidence
        confidence = 0.0
        
        # Long text suggests semantic_text (descriptions, articles, etc.)
        if avg_length > 100:
            confidence += 0.5  # Increased weight for long text
        elif avg_length > 50:
            confidence += 0.3
        elif avg_length > 20:
            confidence += 0.2
        else:
            confidence += 0.1
        
        # High uniqueness suggests descriptive text
        # But even low uniqueness with long text can be semantic
        if unique_ratio > 0.8:
            confidence += 0.3
        elif unique_ratio > 0.5:
            confidence += 0.2
        elif avg_length > 100:
            # Long text with low uniqueness still gets some credit
            confidence += 0.1
        else:
            confidence += 0.05
        
        # Field name hints
        text_field_names = ['text', 'description', 'content', 'body', 'message', 'summary', 'notes']
        if any(hint in field_name.lower() for hint in text_field_names):
            confidence += 0.2
        
        return min(confidence, 1.0)  # Cap at 1.0
    
    def detect_schema(self, data: List[Dict]) -> Dict:
        """
        Analyzes data structure and suggests mappings with confidence scores.
        Returns: Mapping configuration with confidence levels (0.0-1.0).
        If confidence < 0.7 for semantic_text, defaults to keyword for safety.
        """
        if not data:
            return {
                "mappings": {"properties": {}},
                "schema_analysis": {}
            }
        
        # Analyze first 100 rows for schema detection
        sample_size = min(100, len(data))
        sample_data = data[:sample_size]
        
        # Collect all field names
        all_fields = set()
        for record in sample_data:
            all_fields.update(record.keys())
        
        # Analyze each field
        schema_results = {}
        mappings = {"properties": {}}
        
        for field_name in all_fields:
            # Collect sample values for this field
            sample_values = [record.get(field_name) for record in sample_data if field_name in record]
            
            if not sample_values:
                continue
            
            # Determine field type
            first_value = next((v for v in sample_values if v is not None), None)
            
            if first_value is None:
                field_type = "keyword"
                confidence = 0.5
            elif isinstance(first_value, bool):
                field_type = "boolean"
                confidence = 1.0
            elif isinstance(first_value, int):
                field_type = "long"
                confidence = 1.0
            elif isinstance(first_value, float):
                field_type = "double"
                confidence = 1.0
            elif isinstance(first_value, dict):
                # Nested object - use 'object' type (Elasticsearch will handle nested structure)
                field_type = "object"
                confidence = 1.0
            elif isinstance(first_value, list):
                # Array field - check if it's array of objects or primitives
                if first_value and isinstance(first_value[0], dict):
                    field_type = "nested"  # Array of objects
                else:
                    field_type = "keyword"  # Array of primitives
                confidence = 1.0
            elif isinstance(first_value, str):
                # Calculate confidence for semantic_text
                confidence = self.calculate_field_confidence(field_name, sample_values)
                
                # Use semantic_text only if confidence is high enough
                if confidence >= self.confidence_threshold:
                    field_type = "semantic_text"
                else:
                    field_type = "keyword"
            else:
                field_type = "keyword"
                confidence = 0.5
            
            # Store results
            schema_results[field_name] = {
                "detected_type": field_type,
                "confidence_score": round(confidence, 2),
                "sample_values": sample_values[:3],  # First 3 samples
                "recommendation": "high_confidence" if confidence >= 0.8 else 
                                 "medium_confidence" if confidence >= 0.6 else 
                                 "needs_review"
            }
            
            # Build mappings
            mappings["properties"][field_name] = {"type": field_type}
        
        return {
            "mappings": mappings,
            "schema_analysis": schema_results
        }
    
    def upload_dataset(self, index_name: str, data: List[Dict], format: str = "json") -> str:
        """
        Ingests data into the specified index.
        Supports: CSV, JSON, NDJSON
        Returns: Ingestion status
        """
        if not data:
            return "Error: No data provided for ingestion"
        
        try:
            # Bulk index the data
            from elasticsearch.helpers import bulk
            
            print(f"Uploading {len(data)} documents to index '{index_name}'")
            
            actions = [
                {
                    "_index": index_name,
                    "_source": record
                }
                for record in data
            ]
            
            success, failed = bulk(self.client, actions, raise_on_error=False)
            
            # Force refresh to make documents immediately searchable
            self.client.indices.refresh(index=index_name)
            
            print(f"Upload result: {success} succeeded, {len(failed) if failed else 0} failed")
            
            if failed:
                print(f"Failed documents: {failed[:5]}")  # Print first 5 failures
                return f"Ingestion completed with errors: {success} succeeded, {len(failed)} failed"
            
            return f"Successfully ingested {success} documents into {index_name}"
            
        except Exception as e:
            print(f"Upload exception: {str(e)}")
            import traceback
            traceback.print_exc()
            return f"Ingestion failed: {str(e)}"
    
    def parse_csv(self, file_path: str) -> List[Dict]:
        """Parse CSV file and return list of dictionaries"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            raise ValueError(f"CSV parsing failed: {str(e)}")
    
    def parse_json(self, file_path: str) -> List[Dict]:
        """Parse JSON file and return list of dictionaries"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Handle both single object and array
                if isinstance(data, list):
                    return data
                else:
                    return [data]
        except Exception as e:
            raise ValueError(f"JSON parsing failed: {str(e)}")
    
    def parse_ndjson(self, file_path: str) -> List[Dict]:
        """Parse NDJSON file and return list of dictionaries"""
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data.append(json.loads(line))
            return data
        except Exception as e:
            raise ValueError(f"NDJSON parsing failed: {str(e)}")
