import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import {
  EuiCodeBlock,
  EuiSpacer,
  EuiTitle,
  EuiText,
  EuiCallOut,
  EuiButton,
  EuiFlexGroup,
  EuiFlexItem,
  EuiLoadingSpinner,
  EuiBadge,
  EuiPanel,
  EuiProgress,
  EuiHealth,
  EuiIcon,
  EuiEmptyPrompt,
  EuiAccordion,
  EuiButtonIcon,
} from '@elastic/eui';
import { getWorkflowStatus, createWorkflow } from '../api/workflows';
import { foundryColors } from '../theme';

interface Phase {
  name: string;
  status: string;
  message: string;
  timestamp: string;
  logs: string[];
}

interface WorkflowStatus {
  workflow_id: string;
  status: string;
  agent_id?: string;
  endpoint_url?: string;
  errors: string[];
  phases: Phase[];
}

const WorkflowProgress: React.FC = () => {
  const { workflowId } = useParams<{ workflowId: string }>();
  const navigate = useNavigate();
  const location = useLocation();
  const [workflow, setWorkflow] = useState<WorkflowStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [actualWorkflowId, setActualWorkflowId] = useState<string | null>(null);
  const [creatingWorkflow, setCreatingWorkflow] = useState(false);
  const [config, setConfig] = useState<any>(null);
  const [apiLogs, setApiLogs] = useState<string[]>([]);

  const addApiLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setApiLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  };

  useEffect(() => {
    // If workflowId is 'new', create the workflow first
    if (workflowId === 'new') {
      const workflowConfig = (location.state as any)?.config;
      if (!workflowConfig) {
        navigate('/');
        return;
      }
      
      setConfig(workflowConfig);
      setCreatingWorkflow(true);
      
      addApiLog('🚀 Initiating workflow creation...');
      addApiLog(`📊 Index: ${workflowConfig.index_name}`);
      addApiLog(`🎯 Template: ${workflowConfig.template_type}`);
      addApiLog(`📡 Sending POST request to /api/workflows`);
      
      // Create workflow immediately
      createWorkflow(workflowConfig)
        .then(result => {
          addApiLog(`✅ Workflow created successfully`);
          addApiLog(`🆔 Workflow ID: ${result.workflow_id}`);
          addApiLog(`🔄 Starting status polling...`);
          console.log('Workflow created:', result.workflow_id);
          setActualWorkflowId(result.workflow_id);
          setCreatingWorkflow(false);
          setLoading(false);
        })
        .catch(error => {
          addApiLog(`❌ Failed to create workflow: ${error.message}`);
          console.error('Failed to create workflow:', error);
          setCreatingWorkflow(false);
          setLoading(false);
        });
      
      return;
    }
    
    setActualWorkflowId(workflowId || null);
    setLoading(false);
  }, [workflowId, location, navigate]);

  useEffect(() => {
    if (!actualWorkflowId || creatingWorkflow) return;
    
    // Fetch immediately first
    addApiLog(`📡 Fetching workflow status: GET /api/workflows/${actualWorkflowId}`);
    getWorkflowStatus(actualWorkflowId)
      .then(status => {
        addApiLog(`✅ Status received: ${status.status}`);
        setWorkflow(status);
      })
      .catch(error => {
        addApiLog(`❌ Failed to fetch status: ${error.message}`);
        console.error('Failed to fetch workflow status:', error);
      });
    
    // Then poll for workflow status
    const interval = setInterval(async () => {
      try {
        const status = await getWorkflowStatus(actualWorkflowId);
        setWorkflow(status);
        
        // Stop polling if workflow is complete or failed
        if (status.status === 'completed' || status.status === 'failed') {
          addApiLog(`🏁 Workflow ${status.status}`);
          clearInterval(interval);
        }
      } catch (error) {
        console.error('Failed to fetch workflow status:', error);
      }
    }, 1000); // Poll every 1 second for more responsive updates

    return () => clearInterval(interval);
  }, [actualWorkflowId, creatingWorkflow]);

  if (loading || creatingWorkflow) {
    return (
      <EuiEmptyPrompt
        icon={<EuiLoadingSpinner size="xl" />}
        title={<h2>{creatingWorkflow ? 'Creating Agent Workflow...' : 'Initializing Agent Foundry'}</h2>}
        body={
          <EuiText color="subdued">
            <p>{creatingWorkflow ? 'Setting up your agent pipeline...' : 'Connecting to Elasticsearch and Kibana...'}</p>
          </EuiText>
        }
      />
    );
  }

  if (!workflow) {
    return (
      <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '8px' }}>
        <EuiPanel paddingSize="m">
          <EuiFlexGroup direction="column" alignItems="center" gutterSize="m">
            <EuiFlexItem>
              <EuiLoadingSpinner size="xl" />
            </EuiFlexItem>
            <EuiFlexItem>
              <EuiTitle size="m">
                <h2>Starting Workflow...</h2>
              </EuiTitle>
            </EuiFlexItem>
            <EuiFlexItem>
              <EuiText color="subdued" textAlign="center">
                <p>Initializing agent creation pipeline</p>
              </EuiText>
            </EuiFlexItem>
          </EuiFlexGroup>
        </EuiPanel>
      </div>
    );
  }

  // Calculate progress percentage
  const completedPhases = workflow.phases.filter(p => p.status === 'completed').length;
  const totalPhases = workflow.phases.length;
  const progressPercent = totalPhases > 0 ? (completedPhases / totalPhases) * 100 : 0;
  
  // Find current phase index (first non-completed phase)
  const currentPhaseIndex = workflow.phases.findIndex(p => p.status !== 'completed');
  const visiblePhaseCount = currentPhaseIndex === -1 ? totalPhases : currentPhaseIndex + 1;
  
  // Only show completed phases + current phase (hide future phases)
  const visiblePhases = workflow.phases.slice(0, visiblePhaseCount);
  
  // Extract ES|QL query from Tool Registration phase logs
  const toolRegistrationPhase = workflow.phases.find(p => p.name === 'Tool Registration');
  let esqlQuery = '';
  if (toolRegistrationPhase && toolRegistrationPhase.logs) {
    const logs = toolRegistrationPhase.logs.join('\n');
    const startMarker = '===ESQL_START===';
    const endMarker = '===ESQL_END===';
    const startIndex = logs.indexOf(startMarker);
    const endIndex = logs.indexOf(endMarker);
    
    if (startIndex !== -1 && endIndex !== -1) {
      esqlQuery = logs.substring(startIndex + startMarker.length, endIndex).trim();
    }
  }
  
  // Extract phase details for display
  const getPhaseDetails = (phase: Phase): string => {
    if (phase.name === 'Infrastructure Setup') {
      // Extract field count from logs
      const fieldMatch = phase.logs.join('\n').match(/(\d+) fields detected/);
      if (fieldMatch) return `${fieldMatch[1]} fields detected`;
    } else if (phase.name === 'Tool Registration') {
      // Show ES|QL indicator
      if (esqlQuery) return 'ES|QL query generated';
    } else if (phase.name === 'Agent Creation') {
      // Extract tool count from logs
      const toolMatch = phase.logs.join('\n').match(/created with (\d+) tools/);
      if (toolMatch) return `${toolMatch[1]} tools configured`;
    }
    return '';
  };

  const getStepStatus = (phaseStatus: string): 'complete' | 'loading' | 'danger' | 'incomplete' => {
    switch (phaseStatus) {
      case 'completed':
        return 'complete';
      case 'in_progress':
        return 'loading';
      case 'failed':
        return 'danger';
      default:
        return 'incomplete';
    }
  };

  const allLogs = workflow.phases.flatMap(p => p.logs).join('\n');

  return (
    <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '8px' }}>
      {/* Compact Header */}
      <EuiFlexGroup gutterSize="s" alignItems="center" style={{ 
        background: `linear-gradient(135deg, ${foundryColors.primary} 0%, ${foundryColors.accent} 100%)`,
        padding: '12px 16px',
        borderRadius: '6px',
        marginBottom: '12px'
      }}>
        <EuiFlexItem>
          <EuiTitle size="s">
            <h1 style={{ color: '#FFFFFF', margin: 0 }}>🔧 Agent Foundry</h1>
          </EuiTitle>
        </EuiFlexItem>
        <EuiFlexItem grow={false}>
          <EuiFlexGroup gutterSize="xs" alignItems="center">
            <EuiFlexItem grow={false}>
              <EuiBadge color="hollow" style={{ background: 'rgba(255,255,255,0.2)', color: '#FFF' }}>
                {completedPhases}/{totalPhases} Phases
              </EuiBadge>
            </EuiFlexItem>
            <EuiFlexItem grow={false}>
              <EuiBadge color="hollow" style={{ background: 'rgba(255,255,255,0.2)', color: '#FFF' }}>
                {Math.round(progressPercent)}%
              </EuiBadge>
            </EuiFlexItem>
            <EuiFlexItem grow={false}>
              <EuiButton
                onClick={() => navigate('/')}
                size="s"
                color="text"
                style={{ background: 'rgba(255, 255, 255, 0.2)', color: '#FFFFFF', minWidth: 'auto' }}
              >
                ← Back
              </EuiButton>
            </EuiFlexItem>
          </EuiFlexGroup>
        </EuiFlexItem>
      </EuiFlexGroup>

      {/* Configuration Summary */}
      {config && (
        <>
          <EuiPanel paddingSize="s" style={{ background: '#F7F8FC', border: '1px solid #D3DAE6' }}>
            <EuiFlexGroup gutterSize="s" alignItems="center">
              <EuiFlexItem grow={false}>
                <EuiIcon type="gear" size="m" color={foundryColors.primary} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiTitle size="xxs">
                  <h4 style={{ margin: 0 }}>Configuration</h4>
                </EuiTitle>
              </EuiFlexItem>
            </EuiFlexGroup>
            <EuiSpacer size="xs" />
            <EuiFlexGroup gutterSize="s" wrap>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="database" size="s" />
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiText size="xs">
                      <strong>Index:</strong> {config.index_name}
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="beaker" size="s" />
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiText size="xs">
                      <strong>Template:</strong> {config.template_type}
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="tag" size="s" />
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiText size="xs">
                      <strong>Agent:</strong> {config.agent_name}
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="globe" size="s" />
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiText size="xs">
                      <strong>Domain:</strong> {config.domain}
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiPanel>
          <EuiSpacer size="s" />
        </>
      )}

      {/* Compact Progress Bar */}
      <EuiProgress
        value={progressPercent}
        max={100}
        color="accent"
        size="s"
        style={{ marginBottom: '12px' }}
      />

      {/* Error Display */}
      {workflow.errors.length > 0 && (
        <>
          <EuiCallOut title="Errors" color="danger" iconType="alert" size="s">
            <ul style={{ margin: 0, paddingLeft: '20px', fontSize: '12px' }}>
              {workflow.errors.map((error, idx) => (
                <li key={idx}>{error}</li>
              ))}
            </ul>
          </EuiCallOut>
          <EuiSpacer size="s" />
        </>
      )}

      {/* Success Banner */}
      {workflow.status === 'completed' && workflow.agent_id && (
        <>
          <EuiPanel
            paddingSize="s"
            style={{
              background: `linear-gradient(135deg, rgba(0, 191, 179, 0.15) 0%, rgba(0, 85, 255, 0.15) 100%)`,
              border: `2px solid ${foundryColors.success}`,
            }}
          >
            <EuiFlexGroup gutterSize="s" alignItems="center">
              <EuiFlexItem grow={false}>
                <EuiIcon type="checkInCircleFilled" size="l" color={foundryColors.success} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiText size="s">
                  <strong>Agent Created:</strong> {workflow.agent_id}
                </EuiText>
              </EuiFlexItem>
              {workflow.endpoint_url && (
                <EuiFlexItem grow={false}>
                  {/* Priority 4: Enhanced Kibana button */}
                  <EuiButton
                    size="m"
                    fill
                    iconType="popout"
                    href={workflow.endpoint_url}
                    target="_blank"
                    style={{ 
                      background: foundryColors.primary,
                      fontWeight: 600,
                      boxShadow: '0 4px 12px rgba(0, 85, 255, 0.3)'
                    }}
                  >
                    🚀 Open in Kibana
                  </EuiButton>
                </EuiFlexItem>
              )}
            </EuiFlexGroup>
          </EuiPanel>
          <EuiSpacer size="s" />
        </>
      )}

      {/* Priority 2: ES|QL Query Hero Panel - Collapsible */}
      {esqlQuery && toolRegistrationPhase && (
        <>
          <EuiAccordion
            id="esql-hero-accordion"
            initialIsOpen={true}
            buttonContent={
              <EuiFlexGroup alignItems="center" gutterSize="s">
                <EuiFlexItem grow={false}>
                  <EuiIcon type="console" size="l" style={{ color: foundryColors.accent }} />
                </EuiFlexItem>
                <EuiFlexItem>
                  <EuiTitle size="xs">
                    <h3 style={{ margin: 0 }}>⚡ Generated ES|QL Query</h3>
                  </EuiTitle>
                </EuiFlexItem>
                <EuiFlexItem grow={false}>
                  <EuiBadge 
                    color="hollow" 
                    style={{ 
                      background: foundryColors.accent, 
                      color: '#FFF',
                      fontSize: '11px',
                      fontWeight: 600
                    }}
                  >
                    ES|QL
                  </EuiBadge>
                </EuiFlexItem>
              </EuiFlexGroup>
            }
            paddingSize="m"
            style={{
              background: 'linear-gradient(135deg, #1a1d24 0%, #2d3139 100%)',
              border: `3px solid ${foundryColors.accent}`,
              boxShadow: `0 8px 24px ${foundryColors.accent}40`,
              borderRadius: '6px'
            }}
          >
            <div style={{ padding: '12px' }}>
              <EuiText size="xs" style={{ color: 'rgba(255, 255, 255, 0.7)', marginBottom: '12px' }}>
                Production-grade query with aggregations, filtering, and intelligent field selection
              </EuiText>
              <EuiCodeBlock
                language="esql"
                fontSize="m"
                paddingSize="m"
                isCopyable
                transparentBackground
                style={{ 
                  background: '#000000', 
                  color: '#00BFB3',
                  border: '1px solid rgba(240, 78, 152, 0.3)',
                  fontFamily: 'Monaco, Consolas, monospace',
                  lineHeight: '1.6'
                }}
              >
                {esqlQuery}
              </EuiCodeBlock>
              <EuiSpacer size="s" />
              <EuiFlexGroup gutterSize="xs" wrap>
                <EuiFlexItem grow={false}>
                  <EuiBadge color="hollow" iconType="check" style={{ background: 'rgba(0, 191, 179, 0.2)', color: '#00BFB3' }}>
                    Aggregations
                  </EuiBadge>
                </EuiFlexItem>
                <EuiFlexItem grow={false}>
                  <EuiBadge color="hollow" iconType="check" style={{ background: 'rgba(0, 191, 179, 0.2)', color: '#00BFB3' }}>
                    Date Filtering
                  </EuiBadge>
                </EuiFlexItem>
                <EuiFlexItem grow={false}>
                  <EuiBadge color="hollow" iconType="check" style={{ background: 'rgba(0, 191, 179, 0.2)', color: '#00BFB3' }}>
                    Smart Field Selection
                  </EuiBadge>
                </EuiFlexItem>
              </EuiFlexGroup>
            </div>
          </EuiAccordion>
          <EuiSpacer size="s" />
        </>
      )}

      {/* Horizontal Phase Cards - Sequential Reveal */}
      <EuiFlexGroup gutterSize="xs" wrap={false} style={{ overflowX: 'auto' }}>
        {visiblePhases.map((phase, idx) => {
          const phaseColor = 
            phase.status === 'completed' ? foundryColors.success :
            phase.status === 'in_progress' ? foundryColors.accent :
            phase.status === 'failed' ? foundryColors.danger :
            foundryColors.subdued;
          
          const isCurrentPhase = phase.status === 'in_progress';
          
          return (
            <EuiFlexItem 
              key={idx} 
              style={{ 
                minWidth: '180px', 
                maxWidth: '220px',
                animation: 'fadeInSlide 0.5s ease-out',
              }}
            >
              <EuiPanel
                paddingSize="s"
                style={{
                  border: `2px solid ${phaseColor}`,
                  background: phase.status === 'completed' 
                    ? `linear-gradient(135deg, rgba(0, 191, 179, 0.1) 0%, rgba(255, 255, 255, 1) 100%)`
                    : phase.status === 'in_progress'
                    ? `linear-gradient(135deg, rgba(240, 78, 152, 0.1) 0%, rgba(255, 255, 255, 1) 100%)`
                    : '#FFFFFF',
                  height: '100%',
                  boxShadow: isCurrentPhase ? `0 0 20px ${phaseColor}` : 'none',
                  transition: 'all 0.3s ease',
                }}
              >
                <EuiFlexGroup direction="column" gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    {isCurrentPhase ? (
                      <EuiLoadingSpinner size="l" style={{ color: phaseColor }} />
                    ) : (
                      <EuiIcon
                        type={
                          phase.status === 'completed' ? 'checkInCircleFilled' :
                          phase.status === 'failed' ? 'crossInACircleFilled' :
                          'dot'
                        }
                        size="l"
                        color={phaseColor}
                      />
                    )}
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiTitle size="xxs">
                      <h4 style={{ margin: 0, textAlign: 'center' }}>{phase.name}</h4>
                    </EuiTitle>
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiHealth
                      color={
                        phase.status === 'completed' ? 'success' :
                        phase.status === 'in_progress' ? 'warning' :
                        phase.status === 'failed' ? 'danger' :
                        'subdued'
                      }
                      style={{ fontSize: '11px' }}
                    >
                      {phase.status === 'in_progress' ? 'Live' : phase.status}
                    </EuiHealth>
                  </EuiFlexItem>
                  <EuiFlexItem grow={false}>
                    <EuiText size="xs" color="subdued" textAlign="center">
                      {phase.message}
                    </EuiText>
                  </EuiFlexItem>
                  {/* Priority 3: Show phase details */}
                  {getPhaseDetails(phase) && (
                    <EuiFlexItem grow={false}>
                      <EuiBadge color="hollow" style={{ fontSize: '10px' }}>
                        {getPhaseDetails(phase)}
                      </EuiBadge>
                    </EuiFlexItem>
                  )}
                </EuiFlexGroup>
              </EuiPanel>
            </EuiFlexItem>
          );
        })}
      </EuiFlexGroup>

      {/* Add CSS animation */}
      <style>{`
        @keyframes fadeInSlide {
          from {
            opacity: 0;
            transform: translateX(-20px);
          }
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }
      `}</style>

      <EuiSpacer size="s" />

      {/* API Activity Log - Collapsible */}
      {apiLogs.length > 0 && (
        <>
          <EuiAccordion
            id="api-logs-accordion"
            initialIsOpen={false}
            buttonContent={
              <EuiFlexGroup alignItems="center" gutterSize="xs">
                <EuiFlexItem grow={false}>
                  <EuiIcon type="bolt" size="m" style={{ color: '#FEC514' }} />
                </EuiFlexItem>
                <EuiFlexItem>
                  <EuiTitle size="xs">
                    <h3 style={{ margin: 0 }}>API Activity Log</h3>
                  </EuiTitle>
                </EuiFlexItem>
                <EuiFlexItem grow={false}>
                  <EuiHealth color="success" style={{ fontSize: '11px' }}>
                    Live
                  </EuiHealth>
                </EuiFlexItem>
              </EuiFlexGroup>
            }
            paddingSize="s"
            style={{
              background: '#FFF9E8',
              border: '1px solid #FEC514',
              borderRadius: '6px'
            }}
          >
            <div style={{ 
              background: '#FFFFFF', 
              padding: '8px', 
              borderRadius: '4px',
              maxHeight: '120px',
              overflowY: 'auto',
              fontFamily: 'monospace',
              fontSize: '11px',
              border: '1px solid #D3DAE6',
              margin: '8px'
            }}>
              {apiLogs.map((log, idx) => (
                <div key={idx} style={{ marginBottom: '2px', color: '#343741' }}>
                  {log}
                </div>
              ))}
            </div>
          </EuiAccordion>
          <EuiSpacer size="s" />
        </>
      )}

      {/* ES|QL Execution Log - Collapsible */}
      <EuiAccordion
        id="esql-logs-accordion"
        initialIsOpen={false}
        buttonContent={
          <EuiFlexGroup alignItems="center" gutterSize="xs">
            <EuiFlexItem grow={false}>
              <EuiIcon type="console" size="m" style={{ color: foundryColors.accent }} />
            </EuiFlexItem>
            <EuiFlexItem>
              <EuiTitle size="xs">
                <h3 style={{ margin: 0 }}>ES|QL Execution Log</h3>
              </EuiTitle>
            </EuiFlexItem>
            <EuiFlexItem grow={false}>
              <EuiHealth color="success">
                Live
              </EuiHealth>
            </EuiFlexItem>
          </EuiFlexGroup>
        }
        paddingSize="s"
        style={{
          background: '#1D1E24',
          borderRadius: '6px'
        }}
      >
        <div style={{ padding: '8px' }}>
          <EuiCodeBlock
            language="esql"
            fontSize="s"
            paddingSize="s"
            isCopyable
            overflowHeight={200}
            transparentBackground
            style={{ background: '#000000', color: '#00BFB3' }}
          >
            {allLogs || '// Waiting for workflow...\n// ES|QL queries will appear here'}
          </EuiCodeBlock>
        </div>
      </EuiAccordion>
    </div>
  );
};

export default WorkflowProgress;
