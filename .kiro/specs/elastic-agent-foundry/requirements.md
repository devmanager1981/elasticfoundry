# Requirements Document

## Introduction

Elastic Agent Foundry is a platform that automatically creates custom AI Agents (configuration, workflows, tools, Elasticsearch indices, ingestion pipelines) for any dataset or use case without writing YAML manually. Instead of building a single agent, this platform builds the machine that builds agents - enabling developers to rapidly deploy specialized AI agents backed by Elasticsearch infrastructure.

## Glossary

- **Foundry**: The platform system that automates agent creation
- **Agent_Builder**: Elastic's Agent Builder service for defining custom agents
- **Ingest_Manager**: Component responsible for Elasticsearch infrastructure setup
- **Skill_Generator**: Component that registers tools/skills for agents via Kibana API
- **Agent_Config**: Component that creates and deploys agent configurations
- **Workflow_Orchestrator**: Component managing multi-step agent creation lifecycle
- **Mission_Statement**: A scoped instruction that defines an agent's purpose
- **ES|QL**: Elasticsearch Query Language used for agent tools
- **Semantic_Text**: Elasticsearch mapping type enabling vector search

## Requirements

### Requirement 1: Automated Elasticsearch Infrastructure Setup

**User Story:** As a developer, I want to automatically create Elasticsearch indices with AI-ready mappings, so that I can quickly prepare data for agent consumption without manual configuration.

#### Acceptance Criteria

1. WHEN a user provides an index name, THE Ingest_Manager SHALL create an Elasticsearch index with semantic_text mappings for vector search
2. WHEN creating an index, THE Ingest_Manager SHALL register a generic ingest pipeline with lowercase and trim processors
3. WHEN an index already exists, THE Ingest_Manager SHALL detect this and skip creation without errors
4. WHEN the Elasticsearch connection fails, THE Ingest_Manager SHALL return a clear error message
5. THE Ingest_Manager SHALL automatically apply the ingest pipeline as the default pipeline for the index
6. THE Ingest_Manager SHALL explicitly use semantic_text field type to enable native Elasticsearch vector database capabilities

### Requirement 2: Dynamic Tool Registration

**User Story:** As a developer, I want to automatically register search tools for my indices, so that agents can query my data without manual YAML configuration.

#### Acceptance Criteria

1. WHEN a user specifies an index name, THE Skill_Generator SHALL create a corresponding search tool via Kibana API
2. WHEN registering a tool, THE Skill_Generator SHALL use the correct GA schema with 'pattern' configuration
3. WHEN a tool already exists, THE Skill_Generator SHALL detect this and return a success message
4. WHEN Kibana is unreachable, THE Skill_Generator SHALL verify connectivity and return a descriptive error
5. THE Skill_Generator SHALL generate tool IDs that are safe for API usage (replacing hyphens with underscores)

### Requirement 3: Multi-Step Workflow Orchestration

**User Story:** As a developer, I want an orchestrated workflow that manages the complete agent creation lifecycle, so that all steps execute in the correct order with proper error handling.

#### Acceptance Criteria

1. WHEN the workflow starts, THE Workflow_Orchestrator SHALL execute infrastructure setup before tool registration
2. WHEN infrastructure setup fails, THE Workflow_Orchestrator SHALL halt execution and report the failure
3. WHEN tool registration completes, THE Workflow_Orchestrator SHALL proceed to agent creation
4. WHEN agent creation completes, THE Workflow_Orchestrator SHALL optionally configure external connectors
5. THE Workflow_Orchestrator SHALL log each step's status (pending, in-progress, completed, failed)
6. WHEN all steps complete successfully, THE Workflow_Orchestrator SHALL return a summary with agent endpoint URL

### Requirement 4: Agent Deployment with Mission Scoping

**User Story:** As a developer, I want to deploy agents with clear mission statements, so that agents stay focused on their intended purpose and don't answer off-topic queries.

#### Acceptance Criteria

1. WHEN creating an agent, THE Agent_Config SHALL include a mission statement in the system prompt
2. WHEN a mission statement is provided, THE Agent_Config SHALL format it to restrict agent behavior to the defined scope
3. WHEN registering an agent, THE Agent_Config SHALL link the agent to its corresponding search tools
4. WHEN an agent already exists, THE Agent_Config SHALL detect this and skip creation
5. THE Agent_Config SHALL use the correct GA schema for agent creation via Kibana API
6. WHEN a mission statement is provided, THE Agent_Config SHALL auto-generate appropriate ES|QL queries based on the mission context (e.g., "Financial Expert" generates queries for financial_news index)

### Requirement 5: ES|QL Query Generation

**User Story:** As a developer, I want to generate parameterized ES|QL queries for agent tools, so that agents can perform complex data operations safely.

#### Acceptance Criteria

