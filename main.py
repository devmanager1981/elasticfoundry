import os
import time
from foundry.ingest_manager import IngestManager
from foundry.skill_generator import SkillGenerator

def run_foundry_pipeline():
    """
    Triggers the end-to-end Elastic Foundry pipeline:
    Phase 1: Setup Elasticsearch Infrastructure (Index, Mappings, Pipelines)
    Phase 2: Generate Agent Skills (Kibana Tool Registration)
    """
    
    # --- CONFIGURATION ---
    index_name = "agent-knowledge-base"
    print(f"🚀 Initializing Foundry for index: {index_name}")

    # --- PHASE 1: INFRASTRUCTURE ---
    print("\n--- Starting Phase 1: Infrastructure ---")
    ingest_mgr = IngestManager()
    
    # Connection Health Check
    if ingest_mgr.client.ping():
        print("[✔] Elasticsearch Connection: Success")
    else:
        print("[✘] Elasticsearch Connection: Failed. Check your ELASTIC_ENDPOINT and API Key.")
        return

    # Setup Index and Mappings
    try:
        infra_result = ingest_mgr.setup_infrastructure(index_name)
        print(f"[✔] {infra_result}")
    except Exception as e:
        print(f"[✘] Infrastructure setup failed: {e}")
        return

    # --- PHASE 2: TOOLING & SKILLS ---
    print("\n--- Starting Phase 2: Tooling & Skills ---")
    skill_gen = SkillGenerator()
    
    # 1. Verify Kibana Accessibility
    kibana_ok, kibana_msg = skill_gen.verify_kibana()
    if kibana_ok:
        print(f"[✔] {kibana_msg}")
    else:
        print(f"[✘] {kibana_msg}")
        print("    Tip: Ensure KIBANA_URL is correct and the API Key has Kibana management permissions.")
        return

    # 2. Register Search Tool
    # This uses the GA 'pattern' configuration required by the Agent Builder API
    print(f"[*] Registering agent tools for '{index_name}'...")
    reg_result = skill_gen.register_search_tool(index_name)
    
    if "successfully" in reg_result.lower() or "already exists" in reg_result.lower():
        print(f"[✔] {reg_result}")
    else:
        print(f"[✘] {reg_result}")
        return

    print("\n✨ Phase 2 Complete. Your Agent now has 'Skills' to read and reason over your data!")
    print(f"🔗 You can now use the '{index_name}' tool in the Kibana Agent Builder UI.")

if __name__ == "__main__":
    run_foundry_pipeline()