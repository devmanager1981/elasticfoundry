# Implementation Plan: Elastic Agent Foundry

## Overview

This implementation plan converts the Elastic Agent Foundry design into discrete coding tasks. The plan builds on completed Phase 1 (Infrastructure Setup) and Phase 2 (Tool Registration) work, focusing on completing the workflow orchestration, agent deployment, UI development, and demo preparation.

## Tasks

- [ ] 1. Complete Core Backend Components
  - Enhance existing components with missing functionality
  - _Requirements: 1.1-1.6, 2.1-2.5, 3.1-3.6, 4.1-4.6, 5.1-5.5_

- [ ] 1.1 Enhance IngestManager with schema detection and confidence scoring
  - Add `detect_schema()` method that analyzes uploaded data
  - Implement `calculate_field_confidence()` for field type detection
  - Default to keyword type when confidence < 0.7 for semantic_text
  - Support CSV, JSON, and NDJSON format parsing
  - Add `upload_dataset()` method for bulk data ingestion
  - _Requirements: 9.1, 9.2, 9.5_

- [ ] 1.2 Write property test for schema detection confidence
  - **Property 17: Schema Detection Confidence**
  - **Validates: Requirements 9.2**

- [ ] 1.3 Add ES|QL type validation to SkillGenerator
  - Implement `validate_join_field_types()` to check field type compatibility
  - Add `register_esql_tool()` for custom parameterized ES|QL queries
  - Implement `generate_lookup_join_tool()` with type safety checks
  - Validate ES|QL syntax before tool registration
  - _Requirements: 5.1, 5.2, 5.3, 5.5_

- [ ] 1.4 Write property test for ES|QL join type compatibility
  - **Property 16: ES|QL Join Type Compatibility**
  - **Validates: Requirements 5.2**

- [ ] 1.5 Enhance AgentConfig with mission statement generation
  - Implement `generate_mission_statement()` for template-based missions
  - Add support for Analyzer, Cleaner, Summarizer, Compliance templates
  - Implement `configure_connectors()` for Slack/Jira integration
  - Update `create_custom_agent()` to accept mission parameter
  - _Requirements: 4.1, 4.2, 4.6, 6.1-6.5, 7.1-7.5_

- [ ] 1.6 Write unit tests for mission statement generation
  - Test each template type generates appropriate mission
  - Test mission statements restrict agent scope
  - _Requirements: 4.1, 4.2_

- [ ] 2. Implement Workflow Orchestrator
  - Create multi-step workflow management with error handling and rollback
  - _Requirements: 3.1-3.6_

- [ ] 2.1 Create WorkflowOrchestrator class with phase management
  - Implement `__init__()` with component dependencies
  - Implement `create_agent_pipeline()` for end-to-end workflow
  - Implement `execute_phase()` with error handling and logging
  - Add workflow_id generation and resource tracking
  - _Requirements: 3.1, 3.3, 3.5_

- [ ] 2.2 Implement rollback mechanism
  - Implement `rollback()` to clean up resources in reverse order
  - Implement `cleanup_orphaned_resources()` for failed workflows
  - Track created resources with workflow_id tags
  - Preserve pre-existing indices during rollback
  - _Requirements: 3.2_

- [ ] 2.3 Write property test for workflow phase ordering
  - **Property 3: Workflow Phase Ordering**
  - **Validates: Requirements 3.1, 3.2, 3.3**

- [ ] 2.4 Write property test for rollback completeness
  - **Property 18: Rollback Completeness**
  - **Validates: Requirements 3.2**

- [ ] 2.5 Add health check phase
  - Verify Elasticsearch connectivity before workflow starts
  - Verify Kibana API accessibility
  - Validate API key permissions
  - Return specific troubleshooting guidance on failures
  - _Requirements: 10.1, 10.2, 10.5_

- [ ] 2.6 Write unit tests for health checks
  - Test Elasticsearch connection failure handling
  - Test Kibana connection failure handling
  - Test API key permission validation
  - _Requirements: 10.1, 10.2, 10.3_

- [ ] 3. Checkpoint - Ensure backend components pass all tests
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 4. Build Web UI with Elastic EUI Components
  - Create React-based web interface using @elastic/eui
  - _Requirements: 11.1-11.5, 18.1-18.5_

- [ ] 4.1 Set up React project with @elastic/eui
  - Initialize React app with TypeScript
  - Install @elastic/eui and dependencies
  - Configure Elastic theme and global styles
  - Create basic app layout with navigation
  - _Requirements: 18.1, 18.5_