1. WHEN generating a query tool, THE Skill_Generator SHALL create parameterized ES|QL queries using the ? placeholder
2. WHEN a query involves multiple indices, THE Skill_Generator SHALL use LOOKUP JOIN syntax for correlations
3. WHEN registering a query tool, THE Skill_Generator SHALL include guardrails to prevent inefficient queries
4. THE Skill_Generator SHALL provide natural language descriptions for each generated query tool
5. THE Skill_Generator SHALL validate ES|QL syntax before registration

### Requirement 6: External Connector Integration

**User Story:** As a developer, I want to optionally integrate external services like Slack or Jira, so that agents can perform actions beyond Elasticsearch queries.

#### Acceptance Criteria

1. WHEN a user selects external connectors, THE Agent_Config SHALL configure them as optional workflow steps
2. WHEN configuring a connector, THE Agent_Config SHALL use the External Actions step type
3. WHEN a connector is unavailable, THE Agent_Config SHALL gracefully skip it without failing the workflow
4. THE Agent_Config SHALL support Slack and Jira connectors as initial options
5. THE Agent_Config SHALL allow users to toggle connectors on/off via configuration

### Requirement 7: Template-Based Agent Generation

**User Story:** As a developer, I want to select from pre-built agent templates, so that I can quickly create agents for common use cases.

#### Acceptance Criteria

1. WHEN a user requests an agent template, THE Foundry SHALL provide options including Analyzer, Cleaner, Summarizer, and Compliance agents
2. WHEN a template is selected, THE Foundry SHALL generate appropriate mission statements and tool configurations
3. WHEN using the Analyzer template, THE Foundry SHALL configure tools for insight discovery
4. WHEN using the Cleaner template, THE Foundry SHALL configure tools for data quality checks
5. THE Foundry SHALL allow users to customize template parameters before deployment

### Requirement 8: Repository Generation

**User Story:** As a developer, I want to automatically generate a GitHub-ready repository for each agent, so that I can share and version control my agent configurations.

#### Acceptance Criteria

1. WHEN an agent is created, THE Foundry SHALL generate a repository structure with agent YAML, tools folder, and README
2. WHEN generating a repository, THE Foundry SHALL include ES ingest scripts and example prompts
3. WHEN generating documentation, THE Foundry SHALL create an architecture diagram showing the agent's components
4. THE Foundry SHALL include demo instructions in the README
5. THE Foundry SHALL add an open source license file to the repository
6. THE Foundry SHALL provide one-click ZIP export to make configurations easily remixable for the community
7. THE README SHALL include a "Value to the Community" section explaining how others can benefit from the agent

### Requirement 9: Data Ingestion Support

**User Story:** As a developer, I want to upload datasets in various formats, so that the Foundry can automatically prepare them for agent use.

#### Acceptance Criteria

1. WHEN a user uploads a CSV file, THE Ingest_Manager SHALL parse it and create appropriate index mappings
2. WHEN a user uploads JSON data, THE Ingest_Manager SHALL detect the schema and apply semantic_text to text fields
3. WHEN ingesting data, THE Ingest_Manager SHALL apply the registered ingest pipeline for normalization
4. WHEN schema detection fails, THE Ingest_Manager SHALL return a descriptive error with suggestions
5. THE Ingest_Manager SHALL support CSV, JSON, and NDJSON formats

### Requirement 10: Health Monitoring and Validation

**User Story:** As a developer, I want to verify that all components are healthy before agent creation, so that I can troubleshoot issues early.

#### Acceptance Criteria

1. WHEN the Foundry starts, THE system SHALL verify Elasticsearch connectivity
2. WHEN the Foundry starts, THE system SHALL verify Kibana API accessibility
3. WHEN a component fails health checks, THE system SHALL provide specific troubleshooting guidance
4. WHEN all health checks pass, THE system SHALL display a success summary
5. THE system SHALL validate API key permissions for both Elasticsearch and Kibana operations

### Requirement 11: Web-Based User Interface

**User Story:** As a developer, I want a web interface to interact with the Foundry, so that I can visually create and manage agents without using command-line tools.

#### Acceptance Criteria

1. WHEN a user accesses the Foundry UI, THE system SHALL display a dashboard showing available agent templates
2. WHEN a user selects a template, THE UI SHALL show a configuration form with relevant options
3. WHEN a user uploads a dataset, THE UI SHALL display a preview of the detected schema
4. WHEN agent creation is in progress, THE UI SHALL show real-time status updates for each phase
5. WHEN agent creation completes, THE UI SHALL display the agent endpoint URL and usage instructions

### Requirement 12: Dataset Upload Interface

**User Story:** As a developer, I want to upload datasets through a web form, so that I can easily prepare data for agent use without manual API calls.

#### Acceptance Criteria

1. WHEN a user visits the upload page, THE UI SHALL provide drag-and-drop file upload functionality
2. WHEN a file is uploaded, THE UI SHALL validate the file format (CSV, JSON, NDJSON)
3. WHEN validation succeeds, THE UI SHALL display the first 10 rows as a preview
4. WHEN a user confirms the upload, THE system SHALL trigger the Ingest_Manager to create the index
5. THE UI SHALL show a progress indicator during data ingestion

