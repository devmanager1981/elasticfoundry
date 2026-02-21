import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  EuiFlexGroup,
  EuiFlexItem,
  EuiCard,
  EuiIcon,
  EuiBasicTable,
  EuiButton,
  EuiSpacer,
  EuiTitle,
  EuiText,
  EuiBadge,
  EuiPanel,
  EuiStat,
  EuiEmptyPrompt,
} from '@elastic/eui';
import { getAgents } from '../api/agents';
import { foundryColors } from '../theme';

interface Agent {
  id: string;
  name: string;
  template: string;
  status: string;
  created: string;
  endpoint_url?: string;
}

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadAgents();
  }, [location]); // Reload agents whenever location changes

  const loadAgents = async () => {
    setLoading(true);
    try {
      const data = await getAgents();
      setAgents(data);
    } catch (error) {
      console.error('Failed to load agents:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    {
      field: 'name' as keyof Agent,
      name: 'Agent Name',
      sortable: true,
      width: '30%',
    },
    {
      field: 'template' as keyof Agent,
      name: 'Template',
      width: '20%',
      render: (template: string) => <EuiBadge color="primary">{template}</EuiBadge>,
    },
    {
      field: 'status' as keyof Agent,
      name: 'Status',
      width: '15%',
      render: (status: string) => (
        <EuiBadge color={status === 'active' ? 'success' : 'default'}>
          {status}
        </EuiBadge>
      ),
    },
    {
      field: 'created' as keyof Agent,
      name: 'Created',
      sortable: true,
      width: '20%',
    },
    {
      field: 'id' as keyof Agent,
      name: 'Actions',
      width: '15%',
      render: (id: string, agent: Agent) => (
        <EuiButton
          size="s"
          iconType="popout"
          onClick={() => {
            // Use endpoint_url if available, otherwise construct from Kibana URL
            const url = agent.endpoint_url || 
              `${process.env.REACT_APP_KIBANA_URL || 'http://localhost:5601'}/app/management/insightsAndAlerting/agentBuilder/${id}`;
            window.open(url, '_blank');
          }}
        >
          Open
        </EuiButton>
      ),
    },
  ];

  return (
    <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '8px' }}>
      {/* Hero Section */}
      <EuiPanel
        paddingSize="l"
        style={{
          background: `linear-gradient(135deg, rgba(0, 85, 255, 0.05) 0%, rgba(240, 78, 152, 0.05) 100%)`,
          border: `2px solid ${foundryColors.primary}`,
          marginBottom: '16px',
        }}
      >
        <EuiFlexGroup direction="column" alignItems="center" gutterSize="s">
          <EuiFlexItem>
            <EuiTitle size="m">
              <h2 style={{ textAlign: 'center', margin: 0, color: foundryColors.primary }}>
                Transform Your Data into AI Agents in 60 Seconds
              </h2>
            </EuiTitle>
          </EuiFlexItem>
          <EuiFlexItem>
            <EuiText size="s" textAlign="center" color="subdued">
              Upload your data • Choose a template • Get an intelligent agent
            </EuiText>
          </EuiFlexItem>
          <EuiFlexItem>
            <EuiFlexGroup gutterSize="l" justifyContent="center" wrap>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="check" color={foundryColors.success} />
                  </EuiFlexItem>
                  <EuiFlexItem>
                    <EuiText size="xs">
                      <strong>Finance:</strong> Fraud Detection, Market Intelligence
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="check" color={foundryColors.success} />
                  </EuiFlexItem>
                  <EuiFlexItem>
                    <EuiText size="xs">
                      <strong>Healthcare:</strong> Diagnostic Assistant, Clinical Monitor
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiFlexGroup gutterSize="xs" alignItems="center">
                  <EuiFlexItem grow={false}>
                    <EuiIcon type="check" color={foundryColors.success} />
                  </EuiFlexItem>
                  <EuiFlexItem>
                    <EuiText size="xs">
                      <strong>General:</strong> Data Analysis, Quality Checks, Summaries
                    </EuiText>
                  </EuiFlexItem>
                </EuiFlexGroup>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiFlexItem>
          <EuiFlexItem>
            <EuiButton
              fill
              size="m"
              iconType="plusInCircle"
              onClick={() => navigate('/create')}
              style={{ background: foundryColors.primary }}
            >
              🚀 Create Your First Agent
            </EuiButton>
          </EuiFlexItem>
        </EuiFlexGroup>
      </EuiPanel>

      {/* Compact Stats Row */}
      <EuiFlexGroup gutterSize="xs">
        <EuiFlexItem>
          <EuiPanel paddingSize="xs">
            <EuiStat
              title={agents.length.toString()}
              description="Agents"
              titleColor={foundryColors.primary}
              textAlign="center"
              titleSize="xs"
            />
          </EuiPanel>
        </EuiFlexItem>
        <EuiFlexItem>
          <EuiPanel paddingSize="xs">
            <EuiStat
              title="ES|QL"
              description="Engine"
              titleColor={foundryColors.success}
              textAlign="center"
              titleSize="xs"
            />
          </EuiPanel>
        </EuiFlexItem>
        <EuiFlexItem>
          <EuiPanel paddingSize="xs">
            <EuiStat
              title="Ready"
              description="Status"
              titleColor={foundryColors.accent}
              textAlign="center"
              titleSize="xs"
            />
          </EuiPanel>
        </EuiFlexItem>
      </EuiFlexGroup>

      <EuiSpacer size="s" />

      {/* Feature Highlights - Non-clickable informational cards */}
      <EuiFlexGroup gutterSize="xs">
        <EuiFlexItem>
          <EuiPanel paddingSize="s" style={{ border: `1px solid ${foundryColors.lightShade}`, textAlign: 'center' }}>
            <EuiFlexGroup direction="column" alignItems="center" gutterSize="xs">
              <EuiFlexItem>
                <EuiIcon size="l" type="grid" style={{ color: foundryColors.primary }} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiTitle size="xs">
                  <h4 style={{ margin: 0, color: foundryColors.primary }}>10 Templates</h4>
                </EuiTitle>
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiText size="xs" color="subdued">
                  Finance, Healthcare, General
                </EuiText>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiPanel>
        </EuiFlexItem>
        
        <EuiFlexItem>
          <EuiPanel paddingSize="s" style={{ border: `1px solid ${foundryColors.lightShade}`, textAlign: 'center' }}>
            <EuiFlexGroup direction="column" alignItems="center" gutterSize="xs">
              <EuiFlexItem>
                <EuiIcon size="l" type="clock" style={{ color: foundryColors.accent }} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiTitle size="xs">
                  <h4 style={{ margin: 0, color: foundryColors.accent }}>60 Seconds</h4>
                </EuiTitle>
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiText size="xs" color="subdued">
                  Upload to Agent
                </EuiText>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiPanel>
        </EuiFlexItem>
        
        <EuiFlexItem>
          <EuiPanel paddingSize="s" style={{ border: `1px solid ${foundryColors.lightShade}`, textAlign: 'center' }}>
            <EuiFlexGroup direction="column" alignItems="center" gutterSize="xs">
              <EuiFlexItem>
                <EuiIcon size="l" type="search" style={{ color: foundryColors.success }} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiTitle size="xs">
                  <h4 style={{ margin: 0, color: foundryColors.success }}>ES|QL Powered</h4>
                </EuiTitle>
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiText size="xs" color="subdued">
                  Production Queries
                </EuiText>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiPanel>
        </EuiFlexItem>
      </EuiFlexGroup>

      <EuiSpacer size="s" />

      {/* Compact Agents Table */}
      <EuiPanel paddingSize="xs">
        <EuiFlexGroup justifyContent="spaceBetween" alignItems="center" gutterSize="xs" style={{ padding: '4px 8px' }}>
          <EuiFlexItem grow={false}>
            <EuiTitle size="xxs">
              <h3 style={{ margin: 0 }}>Your Agents</h3>
            </EuiTitle>
          </EuiFlexItem>
        </EuiFlexGroup>

        <EuiSpacer size="xs" />

        {agents.length === 0 && !loading ? (
          <EuiText color="subdued" size="xs" textAlign="center" style={{ padding: '8px' }}>
            <p>No agents yet. Upload a dataset to get started.</p>
          </EuiText>
        ) : (
          <EuiBasicTable
            items={agents}
            columns={columns}
            loading={loading}
            compressed
          />
        )}
      </EuiPanel>
    </div>
  );
};

export default Dashboard;
