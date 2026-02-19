# Design Document: Elastic Agent Foundry

## Overview

Elastic Agent Foundry is a platform-level system that automates the creation of custom AI agents backed by Elasticsearch infrastructure. Rather than building a single-purpose agent, the Foundry acts as a "meta-agent" - a system that generates specialized agents on demand. This approach maximizes impact by enabling developers to rapidly deploy domain-specific agents without manual YAML configuration or infrastructure setup.

The system orchestrates four core phases:
1. **Infrastructure Setup**: Automated Elasticsearch index creation with AI-ready mappings
2. **Tool Registration**: Dynamic ES|QL tool generation via Kibana API
3. **Agent Deployment**: Mission-scoped agent creation with linked tools
4. **Repository Generation**: GitHub-ready package export for community sharing

This design leverages Elastic's Agent Builder, Elasticsearch semantic_text capabilities, and ES|QL query language to create a hackathon-winning platform that demonstrates technical mastery while delivering immediate practical value.

### Strategic Advantages for Hackathon Judging

**Technical Execution (30%)**:
- Deep integration with ES|QL (Elastic's flagship 2026 feature)
- Type-safe LOOKUP JOIN handling with field compatibility validation
- Automated semantic_text mapping with confidence scoring
- Comprehensive error handling with rollback mechanisms

**Potential Impact & Wow Factor (30%)**:
- Platform approach: builds the machine that builds agents (meta-level innovation)
- Enables infinite use cases vs. single-purpose demos
- Community value: exportable configurations help others learn Elastic
- Real-time log viewer creates impressive demo experience

**Demo Quality (30%)**:
- End-to-end workflow: upload CSV → agent creation → live testing (< 3 minutes)
- Visual progress tracking with @elastic/eui components
- Native Elastic look-and-feel increases perceived polish
- Architecture diagrams and documentation show professionalism

**Social (10%)**:
- Shareable agent configurations encourage community engagement
- "Value to Community" section in exports promotes viral sharing
- Multiple micro-agents = multiple social media posts

## Architecture

### Strategic Technical Focus: ES|QL as Flagship Feature

ES|QL (Elasticsearch Query Language) is Elastic's flagship 2026 feature and represents a significant competitive advantage for this project. The Foundry's emphasis on ES|QL-based tools demonstrates:

1. **Technical Mastery**: Understanding of Elastic's latest query paradigm
2. **Type Safety**: Proper handling of field type compatibility in LOOKUP JOINs
3. **Query Guardrails**: Parameterized queries prevent inefficient operations
4. **Cross-Index Correlation**: LOOKUP JOIN enables sophisticated multi-index analysis

**Why ES|QL Matters for Judging**:
- Shows deep integration with Elastic's modern architecture
- Demonstrates understanding of type systems and query optimization
- Enables complex analytical capabilities beyond simple search
- Aligns with Elastic's strategic direction for 2026

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Elastic Agent Foundry                     │
│                      (Orchestration Layer)                   │
└────────────┬────────────────────────────────────────────────┘
             │
             ├──────────────┬──────────────┬──────────────┐
             │              │              │              │
             ▼              ▼              ▼              ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
    │  Ingest    │  │   Skill    │  │   Agent    │  │  Workflow  │
    │  Manager   │  │ Generator  │  │   Config   │  │Orchestrator│
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │               │
          ▼               ▼               ▼               ▼
    ┌──────────────────────────────────────────────────────────┐
    │              Elasticsearch Cluster                        │
    │  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
    │  │  Index   │  │ Ingest   │  │ Vector   │               │
    │  │  Store   │  │ Pipeline │  │  Search  │               │
    │  └──────────┘  └──────────┘  └──────────┘               │
    └──────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────┐
    │                    Kibana API Layer                       │
    │  ┌──────────────┐         ┌──────────────┐              │
    │  │ Agent Builder│         │  Tool Registry│              │
    │  │     API      │         │      API      │              │
    │  └──────────────┘         └──────────────┘              │
    └──────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Request
     │
     ▼
┌─────────────────┐
│ Web UI / CLI    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│         Workflow Orchestrator               │
│  (Manages multi-step agent creation)        │
└────┬────────────┬────────────┬──────────────┘
     │            │            │
     │ Step 1     │ Step 2     │ Step 3
     ▼            ▼            ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ Ingest   │ │  Skill   │ │  Agent   │
│ Manager  │ │Generator │ │  Config  │
└────┬─────┘ └────┬─────┘ └────┬─────┘
     │            │            │
     ▼            ▼            ▼
┌────────────────────────────────┐
│    Elasticsearch + Kibana      │
└────────────────────────────────┘
```

## Components and Interfaces

### 1. Ingest Manager

**Purpose**: Automates Elasticsearch infrastructure setup including index creation, mapping configuration, and ingest pipeline registration.

**Key Responsibilities**:
- Create indices with semantic_text mappings for vector search
- Register generic ingest pipelines for data normalization
- Validate index existence before creation
- Handle schema detection for uploaded datasets

**Interface**:
```python
class IngestManager:
    def __init__(self):
        # Initialize Elasticsearch client with API key authentication
        
    def setup_infrastructure(self, index_name: str) -> str:
        # Creates index with AI-ready mappings and ingest pipeline
        # Returns: Status message
        
    def upload_dataset(self, index_name: str, data: List[Dict], format: str) -> str:
        # Ingests data into the specified index
        # Supports: CSV, JSON, NDJSON
        # Returns: Ingestion status
        
    def detect_schema(self, data: List[Dict]) -> Dict:
        # Analyzes data structure and suggests mappings with confidence scores
        # Returns: Mapping configuration with confidence levels (0.0-1.0)
        # If confidence < 0.7 for semantic_text, defaults to keyword for safety
        
    def calculate_field_confidence(self, field_name: str, sample_values: List) -> float:
        # Calculates confidence score for field type detection
        # Considers: value length, uniqueness, text patterns
        # Returns: Confidence score (0.0-1.0)
```

**Elasticsearch Integration**:
- Uses `elasticsearch-py` client for all operations
- Applies `semantic_text` field type to enable native vector search
- Registers ingest pipelines with lowercase and trim processors
- Sets default pipeline on index creation for automatic data cleaning

### 2. Skill Generator

**Purpose**: Dynamically creates and registers ES|QL-based tools via the Kibana API, enabling agents to query Elasticsearch data.

**Key Responsibilities**:
- Generate parameterized ES|QL queries with guardrails
- Register tools using correct Kibana Agent Builder API schema
- Create natural language descriptions for tool discovery
- Validate tool existence before registration

**Interface**:
```python
class SkillGenerator:
    def __init__(self):
        # Initialize Kibana API client with authentication
        
    def verify_kibana(self) -> Tuple[bool, str]:
        # Checks Kibana API connectivity
        # Returns: (success, message)
        
    def register_search_tool(self, index_name: str) -> str:
        # Creates ES|QL search tool for the specified index
        # Returns: Registration status
        
    def register_esql_tool(self, tool_id: str, query: str, description: str) -> str:
        # Registers custom ES|QL query as a tool
        # Uses parameterized queries (?) for safety
        # Returns: Registration status
        
    def generate_lookup_join_tool(self, primary_index: str, lookup_index: str, join_field: str) -> str:
        # Creates tool with LOOKUP JOIN for cross-index correlation
        # Validates field type compatibility between indices
        # Returns: Tool ID
        
    def validate_join_field_types(self, index1: str, index2: str, field_name: str) -> Tuple[bool, str]:
        # Checks if join field types are compatible (e.g., keyword-keyword, not keyword-text)
        # ES|QL is strict about type matching in joins
        # Returns: (is_compatible, error_message)
```

**Kibana API Integration**:
- POST to `/api/agent_builder/tools` for tool registration
- Uses correct GA schema: `{id, type, description, tags, configuration}`
- Tool type: `esql` for ES|QL query execution
- Includes guardrails via parameterized queries to prevent inefficient operations

### 3. Agent Config

**Purpose**: Creates and deploys custom agents with mission-scoped instructions and linked tools.

**Key Responsibilities**:
- Generate mission statements that constrain agent behavior
- Link agents to registered tools
- Deploy agents via Kibana Agent Builder API
- Configure optional external connectors (Slack, Jira)

**Interface**:
```python
class AgentConfig:
    def __init__(self):
        # Initialize Kibana API client
        
    def create_custom_agent(self, agent_id: str, tool_ids: List[str], mission: str) -> str:
        # Creates agent with specified tools and mission
        # Returns: Agent creation status
        
    def generate_mission_statement(self, template_type: str, domain: str) -> str:
        # Creates focused mission statement based on template
        # Templates: Analyzer, Cleaner, Summarizer, Compliance
        # Returns: Mission statement text
        
    def configure_connectors(self, agent_id: str, connectors: List[str]) -> str:
        # Adds external action connectors to agent
        # Returns: Configuration status
```

**Agent Builder API Integration**:
- POST to `/api/agent_builder/agents` for agent creation
- Schema: `{id, name, description, configuration: {instructions, tools}}`
- Mission statements embedded in `configuration.instructions`
- Tools linked via `configuration.tools` array with tool IDs

### 4. Workflow Orchestrator

**Purpose**: Manages the multi-step agent creation lifecycle with proper sequencing, error handling, and status tracking.

**Key Responsibilities**:
- Execute phases in correct order (infrastructure → tools → agent → connectors)
- Handle failures gracefully with rollback capability
- Log progress for each phase
- Provide real-time status updates to UI

**Interface**:
```python
class WorkflowOrchestrator:
    def __init__(self, ingest_manager, skill_generator, agent_config):
        # Initialize with component dependencies
        
    def create_agent_pipeline(self, config: Dict) -> Dict:
        # Executes complete agent creation workflow
        # Config includes: index_name, template_type, mission, connectors
        # Returns: {status, agent_id, endpoint_url, errors}
        
    def execute_phase(self, phase_name: str, phase_func: Callable) -> Tuple[bool, str]:
        # Executes a single phase with error handling
        # Returns: (success, message)
        
    def rollback(self, completed_phases: List[str]) -> None:
        # Cleans up resources if workflow fails
        # Removes created indices, tools, agents in reverse order
        # Preserves resources that existed before workflow started
        
    def cleanup_orphaned_resources(self, workflow_id: str) -> Dict:
        # Identifies and removes orphaned tools/agents from failed workflows
        # Prevents Kibana environment clutter
        # Returns: {deleted_tools: [], deleted_agents: [], preserved_indices: []}
```

**Workflow Phases**:
1. **Health Check**: Verify Elasticsearch and Kibana connectivity
2. **Infrastructure Setup**: Create index and ingest pipeline
3. **Tool Registration**: Register ES|QL search tools
4. **Agent Creation**: Deploy agent with mission and tools
5. **Connector Configuration**: Add optional external integrations
6. **Repository Generation**: Create GitHub-ready package

## Data Models

### Agent Configuration Model

```python
@dataclass
class AgentConfiguration:
    agent_id: str
    name: str
    template_type: str  # Analyzer, Cleaner, Summarizer, Compliance
    mission_statement: str
    index_name: str
    tool_ids: List[str]
    connectors: List[str]  # Optional: ["slack", "jira"]
    created_at: datetime
    endpoint_url: str
```

### Tool Definition Model

```python
@dataclass
class ToolDefinition:
    tool_id: str
    tool_type: str  # "esql"
    description: str
    index_name: str
    esql_query: str
    parameters: Dict[str, str]  # Parameter name -> type mapping
    tags: List[str]
```

### Index Configuration Model

```python
@dataclass
class IndexConfiguration:
    index_name: str
    mappings: Dict
    pipeline_id: str
    semantic_fields: List[str]  # Fields with semantic_text type
    created_at: datetime

@dataclass
class SchemaDetectionResult:
    field_name: str
    detected_type: str  # "semantic_text", "keyword", "long", etc.
    confidence_score: float  # 0.0-1.0
    sample_values: List[str]
    recommendation: str  # "high_confidence", "medium_confidence", "needs_review"
```

### Workflow Status Model

```python
@dataclass
class WorkflowStatus:
    workflow_id: str
    phases: List[PhaseStatus]
    overall_status: str  # "pending", "in_progress", "completed", "failed"
    agent_id: Optional[str]
    endpoint_url: Optional[str]
    errors: List[str]
    created_resources: List[str]  # Track for rollback: ["index:my_index", "tool:search_my_index"]
    
@dataclass
class PhaseStatus:
    phase_name: str
    status: str  # "pending", "in_progress", "completed", "failed"
    message: str
    timestamp: datetime
    logs: List[str]  # Detailed execution logs for real-time viewing
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Infrastructure Creation Idempotence
*For any* index name, calling `setup_infrastructure` multiple times should result in the same final state without errors, whether the index exists or not.
**Validates: Requirements 1.3**

### Property 2: Tool Registration Uniqueness
*For any* tool ID, registering a tool multiple times should either succeed or return a "tool already exists" message, never creating duplicate tools.
**Validates: Requirements 2.3**

### Property 3: Workflow Phase Ordering
*For any* agent creation workflow, infrastructure setup must complete before tool registration, and tool registration must complete before agent creation.
**Validates: Requirements 3.1, 3.2, 3.3**

### Property 4: Mission Statement Constraint
*For any* generated agent, the mission statement in the system prompt should restrict the agent to its defined domain, preventing off-topic responses.
**Validates: Requirements 4.1, 4.2**

### Property 5: ES|QL Query Safety
*For any* generated ES|QL query tool, the query must use parameterized placeholders (?) to prevent injection attacks and inefficient operations.
**Validates: Requirements 5.1, 5.3**

### Property 6: Workflow Failure Isolation
*For any* workflow phase that fails, subsequent phases should not execute, and the workflow should report the specific failure point.
**Validates: Requirements 3.2**

### Property 7: Tool-Agent Linkage
*For any* created agent, all tool IDs in the agent's configuration must correspond to successfully registered tools.
**Validates: Requirements 4.3**

### Property 8: Index-Tool Correspondence
*For any* registered search tool, the index referenced in the ES|QL query must exist in Elasticsearch.
**Validates: Requirements 2.1**

### Property 9: Semantic Text Field Presence
*For any* index created by the Ingest Manager, at least one field must have the `semantic_text` type to enable vector search.
**Validates: Requirements 1.1, 1.6**

### Property 10: Pipeline Application
*For any* index created with an ingest pipeline, documents ingested into that index must be processed by the pipeline automatically.
**Validates: Requirements 1.5**

### Property 11: Health Check Prerequisite
*For any* workflow execution, Elasticsearch and Kibana connectivity must be verified before attempting infrastructure setup.
**Validates: Requirements 10.1, 10.2**

### Property 12: Repository Completeness
*For any* generated repository, it must contain all required files: agent YAML, tool definitions, README, and license file.
**Validates: Requirements 8.1, 8.5**

### Property 13: Template Configuration Validity
*For any* selected agent template, the generated configuration must include appropriate mission statements and tool configurations for that template type.
**Validates: Requirements 7.2**

### Property 14: Data Format Support
*For any* uploaded dataset in CSV, JSON, or NDJSON format, the Ingest Manager must successfully parse and ingest the data.
**Validates: Requirements 9.1, 9.2, 9.5**

### Property 15: Error Message Clarity
*For any* component failure, the error message must include specific troubleshooting guidance, not generic error text.
**Validates: Requirements 1.4, 2.4, 9.4**

### Property 16: ES|QL Join Type Compatibility
*For any* LOOKUP JOIN tool, the join field types in both indices must be compatible (e.g., keyword-keyword, not keyword-text), or the tool registration must fail with a clear type mismatch error.
**Validates: Requirements 5.2**

### Property 17: Schema Detection Confidence
*For any* field in an uploaded dataset, if the confidence score for semantic_text detection is below 0.7, the system must default to keyword type for safety.
**Validates: Requirements 9.2**

### Property 18: Rollback Completeness
*For any* failed workflow, the rollback mechanism must remove all resources created during that workflow (tools, agents) while preserving pre-existing indices.
**Validates: Requirements 3.2**

### Property 19: Workflow Resource Tracking
*For any* workflow execution, all created resources must be tagged with the workflow_id to enable accurate rollback and orphan cleanup.
**Validates: Requirements 3.5**

## Error Handling

### Real-Time Workflow Monitoring

**UI Log Viewer Component**:
The UI must include a real-time log viewer that displays workflow execution details as they happen. This provides:

1. **Transparency**: Users see exactly what the system is doing
2. **Debugging**: Immediate visibility into failures
3. **Demo Impact**: Creates "wow factor" for hackathon judges
4. **Trust**: Users understand the automation process

**Log Viewer Features**:
```python
@dataclass
class LogEntry:
    timestamp: datetime
    phase: str
    level: str  # "info", "warning", "error", "success"
    message: str
    details: Optional[Dict]  # Additional context (API responses, etc.)
```

**UI Implementation** (using @elastic/eui):
- `EuiCodeBlock` for log display with syntax highlighting
- `EuiProgress` for phase completion visualization
- Auto-scroll to latest log entry
- Color coding: green (success), yellow (warning), red (error)
- Expandable log entries for detailed API responses

**Example Log Sequence**:
```
[14:23:01] INFO  | Phase 1: Infrastructure Setup - Starting
[14:23:02] INFO  | Creating index 'financial_news' with semantic_text mappings
[14:23:03] SUCCESS | Index created successfully
[14:23:03] INFO  | Registering ingest pipeline 'foundry-clean-pipeline'
[14:23:04] SUCCESS | Pipeline registered
[14:23:04] INFO  | Phase 1: Infrastructure Setup - Completed
[14:23:05] INFO  | Phase 2: Tool Registration - Starting
[14:23:06] INFO  | Registering ES|QL search tool 'search_financial_news'
[14:23:07] SUCCESS | Tool registered with ID: search_financial_news
[14:23:07] INFO  | Phase 2: Tool Registration - Completed
```

### Error Categories

1. **Connectivity Errors**
   - Elasticsearch unreachable
   - Kibana API unavailable
   - Network timeouts
   - **Handling**: Retry with exponential backoff (3 attempts), then fail with clear message

2. **Authentication Errors**
   - Invalid API key
   - Insufficient permissions
   - **Handling**: Fail immediately with permission requirements explanation

3. **Resource Conflicts**
   - Index already exists
   - Tool already registered
   - Agent ID collision
   - **Handling**: Check existence first, skip creation if exists, log as success

4. **Validation Errors**
   - Invalid ES|QL syntax
   - Malformed data format
   - Missing required fields
   - **Handling**: Validate before API calls, return descriptive error with examples

5. **Workflow Errors**
   - Phase execution failure
   - Dependency not met (e.g., tool not registered before agent creation)
   - **Handling**: Halt workflow, log failure point, optionally rollback

### Error Response Format

```python
@dataclass
class ErrorResponse:
    error_type: str  # "connectivity", "authentication", "validation", etc.
    message: str  # Human-readable error description
    troubleshooting: str  # Specific guidance for resolution
    phase: str  # Which workflow phase failed
    timestamp: datetime
```

### Rollback Strategy

When a workflow fails mid-execution:
1. **Identify completed phases**: Track which resources were created with workflow_id tagging
2. **Reverse order cleanup**: Delete agent → delete tools → delete index (if created by this workflow)
3. **Log rollback actions**: Record what was cleaned up for audit trail
4. **Preserve pre-existing data**: Never delete indices that existed before workflow started
5. **Orphan cleanup**: Offer to remove orphaned tools/agents from previous failed workflows

**Rollback Decision Matrix**:
- **Phase 1 fails (Infrastructure)**: No cleanup needed, no resources created
- **Phase 2 fails (Tool Registration)**: Delete created index and pipeline
- **Phase 3 fails (Agent Creation)**: Delete created tools and index
- **Phase 4 fails (Connectors)**: Agent is functional, only log connector failure

**User Notification**: After rollback, provide clear message about what was cleaned up and what was preserved.

## Testing Strategy

### Dual Testing Approach

This project requires both unit tests and property-based tests to ensure comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs
- Both are complementary and necessary for comprehensive coverage

### Unit Testing

**Focus Areas**:
- API connectivity and authentication
- Specific error conditions (404, 401, 500 responses)
- Edge cases (empty datasets, special characters in index names)
- Integration points between components

**Example Unit Tests**:
```python
def test_ingest_manager_creates_index():
    # Test that setup_infrastructure creates an index with correct mappings
    
def test_skill_generator_handles_existing_tool():
    # Test that registering an existing tool returns success without error
    
def test_agent_config_validates_mission_statement():
    # Test that mission statements are properly formatted
    
def test_workflow_stops_on_phase_failure():
    # Test that workflow halts when a phase fails
```

### Property-Based Testing

**Testing Library**: Use `hypothesis` for Python property-based testing

**Configuration**: Minimum 100 iterations per property test

**Property Test Examples**:

```python
from hypothesis import given, strategies as st

@given(st.text(min_size=1, max_size=50))
def test_property_infrastructure_idempotence(index_name):
    """
    Feature: elastic-agent-foundry, Property 1: Infrastructure Creation Idempotence
    For any index name, calling setup_infrastructure multiple times should result 
    in the same final state without errors.
    """
    manager = IngestManager()
    result1 = manager.setup_infrastructure(index_name)
    result2 = manager.setup_infrastructure(index_name)
    assert "ready" in result1.lower() or "exists" in result1.lower()
    assert "ready" in result2.lower() or "exists" in result2.lower()

@given(st.text(min_size=1, max_size=50))
def test_property_tool_registration_uniqueness(tool_id):
    """
    Feature: elastic-agent-foundry, Property 2: Tool Registration Uniqueness
    For any tool ID, registering a tool multiple times should either succeed or 
    return "tool already exists", never creating duplicates.
    """
    generator = SkillGenerator()
    result1 = generator.register_search_tool(tool_id)
    result2 = generator.register_search_tool(tool_id)
    assert "success" in result1.lower() or "exists" in result1.lower()
    assert "success" in result2.lower() or "exists" in result2.lower()

@given(st.lists(st.text(min_size=1), min_size=1, max_size=5))
def test_property_workflow_phase_ordering(phase_names):
    """
    Feature: elastic-agent-foundry, Property 3: Workflow Phase Ordering
    For any workflow, phases must execute in the correct order: 
    infrastructure → tools → agent.
    """
    orchestrator = WorkflowOrchestrator()
    execution_order = []
    
    def track_phase(name):
        execution_order.append(name)
        return True, "success"
    
    orchestrator.execute_phase("infrastructure", lambda: track_phase("infrastructure"))
    orchestrator.execute_phase("tools", lambda: track_phase("tools"))
    orchestrator.execute_phase("agent", lambda: track_phase("agent"))
    
    assert execution_order == ["infrastructure", "tools", "agent"]
```

### Integration Testing

**Scenarios**:
1. **End-to-End Agent Creation**: Upload dataset → create agent → test agent query
2. **Multi-Index Correlation**: Create two indices → register LOOKUP JOIN tool → verify cross-index queries
3. **Template Workflow**: Select template → verify correct mission and tools generated
4. **Failure Recovery**: Simulate Kibana failure mid-workflow → verify rollback

### Testing Checklist

- [ ] All unit tests pass
- [ ] All property tests pass (100+ iterations each)
- [ ] Integration tests cover end-to-end workflows
- [ ] Error handling tested for all failure modes
- [ ] API authentication tested with invalid keys
- [ ] Rollback mechanism tested
- [ ] UI components tested with Elastic EUI library