- [ ] 4.2 Create Dashboard component
  - Display available agent templates using EuiCard
  - Show list of created agents with status
  - Add navigation to upload and template selection pages
  - Use EuiBasicTable for agent list
  - _Requirements: 11.1, 13.1, 15.1_

- [ ] 4.3 Create Dataset Upload component
  - Implement drag-and-drop file upload with EuiFilePicker
  - Add file format validation (CSV, JSON, NDJSON)
  - Display data preview using EuiBasicTable (first 10 rows)
  - Show schema detection results with confidence scores
  - Add progress indicator with EuiProgress
  - _Requirements: 12.1-12.5_

- [ ] 4.4 Create Template Selection component
  - Display template cards with descriptions using EuiCard
  - Show template details on hover with EuiToolTip
  - Create configuration form with EuiForm components
  - Pre-populate form fields with template defaults
  - _Requirements: 13.1-13.5_

- [ ] 4.5 Create Real-Time Progress Tracker component
  - Display workflow phases with EuiSteps
  - Update phase status in real-time (pending, in-progress, completed, failed)
  - Highlight failed steps with error details
  - Show success message with next steps on completion
  - _Requirements: 14.1-14.5_

- [ ] 4.6 Create Log Viewer component
  - Display real-time logs using EuiCodeBlock
  - Implement auto-scroll to latest entry
  - Add color coding (green=success, yellow=warning, red=error)
  - Make log entries expandable for detailed API responses
  - Use WebSocket or polling for real-time updates
  - _Requirements: 14.5_

- [ ] 4.7 Create Agent Testing component
  - Implement chat interface with EuiCommentList
  - Add message input with EuiFieldText and send button
  - Show typing indicator with EuiLoadingSpinner
  - Display agent responses with proper formatting
  - Maintain conversation history during session
  - _Requirements: 16.1-16.5_

- [ ] 4.8 Create Configuration Export component
  - Add export button to agent details page
  - Generate ZIP file with agent YAML, tools, README
  - Include architecture diagram (PNG/SVG)
  - Provide download link with EuiButton
  - _Requirements: 17.1-17.5_

- [ ] 4.9 Write integration tests for UI components
  - Test file upload flow
  - Test template selection and configuration
  - Test progress tracker updates
  - Test agent chat interface
  - _Requirements: 11.1-18.5_

- [ ] 5. Implement Backend API Endpoints
  - Create FastAPI or Flask endpoints for UI integration
  - _Requirements: 11.1-17.5_

- [ ] 5.1 Create API server with CORS configuration
  - Set up FastAPI with CORS middleware
  - Configure routes for all UI operations
  - Add error handling and logging
  - _Requirements: 11.1_

- [ ] 5.2 Implement dataset upload endpoint
  - POST /api/upload - Accept file upload
  - Parse and validate file format
  - Call IngestManager.detect_schema()
  - Return schema detection results with confidence scores
  - _Requirements: 12.1-12.5_

- [ ] 5.3 Implement workflow execution endpoint
  - POST /api/workflows - Start agent creation workflow
  - Accept configuration (index_name, template_type, mission, connectors)
  - Call WorkflowOrchestrator.create_agent_pipeline()
  - Return workflow_id for status tracking
  - _Requirements: 3.1-3.6_

- [ ] 5.4 Implement workflow status endpoint
  - GET /api/workflows/{workflow_id} - Get workflow status
  - Return phase statuses and logs
  - Support real-time updates via WebSocket or SSE
  - _Requirements: 14.1-14.5_

- [ ] 5.5 Implement agent management endpoints
  - GET /api/agents - List all created agents
  - GET /api/agents/{agent_id} - Get agent details
  - POST /api/agents/{agent_id}/test - Send test message to agent
  - GET /api/agents/{agent_id}/export - Generate and download agent package
  - _Requirements: 15.1-15.5, 16.1-16.5, 17.1-17.5_

- [ ] 5.6 Implement health check endpoint
  - GET /api/health - Check Elasticsearch and Kibana connectivity
  - Return component status and troubleshooting guidance
  - _Requirements: 10.1-10.4_

- [ ] 5.7 Write API integration tests
  - Test all endpoints with valid and invalid inputs
  - Test error handling and status codes
  - Test workflow execution end-to-end
  - _Requirements: 3.1-17.5_

