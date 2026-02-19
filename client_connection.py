from elasticsearch import Elasticsearch
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize connection using credentials from .env
client = Elasticsearch(
    os.getenv("ELASTIC_ENDPOINT"), # e.g., "https://my-elasticsearch-project...:443"
    api_key=os.getenv("ELASTIC_API_KEY")
)

# VALIDATION STEP
try:
    if client.ping():
        print("Success: Connected to Elasticsearch!")
        print(f"Cluster Info: {client.info()}")
    else:
        print("Connection failed: Could not ping the cluster.")
except Exception as e:
    print(f"Connection error: {e}")