import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  EuiFlexGroup,
  EuiFlexItem,
  EuiCard,
  EuiIcon,
  EuiButton,
  EuiSpacer,
  EuiTitle,
  EuiText,
  EuiForm,
  EuiFormRow,
  EuiFieldText,
  EuiPanel,
  EuiTextArea,
} from '@elastic/eui';
import { createWorkflow } from '../api/workflows';
import { foundryColors } from '../theme';

interface Template {
  id: string;
  name: string;
  description: string;
  icon: string;
  useCase: string;
}

const templates: Template[] = [
  {
    id: 'Analyzer',
    name: 'Data Analyzer',
    description: 'Analyzes data, identifies patterns, and provides actionable insights',
    icon: 'visLine',
    useCase: 'Perfect for discovering trends and insights in your data',
  },
  {
    id: 'Cleaner',
    name: 'Data Cleaner',
    description: 'Identifies data quality issues, inconsistencies, and anomalies',
    icon: 'broom',
    useCase: 'Ideal for data quality monitoring and validation',
  },
  {
    id: 'Summarizer',
    name: 'Content Summarizer',
    description: 'Creates concise, accurate summaries of complex information',
    icon: 'document',
    useCase: 'Great for summarizing articles, reports, and documentation',
  },
  {
    id: 'Compliance',
    name: 'Compliance Monitor',
    description: 'Identifies compliance issues, policy violations, and regulatory concerns',
    icon: 'shield',
    useCase: 'Essential for regulatory compliance and policy enforcement',
  },
];

const templateColors: Record<string, string> = {
  'Analyzer': foundryColors.primary,
  'Cleaner': foundryColors.success,
  'Summarizer': foundryColors.accent,
  'Compliance': foundryColors.warning,
};