### Requirement 13: Agent Template Selection

**User Story:** As a developer, I want to browse and select agent templates visually, so that I can understand what each template does before creating an agent.

#### Acceptance Criteria

1. WHEN viewing templates, THE UI SHALL display cards showing template name, description, and use case
2. WHEN a user hovers over a template, THE UI SHALL show additional details including required tools
3. WHEN a user selects a template, THE UI SHALL navigate to a configuration page
4. THE UI SHALL support at least 4 templates: Analyzer, Cleaner, Summarizer, and Compliance
5. WHEN a template is selected, THE UI SHALL pre-populate configuration fields with template defaults

### Requirement 14: Real-Time Progress Tracking

**User Story:** As a developer, I want to see real-time progress during agent creation, so that I know what's happening and can identify issues quickly.

#### Acceptance Criteria

1. WHEN agent creation starts, THE UI SHALL display a progress tracker with all phases
2. WHEN a phase completes, THE UI SHALL update the tracker to show completion status
3. WHEN a phase fails, THE UI SHALL highlight the failed step and display error details
4. WHEN all phases complete, THE UI SHALL show a success message with next steps
5. THE UI SHALL allow users to view detailed logs for each phase

### Requirement 15: Agent Management Dashboard

**User Story:** As a developer, I want to view and manage all created agents, so that I can track my agents and access their configurations.

#### Acceptance Criteria

1. WHEN a user visits the dashboard, THE UI SHALL list all created agents with their status
2. WHEN viewing an agent, THE UI SHALL display its configuration, tools, and endpoint URL
3. WHEN a user clicks on an agent, THE UI SHALL show detailed information including creation date
4. THE UI SHALL provide a "Test Agent" button that opens a chat interface
5. THE UI SHALL allow users to download the agent's repository as a ZIP file

### Requirement 16: Interactive Agent Testing

**User Story:** As a developer, I want to test my agent directly from the UI, so that I can verify it works correctly before deploying.

#### Acceptance Criteria

1. WHEN a user clicks "Test Agent", THE UI SHALL open a chat interface
2. WHEN a user sends a message, THE UI SHALL call the Kibana chat API and display the response
3. WHEN the agent is processing, THE UI SHALL show a typing indicator
4. WHEN the agent responds, THE UI SHALL display the message with proper formatting
5. THE UI SHALL maintain conversation history during the testing session

### Requirement 17: Configuration Export

**User Story:** As a developer, I want to export agent configurations, so that I can share them with my team or version control them.

#### Acceptance Criteria

1. WHEN a user clicks "Export", THE UI SHALL generate a ZIP file containing all agent files
2. WHEN exporting, THE system SHALL include agent YAML, tool definitions, and README
3. WHEN exporting, THE system SHALL include sample queries and usage examples
4. THE exported package SHALL include an architecture diagram in PNG or SVG format
5. THE UI SHALL provide a download link for the exported package

### Requirement 18: Elastic UI Component Integration

**User Story:** As a developer, I want the UI to use Elastic's design system, so that the platform feels native to the Elastic ecosystem.

#### Acceptance Criteria

1. THE UI SHALL use @elastic/eui components for all interface elements
2. WHEN rendering forms, THE UI SHALL use EUI form components (EuiForm, EuiFieldText, EuiSelect)
3. WHEN displaying data, THE UI SHALL use EUI data components (EuiBasicTable, EuiCard)
4. WHEN showing progress, THE UI SHALL use EUI progress indicators (EuiProgress, EuiLoadingSpinner)
5. THE UI SHALL follow Elastic's color palette and spacing guidelines

### Requirement 19: Complete Agent Creation Pipeline

**User Story:** As a developer, I want a fully functional end-to-end agent creation pipeline, so that judges can test the complete system from data upload to agent interaction.

#### Acceptance Criteria

1. WHEN Phase 4 executes, THE Agent_Config SHALL successfully create a functional agent using the Kibana API
2. WHEN an agent is created, THE system SHALL verify the agent is accessible via the Kibana Agent Builder UI
3. WHEN testing the agent, THE system SHALL demonstrate that the agent can query Elasticsearch using registered tools
4. THE Agent_Config SHALL use the correct POST structure for agent creation as documented in Elastic's API
5. WHEN the pipeline completes, THE system SHALL provide a working agent endpoint that judges can interact with

### Requirement 20: Demo Video and Documentation

**User Story:** As a hackathon participant, I want to create compelling demo materials, so that judges can understand and evaluate my project effectively.

#### Acceptance Criteria

1. THE project SHALL include a demonstration video of maximum 3 minutes showing the complete workflow
2. WHEN creating the video, THE demo SHALL emphasize ES|QL usage as a flagship Elastic feature
3. THE video SHALL show: dataset upload, template selection, agent creation progress, and agent interaction
4. THE README SHALL include a "Value to the Community" section explaining benefits to other developers
5. THE video SHALL demonstrate the agent running in a native-feeling Elastic environment using @elastic/eui components
