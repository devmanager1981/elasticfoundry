"""
Repository Generator for Elastic Agent Foundry
Creates GitHub-ready packages with agent configurations, documentation, and diagrams
"""

import os
import json
import zipfile
from io import BytesIO
from datetime import datetime
from typing import Dict, List, Optional


class RepositoryGenerator:
    """
    Generates exportable agent repositories with:
    - Agent YAML configuration
    - Tool definitions
    - README with usage instructions
    - Architecture diagrams
    - Sample data and ingest scripts
    """
    
    def __init__(self):
        """Initialize repository generator"""
        self.license_text = self._get_mit_license()
    
    def generate_repository(self, agent_config: Dict, output_format: str = "dict") -> Dict:
        """
        Generate complete repository structure for an agent.
        
        Args:
            agent_config: Agent configuration including:
                - agent_id: str
                - agent_name: str
                - template_type: str
                - mission: str
                - tools: List[Dict]
                - index_name: str
                - created_resources: List[str]
            output_format: "dict" or "zip"
        
        Returns:
            Dictionary with file paths and contents, or ZIP bytes
        """
        agent_id = agent_config.get("agent_id")
        agent_name = agent_config.get("agent_name", agent_id)
        template_type = agent_config.get("template_type", "Analyzer")
        mission = agent_config.get("mission", "")
        tools = agent_config.get("tools", [])
        index_name = agent_config.get("index_name", "")
        
        # Generate repository structure
        repo = {
            "README.md": self._generate_readme(agent_config),
            "LICENSE": self.license_text,
            "agent/config.yaml": self._generate_agent_yaml(agent_config),
            "tools/search_tool.json": self._generate_tool_definitions(tools),
            "docs/ARCHITECTURE.md": self._generate_architecture_doc(agent_config),
            "docs/architecture.mmd": self._generate_mermaid_diagram(agent_config),
            "scripts/setup.sh": self._generate_setup_script(agent_config),
            "examples/queries.md": self._generate_example_queries(agent_config),
        }
        
        if output_format == "zip":
            return self._create_zip(repo, agent_id)
        
        return repo
    
    def _generate_readme(self, config: Dict) -> str:
        """Generate README.md with usage instructions and value proposition"""
        agent_name = config.get("agent_name", config.get("agent_id"))
        template_type = config.get("template_type", "Analyzer")
        mission = config.get("mission", "")
        index_name = config.get("index_name", "")
        
        readme = f"""# {agent_name}

> An AI agent created with [Elastic Agent Foundry](https://github.com/elastic/agent-foundry)

## Overview

This agent was automatically generated using Elastic Agent Foundry, a platform for creating context-aware AI agents powered by Elasticsearch and ES|QL.

**Agent Type:** {template_type}  
**Mission:** {mission}  
**Data Source:** `{index_name}` index

## Features

- 🔍 Native Elasticsearch integration with ES|QL queries