- [ ] 6. Checkpoint - Ensure UI and API integration works
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 7. Implement Repository Generation
  - Create GitHub-ready package export functionality
  - _Requirements: 8.1-8.7_

- [ ] 7.1 Create RepositoryGenerator class
  - Implement `generate_repository()` method
  - Create directory structure (agent/, tools/, docs/)
  - Generate agent YAML configuration file
  - Generate tool definition files
  - _Requirements: 8.1, 8.2_

- [ ] 7.2 Generate documentation files
  - Create README.md with usage instructions
  - Add "Value to the Community" section
  - Generate architecture diagram using Mermaid or Graphviz
  - Include example queries and prompts
  - Add open source license file (MIT or Apache 2.0)
  - _Requirements: 8.3, 8.4, 8.5, 8.7_

- [ ] 7.3 Implement ZIP export functionality
  - Package all files into ZIP archive
  - Include ingest scripts for data setup
  - Add sample data files
  - _Requirements: 8.6_

- [ ] 7.4 Write unit tests for repository generation
  - Test directory structure creation
  - Test file content generation
  - Test ZIP packaging
  - _Requirements: 8.1-8.7_

- [ ] 8. Test with Sample Datasets
  - Validate end-to-end workflow with provided test data
  - _Requirements: 9.1-9.5, 19.1-19.5_

- [ ] 8.1 Test financial news dataset ingestion
  - Upload data/raw/financial_news.json
  - Verify semantic_text mapping applied
  - Verify ingest pipeline processes data
  - Create search tool for financial_news index
  - _Requirements: 9.1, 9.2_

- [ ] 8.2 Test support tickets dataset ingestion
  - Upload data/raw/support_tickets.csv
  - Verify CSV parsing and schema detection
  - Verify confidence scoring for field types
  - Create search tool for support_tickets index
  - _Requirements: 9.1, 9.5_

- [ ] 8.3 Create Financial Analyst Agent
  - Use Analyzer template
  - Link to financial_news search tool
  - Test agent with queries about market sentiment
  - Verify agent uses ES|QL to query data
  - _Requirements: 7.3, 19.1-19.5_

- [ ] 8.4 Create Support Insight Agent
  - Use Analyzer template
  - Link to support_tickets search tool
  - Test agent with queries about common issues
  - Verify semantic search on issue descriptions
  - _Requirements: 7.3, 19.1-19.5_

- [ ] 8.5 Write property test for data format support
  - **Property 14: Data Format Support**
  - **Validates: Requirements 9.1, 9.2, 9.5**

- [ ] 9. Checkpoint - Ensure end-to-end workflow completes successfully
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 10. Create Demo Materials
  - Prepare video and documentation for hackathon submission
  - _Requirements: 20.1-20.5_

- [ ] 10.1 Record demonstration video (max 3 minutes)
  - Show dataset upload (financial_news.json)
  - Show template selection (Financial Analyst)
  - Show real-time progress tracker with log viewer
  - Show agent creation completion
  - Show agent testing with live queries
  - Emphasize ES|QL usage throughout
  - _Requirements: 20.1, 20.2, 20.3, 20.5_

- [ ] 10.2 Create project README.md
  - Add project overview and architecture
  - Include setup instructions
  - Add "Value to the Community" section
  - Include screenshots and demo GIFs
  - Add link to demo video
  - _Requirements: 20.4_

- [ ] 10.3 Create architecture diagram
  - Show component interactions
  - Highlight ES|QL integration
  - Include in README and exported packages
  - _Requirements: 8.3_

- [ ] 10.4 Prepare Devpost submission
  - Write 300-word project description
  - Highlight technical execution (ES|QL, semantic_text, type safety)
  - Emphasize impact (platform vs single agent)
  - Describe demo quality (real-time logs, native UI)
  - Include social media posts (if created)
  - _Requirements: 20.1-20.5_

- [ ] 10.5 Test complete submission package
  - Verify code repository is public with open source license
  - Verify README is clear and complete
  - Verify demo video is under 3 minutes
  - Verify all hackathon requirements met
  - _Requirements: 19.1-19.5, 20.1-20.5_

- [ ] 11. Final Checkpoint - Submission ready
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- Focus on ES|QL as the flagship technical feature for maximum judging impact
- Real-time log viewer adds "wow factor" to demo
- Platform approach (meta-agent) differentiates from single-purpose submissions
- All tests are required for comprehensive quality assurance