const TemplateSelection: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { indexName } = location.state || {};
  
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [agentName, setAgentName] = useState('');
  const [domain, setDomain] = useState('');
  const [creating, setCreating] = useState(false);

  const handleTemplateSelect = (templateId: string) => {
    setSelectedTemplate(templateId);
    if (!agentName) {
      setAgentName(`${templateId} Agent`);
    }
  };

  const handleCreate = async () => {
    if (!selectedTemplate || !indexName) {
      return;
    }
    
    setCreating(true);
    
    try {
      const config = {
        index_name: indexName,
        template_type: selectedTemplate,
        domain: domain || indexName,
        agent_name: agentName,
      };
      
      const result = await createWorkflow(config);
      
      // Navigate to workflow progress
      navigate(`/workflow/${result.workflow_id}`);
      
    } catch (error) {
      console.error('Failed to create workflow:', error);
      setCreating(false);
    }
  };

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
            <h1 style={{ color: '#FFFFFF', margin: 0 }}>Choose Template</h1>
          </EuiTitle>
        </EuiFlexItem>
        <EuiFlexItem grow={false}>
          <EuiButton
            onClick={() => navigate('/')}
            size="s"
            color="text"
            style={{ background: 'rgba(255, 255, 255, 0.2)', color: '#FFFFFF', minWidth: 'auto' }}
          >
            ← Cancel
          </EuiButton>
        </EuiFlexItem>
      </EuiFlexGroup>

      {/* Compact Template Cards */}
      <EuiFlexGroup gutterSize="s" wrap>
        {templates.map((template) => {
          const color = templateColors[template.id];
          const isSelected = selectedTemplate === template.id;
          
          return (
            <EuiFlexItem key={template.id} style={{ minWidth: '200px', maxWidth: '240px' }}>
              <EuiCard
                layout="vertical"
                icon={<EuiIcon size="l" type={template.icon} style={{ color }} />}
                title={template.name}
                titleSize="xs"
                description={
                  <EuiText size="xs">
                    <p style={{ margin: 0 }}>{template.description}</p>
                  </EuiText>
                }
                selectable={{
                  onClick: () => handleTemplateSelect(template.id),
                  isSelected,
                }}
                paddingSize="s"
                style={{
                  border: isSelected ? `2px solid ${color}` : `1px solid ${foundryColors.lightShade}`,
                  background: isSelected ? `linear-gradient(135deg, rgba(${color === foundryColors.primary ? '0, 85, 255' : color === foundryColors.success ? '0, 191, 179' : color === foundryColors.accent ? '240, 78, 152' : '254, 197, 20'}, 0.1) 0%, rgba(255, 255, 255, 1) 100%)` : '#FFFFFF',
                  transition: 'all 0.2s ease',
                  cursor: 'pointer',
                }}
                onMouseEnter={(e) => {
                  if (!isSelected) {
                    e.currentTarget.style.borderColor = color;
                    e.currentTarget.style.transform = 'translateY(-2px)';
                    e.currentTarget.style.boxShadow = `0 4px 8px ${color}33`;
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isSelected) {
                    e.currentTarget.style.borderColor = foundryColors.lightShade;
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = 'none';
                  }
                }}
              />
            </EuiFlexItem>
          );
        })}
      </EuiFlexGroup>

      {selectedTemplate && (
        <>
          <EuiSpacer size="s" />
          
          {/* Compact Command Center */}
          <EuiPanel
            paddingSize="s"
            style={{
              border: `2px solid ${templateColors[selectedTemplate]}`,
              background: `linear-gradient(135deg, rgba(${templateColors[selectedTemplate] === foundryColors.primary ? '0, 85, 255' : templateColors[selectedTemplate] === foundryColors.success ? '0, 191, 179' : templateColors[selectedTemplate] === foundryColors.accent ? '240, 78, 152' : '254, 197, 20'}, 0.05) 0%, rgba(255, 255, 255, 1) 100%)`,
            }}
          >
            <EuiFlexGroup alignItems="center" gutterSize="xs">
              <EuiFlexItem grow={false}>
                <EuiIcon type="console" size="m" style={{ color: templateColors[selectedTemplate] }} />
              </EuiFlexItem>
              <EuiFlexItem>
                <EuiTitle size="xs">
                  <h3 style={{ margin: 0 }}>Configure Agent</h3>
                </EuiTitle>
              </EuiFlexItem>
            </EuiFlexGroup>

            <EuiSpacer size="s" />

            <EuiForm component="form">
              <EuiFormRow label="Agent Name">
                <EuiFieldText
                  value={agentName}
                  onChange={(e) => setAgentName(e.target.value)}
                  disabled={creating}
                  compressed
                  placeholder="e.g., Financial Insights Agent"
                />
              </EuiFormRow>

              <EuiFormRow label="Domain">
                <EuiFieldText
                  value={domain}
                  onChange={(e) => setDomain(e.target.value)}
                  placeholder={indexName || 'e.g., financial data'}
                  disabled={creating}
                  compressed
                />
              </EuiFormRow>

              <EuiFormRow label="Data Source">
                <EuiFieldText
                  value={indexName || ''}
                  disabled
                  compressed
                  icon="database"
                />
              </EuiFormRow>
            </EuiForm>

            <EuiSpacer size="s" />
            
            <EuiFlexGroup justifyContent="flexEnd" gutterSize="xs">
              <EuiFlexItem grow={false}>
                <EuiButton onClick={() => navigate('/')} disabled={creating} size="s">
                  Cancel
                </EuiButton>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiButton
                  fill
                  size="s"
                  iconType="play"
                  onClick={handleCreate}
                  disabled={!agentName || creating}
                  isLoading={creating}
                  style={{ background: templateColors[selectedTemplate] }}
                >
                  {creating ? 'Creating...' : 'Create Agent'}
                </EuiButton>
              </EuiFlexItem>
            </EuiFlexGroup>
          </EuiPanel>
        </>
      )}
    </div>
  );
};

export default TemplateSelection;
