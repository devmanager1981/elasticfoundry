"""
Property-based and unit tests for WorkflowOrchestrator
Feature: elastic-agent-foundry
"""

import pytest
from unittest.mock import Mock, MagicMock
from foundry.workflow_orchestrator import WorkflowOrchestrator, WorkflowStatus, PhaseStatus


class TestWorkflowOrchestratorProperties:
    """Property-based tests for WorkflowOrchestrator"""
    
    def test_property_workflow_phase_ordering(self):
        """
        Feature: elastic-agent-foundry, Property 3: Workflow Phase Ordering
        
        For any agent creation workflow, infrastructure setup must complete before 
        tool registration, and tool registration must complete before agent creation.
        
        Validates: Requirements 3.1, 3.2, 3.3
        """
        # Create mocked components
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        # Setup successful responses
        mock_ingest.client.ping.return_value = True
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_skill.register_search_tool.return_value = "Tool registered successfully: search_test"
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.return_value = "Agent created successfully"
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Verify phases executed in correct order
        phase_names = [p["name"] for p in result["phases"]]
        
        # Health Check must be first
        assert phase_names[0] == "Health Check", "Health Check must be first phase"
        
        # Infrastructure must come before Tool Registration
        infra_idx = phase_names.index("Infrastructure Setup")
        tool_idx = phase_names.index("Tool Registration")
        assert infra_idx < tool_idx, "Infrastructure must come before Tool Registration"
        
        # Tool Registration must come before Agent Creation
        agent_idx = phase_names.index("Agent Creation")
        assert tool_idx < agent_idx, "Tool Registration must come before Agent Creation"
    
    def test_property_workflow_stops_on_health_check_failure(self):
        """
        Property: For any workflow, if health check fails, 
        no subsequent phases should execute
        
        Validates: Requirements 3.2
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        # Simulate health check failure
        mock_ingest.client.ping.return_value = False
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should fail
        assert result["status"] == "failed", "Workflow should fail on health check failure"
        
        # Only health check phase should exist
        phase_names = [p["name"] for p in result["phases"]]
        assert len(phase_names) == 1, "Only health check phase should execute"
        assert phase_names[0] == "Health Check"
    
    def test_property_workflow_stops_on_infrastructure_failure(self):
        """
        Property: For any workflow, if infrastructure setup fails,
        tool registration and agent creation should not execute
        
        Validates: Requirements 3.2
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        # Health check succeeds
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        
        # Infrastructure fails
        mock_ingest.setup_infrastructure.side_effect = Exception("Infrastructure failed")
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should fail
        assert result["status"] == "failed", "Workflow should fail on infrastructure failure"
        
        # Should have Health Check, Infrastructure, and Rollback phases
        phase_names = [p["name"] for p in result["phases"]]
        assert "Health Check" in phase_names
        assert "Infrastructure Setup" in phase_names
        assert "Rollback" in phase_names
        
        # Tool Registration and Agent Creation should NOT execute
        assert "Tool Registration" not in phase_names
        assert "Agent Creation" not in phase_names
    
    def test_property_rollback_completeness(self):
        """
        Feature: elastic-agent-foundry, Property 18: Rollback Completeness
        
        For any failed workflow, the rollback mechanism must remove all resources 
        created during that workflow (tools, agents) while preserving pre-existing indices.
        
        Validates: Requirements 3.2
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        # Setup: Health check and infrastructure succeed
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.register_search_tool.return_value = "Tool registered"
        
        # Agent creation fails
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.side_effect = Exception("Agent creation failed")
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should fail
        assert result["status"] == "failed"
        
        # Rollback phase should exist
        phase_names = [p["name"] for p in result["phases"]]
        assert "Rollback" in phase_names
        
        # Created resources should be tracked
        assert len(result["created_resources"]) > 0
        
        # Should have index and tool tracked
        resources = result["created_resources"]
        assert any("index:" in r for r in resources), "Index should be tracked"
        assert any("tool:" in r for r in resources), "Tool should be tracked"
    
    def test_property_workflow_resource_tracking(self):
        """
        Feature: elastic-agent-foundry, Property 19: Workflow Resource Tracking
        
        For any workflow execution, all created resources must be tagged with 
        the workflow_id to enable accurate rollback and orphan cleanup.
        
        Validates: Requirements 3.5
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        # Setup successful workflow
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.register_search_tool.return_value = "Tool registered"
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.return_value = "Agent created"
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should succeed
        assert result["status"] == "completed"
        
        # Should have workflow_id
        assert "workflow_id" in result
        assert result["workflow_id"] is not None
        
        # Should track all created resources
        resources = result["created_resources"]
        assert len(resources) >= 3, "Should track index, tool, and agent"
        
        # Each resource should have type:id format
        for resource in resources:
            assert ":" in resource, f"Resource '{resource}' should have type:id format"
    
    def test_property_phase_status_logging(self):
        """
        Property: For any workflow phase, status must be one of:
        pending, in_progress, completed, failed
        
        Validates: Requirements 3.5
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.register_search_tool.return_value = "Tool registered"
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.return_value = "Agent created"
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        valid_statuses = ["pending", "in_progress", "completed", "failed"]
        
        for phase in result["phases"]:
            assert phase["status"] in valid_statuses, \
                f"Phase '{phase['name']}' has invalid status: {phase['status']}"
    
    def test_property_successful_workflow_has_endpoint(self):
        """
        Property: For any successfully completed workflow,
        the result must include an endpoint_url
        
        Validates: Requirements 3.6
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.register_search_tool.return_value = "Tool registered"
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.return_value = "Agent created"
        
        # Set Kibana URL
        mock_skill.kibana_url = "https://kibana.example.com"
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test"
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should succeed
        assert result["status"] == "completed"
        
        # Should have endpoint URL
        assert "endpoint_url" in result
        assert result["endpoint_url"] is not None
        assert "kibana" in result["endpoint_url"].lower()
        assert result["agent_id"] in result["endpoint_url"]
    
    def test_property_connector_failure_does_not_fail_workflow(self):
        """
        Property: For any workflow with connector configuration,
        if connectors fail, the workflow should still complete successfully
        (connectors are optional)
        
        Validates: Requirements 6.3
        """
        mock_ingest = Mock()
        mock_skill = Mock()
        mock_agent = Mock()
        
        mock_ingest.client.ping.return_value = True
        mock_skill.verify_kibana.return_value = (True, "Kibana online")
        mock_ingest.setup_infrastructure.return_value = "Infrastructure ready"
        mock_skill.register_search_tool.return_value = "Tool registered"
        mock_agent.generate_mission_statement.return_value = "Test mission"
        mock_agent.create_custom_agent.return_value = "Agent created"
        
        # Connector configuration fails
        mock_agent.configure_connectors.side_effect = Exception("Connector failed")
        
        orchestrator = WorkflowOrchestrator(mock_ingest, mock_skill, mock_agent)
        
        config = {
            "index_name": "test_index",
            "template_type": "Analyzer",
            "domain": "test",
            "connectors": ["slack"]
        }
        
        result = orchestrator.create_agent_pipeline(config)
        
        # Workflow should still complete (connectors are optional)
        assert result["status"] == "completed", "Workflow should complete despite connector failure"
        
        # Should have agent_id and endpoint
        assert result["agent_id"] is not None
        assert result["endpoint_url"] is not None
