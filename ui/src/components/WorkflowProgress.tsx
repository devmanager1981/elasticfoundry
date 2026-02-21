import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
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
} from '@elastic/eui';
import { getWorkflowStatus } from '../api/workflows';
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
  const [workflow, setWorkflow] = useState<WorkflowStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!workflowId) return;
    
    // Poll for workflow status
    const interval = setInterval(async () => {
      try {
        const status = await getWorkflowStatus(workflowId);
        setWorkflow(status);
        setLoading(false);
        
        // Stop polling if workflow is complete or failed
        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(interval);
        }
      } catch (error) {
        console.error('Failed to fetch workflow status:', error);
        setLoading(false);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(interval);
  }, [workflowId]);

  if (loading) {
    return (
      <EuiEmptyPrompt
        icon={<EuiLoadingSpinner size="xl" />}
        title={<h2>Initializing Agent Foundry</h2>}
        body={
          <EuiText color="subdued">
            <p>Connecting to Elasticsearch and Kibana...</p>
          </EuiText>
        }
      />
    );
  }

  if (!workflow) {
    return (
      <EuiEmptyPrompt
        color="danger"
        iconType="alert"
        title={<h2>Workflow Not Found</h2>}
        body={
          <EuiText>
            <p>Could not find workflow with ID: {workflowId}</p>
          </EuiText>
        }
        actions={
          <EuiButton fill onClick={() => navigate('/')}>
            Return to Dashboard
          </EuiButton>
        }
      />
    );
  }

  // Calculate progress percentage
  const completedPhases = workflow.phases.filter(p => p.status === 'completed').length;
  const totalPhases = workflow.phases.length;
  const progressPercent = totalPhases > 0 ? (completedPhases / totalPhases) * 100 : 0;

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
                  <EuiButton
                    size="s"
                    fill
                    iconType="popout"
                    href={workflow.endpoint_url}
                    target="_blank"
                    style={{ background: foundryColors.primary }}
                  >
                    Open in Kibana
                  </EuiButton>
                </EuiFlexItem>
              )}
            </EuiFlexGroup>
          </EuiPanel>
          <EuiSpacer size="s" />
        </>
      )}

      {/* Horizontal Phase Cards */}
      <EuiFlexGroup gutterSize="xs" wrap={false} style={{ overflowX: 'auto' }}>
        {workflow.phases.map((phase, idx) => {
          const phaseColor = 
            phase.status === 'completed' ? foundryColors.success :
            phase.status === 'in_progress' ? foundryColors.accent :
            phase.status === 'failed' ? foundryColors.danger :
            foundryColors.subdued;
          
          return (
            <EuiFlexItem key={idx} style={{ minWidth: '180px', maxWidth: '220px' }}>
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
                }}
              >
                <EuiFlexGroup direction="column" gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon
                      type={
                        phase.status === 'completed' ? 'checkInCircleFilled' :
                        phase.status === 'in_progress' ? 'clock' :
                        phase.status === 'failed' ? 'crossInACircleFilled' :
                        'dot'
                      }
                      size="l"
                      color={phaseColor}
                    />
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
                </EuiFlexGroup>
              </EuiPanel>
            </EuiFlexItem>
          );
        })}
      </EuiFlexGroup>

      <EuiSpacer size="s" />

      {/* ES|QL Code Preview - Compact */}
      <EuiPanel paddingSize="s" style={{ background: '#1D1E24' }}>
        <EuiFlexGroup alignItems="center" gutterSize="xs">
          <EuiFlexItem grow={false}>
            <EuiIcon type="console" size="m" style={{ color: foundryColors.accent }} />
          </EuiFlexItem>
          <EuiFlexItem>
            <EuiTitle size="xs">
              <h3 style={{ color: '#FFFFFF', margin: 0 }}>ES|QL Execution Log</h3>
            </EuiTitle>
          </EuiFlexItem>
          <EuiFlexItem grow={false}>
            <EuiHealth color="success" style={{ color: '#FFFFFF' }}>
              Live
            </EuiHealth>
          </EuiFlexItem>
        </EuiFlexGroup>
        <EuiSpacer size="xs" />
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
      </EuiPanel>
    </div>
  );
};

export default WorkflowProgress;
