import os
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

    def setup_infrastructure(self, index_name):
        """Phase 1: Automates mapping and pipeline registration """
        
        # 1. Register the Generic Ingest Pipeline [cite: 60]
        pipeline_body = {
            "description": "Foundry standard cleaning pipeline",
            "processors": [
                {"lowercase": {"field": "text"}},  # Normalize text [cite: 37, 60]
                {"trim": {"field": "text"}}       # Basic cleaning
            ]
        }
        self.client.ingest.put_pipeline(id="foundry-clean-pipeline", body=pipeline_body)

        # 2. Create index with AI-Ready Mappings [cite: 36, 59]
        # Uses 'semantic_text' as established in your connection test 
        mappings = {
            "properties": {
                "text": { "type": "semantic_text" }
            }
        }
        
        if not self.client.indices.exists(index=index_name):
            self.client.indices.create(
                index=index_name, 
                mappings=mappings,
                settings={"index.default_pipeline": "foundry-clean-pipeline"} # Auto-apply pipeline [cite: 112]
            )
            return f"Infrastructure for {index_name} is ready."
        return f"Index {index_name} already exists."