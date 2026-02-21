"""
Test script to verify index name sanitization is consistent
"""
import re

def backend_sanitize(filename):
    """Simulates backend sanitization logic from api/server.py"""
    # Remove file extension
    index_name = filename.rsplit('.', 1)[0].lower()
    # Replace non-alphanumeric with underscore
    index_name = re.sub(r'[^a-z0-9_]', '_', index_name)
    return index_name

# Test cases
test_files = [
    "financial_news.json",
    "support_tickets.csv",
    "customer-data.json",
    "sales data 2024.csv",
    "product_catalog.ndjson"
]

print("Testing index name sanitization:")
print("=" * 70)
for filename in test_files:
    backend_result = backend_sanitize(filename)
    print(f"File: {filename:30} -> Index: {backend_result}")

print("\n" + "=" * 70)
print("Expected tool IDs (search_{{index_name}}):")
print("=" * 70)
for filename in test_files:
    index_name = backend_sanitize(filename)
    tool_id = f"search_{index_name.replace('-', '_')}"
    print(f"Index: {index_name:30} -> Tool: {tool_id}")

