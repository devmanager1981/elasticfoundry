import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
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
  EuiFilePicker,
  EuiBasicTable,
  EuiCallOut,
  EuiProgress,
  EuiBadge,
  EuiSteps,
} from '@elastic/eui';
import { uploadDataset, detectSchema } from '../api/datasets';
import { createWorkflow } from '../api/workflows';
import { foundryColors } from '../theme';

interface Template {
  id: string;
  name: string;
  description: string;
  icon: string;
  useCase: string;
  industry: string;
}

const templates: Template[] = [
  // FINANCE INDUSTRY
  {
    id: 'FraudDetection',
    name: 'Fraud Detection',
    description: 'Identifies suspicious transactions and fraudulent patterns',
    icon: 'securitySignal',
    useCase: 'From CSV to Fraud Detection Agent in 60 seconds',
    industry: 'finance',
  },
  {
    id: 'MarketIntelligence',
    name: 'Market Intelligence',
    description: 'Analyzes market trends, sentiment, and price movements',
    icon: 'visLine',
    useCase: 'Transform market data into actionable insights',
    industry: 'finance',
  },
  {
    id: 'ComplianceMonitor',
    name: 'Compliance Monitor',
    description: 'Monitors regulatory compliance and policy adherence',
    icon: 'shield',
    useCase: 'Automated AML/KYC compliance checking',
    industry: 'finance',
  },
  // HEALTHCARE INDUSTRY
  {
    id: 'DiagnosticAssistant',
    name: 'Diagnostic Assistant',
    description: 'Analyzes patient symptoms and suggests potential diagnoses',
    icon: 'heart',
    useCase: 'From JSON medical records to Diagnostic Assistant',
    industry: 'healthcare',
  },
  {
    id: 'ClinicalTrialMonitor',
    name: 'Clinical Trial Monitor',
    description: 'Tracks trial outcomes, adverse events, and safety signals',
    icon: 'beaker',
    useCase: 'Monitor clinical trial data for safety and efficacy',
    industry: 'healthcare',
  },
  {
    id: 'MedicalSummarizer',
    name: 'Medical Summarizer',
    description: 'Creates concise summaries of patient medical records',
    icon: 'document',
    useCase: 'Instant patient history summaries',
    industry: 'healthcare',
  },
  // GENERAL
  {
    id: 'Analyzer',
    name: 'Data Analyzer',
    description: 'Analyzes data, identifies patterns, and provides actionable insights',
    icon: 'visBarVerticalStacked',
    useCase: 'Perfect for discovering trends and insights in your data',
    industry: 'general',
  },
  {
    id: 'Cleaner',
    name: 'Data Cleaner',
    description: 'Identifies data quality issues, inconsistencies, and anomalies',
    icon: 'broom',
    useCase: 'Ideal for data quality monitoring and validation',
    industry: 'general',
  },
  {
    id: 'Summarizer',
    name: 'Content Summarizer',
    description: 'Creates concise, accurate summaries of complex information',
    icon: 'editorComment',
    useCase: 'Great for summarizing articles, reports, and documentation',
    industry: 'general',
  },
];

const templateColors: Record<string, string> = {
  // Finance
  'FraudDetection': '#BD271E',      // Red for alerts
  'MarketIntelligence': foundryColors.primary,  // Blue
  'ComplianceMonitor': foundryColors.warning,   // Yellow
  // Healthcare
  'DiagnosticAssistant': '#E7664C', // Orange
  'ClinicalTrialMonitor': foundryColors.success, // Teal
  'MedicalSummarizer': '#9170B8',   // Purple
  // General
  'Analyzer': foundryColors.primary,
  'Cleaner': foundryColors.success,
  'Summarizer': foundryColors.accent,
};

interface SchemaField {
  field_name: string;
  detected_type: string;
  confidence_score: number;
  recommendation: string;
}

const CreateAgent: React.FC = () => {
  const navigate = useNavigate();
  
  // Step 1: Upload
  const [file, setFile] = useState<File | null>(null);
  const [indexName, setIndexName] = useState('');
  const [uploading, setUploading] = useState(false);
  const [schema, setSchema] = useState<SchemaField[]>([]);
  const [preview, setPreview] = useState<any[]>([]);
  const [uploadError, setUploadError] = useState('');
  const [uploadComplete, setUploadComplete] = useState(false);
  
  // Step 2: Template
  const [selectedIndustry, setSelectedIndustry] = useState<string>('all');
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [agentName, setAgentName] = useState('');
  const [domain, setDomain] = useState('');
  const [creating, setCreating] = useState(false);

  const handleFileChange = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    
    const selectedFile = files[0];
    setFile(selectedFile);
    setUploadError('');
    
    // Auto-generate index name from filename
    const name = selectedFile.name.replace(/\.[^/.]+$/, '').toLowerCase().replace(/[^a-z0-9]/g, '_');
    setIndexName(name);
    
    // Parse and preview file
    try {
      const text = await selectedFile.text();
      let data: any[] = [];
      
      if (selectedFile.name.endsWith('.json')) {
        const parsed = JSON.parse(text);
        data = Array.isArray(parsed) ? parsed : [parsed];
      } else if (selectedFile.name.endsWith('.csv')) {
        const lines = text.trim().split('\n').filter(line => line.trim());
        if (lines.length < 2) {
          throw new Error('CSV file must have at least a header row and one data row');
        }
        
        const headers = lines[0].split(',').map(h => h.trim());
        data = lines.slice(1).map(line => {
          const values: string[] = [];
          let current = '';
          let inQuotes = false;
          
          for (let i = 0; i < line.length; i++) {
            const char = line[i];
            if (char === '"') {
              inQuotes = !inQuotes;
            } else if (char === ',' && !inQuotes) {
              values.push(current.trim());
              current = '';
            } else {
              current += char;
            }
          }
          values.push(current.trim());
          
          const obj: any = {};
          headers.forEach((h, i) => {
            obj[h] = values[i] || '';
          });
          return obj;
        });
      } else if (selectedFile.name.endsWith('.ndjson')) {
        data = text.trim().split('\n').map(line => JSON.parse(line.trim()));
      } else {
        throw new Error('Unsupported file format. Please use CSV, JSON, or NDJSON.');
      }
      
      if (data.length === 0) {
        throw new Error('File contains no data');
      }
      
      setPreview(data.slice(0, 10));
      
      // Detect schema
      try {
        const sampleData = data.slice(0, 100);
        const schemaResult = await detectSchema(sampleData);
        
        if (schemaResult && schemaResult.schema_analysis) {
          const fields = Object.entries(schemaResult.schema_analysis).map(([name, info]: [string, any]) => ({
            field_name: name,
            detected_type: info.detected_type || 'keyword',
            confidence_score: info.confidence_score || 0,
            recommendation: info.recommendation || 'Use default mapping',
          }));
          setSchema(fields);
        } else {
          const sampleObj = data[0];
          const fields = Object.keys(sampleObj).map(key => ({
            field_name: key,
            detected_type: 'keyword',
            confidence_score: 1.0,
            recommendation: 'Auto-detected from data',
          }));
          setSchema(fields);
        }
      } catch (schemaErr) {
        console.warn('Schema detection failed, using fallback:', schemaErr);
        const sampleObj = data[0];
        const fields = Object.keys(sampleObj).map(key => ({
          field_name: key,
          detected_type: 'keyword',
          confidence_score: 1.0,
          recommendation: 'Auto-detected from data',
        }));
        setSchema(fields);
      }
      
    } catch (err: any) {
      setUploadError(err.message || 'Failed to parse file. Please check the format.');
      console.error('File parsing error:', err);
      setPreview([]);
      setSchema([]);
    }
  };

  const handleUpload = async () => {
    if (!file || !indexName) {
      setUploadError('Please select a file and provide an index name');
      return;
    }
    
    setUploading(true);
    setUploadError('');
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('index_name', indexName);
      
      const result = await uploadDataset(formData);
      
      console.log('Upload successful:', result);
      setUploadComplete(true);
      setDomain(indexName);
      
    } catch (err: any) {
      setUploadError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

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

  const schemaColumns = [
    {
      field: 'field_name',
      name: 'Field Name',
    },
    {
      field: 'detected_type',
      name: 'Type',
      render: (type: string) => <EuiBadge color="hollow">{type}</EuiBadge>,
    },
    {
      field: 'confidence_score',
      name: 'Confidence',
      render: (score: number) => (
        <EuiBadge color={score >= 0.8 ? 'success' : score >= 0.6 ? 'warning' : 'danger'}>
          {(score * 100).toFixed(0)}%
        </EuiBadge>
      ),
    },
  ];

  const previewColumns = preview.length > 0
    ? Object.keys(preview[0]).map(key => ({
        field: key,
        name: key,
        truncateText: true,
      }))
    : [];

  const currentStep = !uploadComplete ? 0 : !selectedTemplate ? 1 : 2;

  return (
    <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '8px' }}>
      {/* Progress Steps */}
      <EuiSteps
        steps={[
          {
            title: 'Upload Dataset',
            status: uploadComplete ? 'complete' : currentStep === 0 ? 'current' : 'incomplete',
            children: <></>,
          },
          {
            title: 'Choose Template',
            status: selectedTemplate ? 'complete' : currentStep === 1 ? 'current' : 'incomplete',
            children: <></>,
          },
          {
            title: 'Configure Agent',
            status: currentStep === 2 ? 'current' : 'incomplete',
            children: <></>,
          },
        ]}
        titleSize="xs"
      />

      <EuiSpacer size="s" />

      {/* Step 1: Upload Dataset */}
      {!uploadComplete && (
        <EuiPanel paddingSize="s">
          <EuiTitle size="xs">
            <h3>Step 1: Upload Your Dataset</h3>
          </EuiTitle>
          <EuiSpacer size="xs" />
          <EuiText color="subdued" size="xs">
            <p>Upload CSV, JSON, or NDJSON files</p>
          </EuiText>
          <EuiSpacer size="s" />

          {uploadError && (
            <>
              <EuiCallOut title="Error" color="danger" iconType="alert" size="s">
                <EuiText size="xs">{uploadError}</EuiText>
              </EuiCallOut>
              <EuiSpacer size="s" />
            </>
          )}

          <EuiForm component="form">
            <EuiFormRow label="Select File">
              <EuiFilePicker
                initialPromptText="Drop file or click"
                onChange={handleFileChange}
                display="default"
                accept=".csv,.json,.ndjson"
                disabled={uploading}
                compressed
              />
            </EuiFormRow>

            <EuiFormRow label="Index Name">
              <EuiFieldText
                value={indexName}
                onChange={(e) => {
                  const sanitized = e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, '_');
                  setIndexName(sanitized);
                }}
                disabled={uploading}
                compressed
              />
            </EuiFormRow>
          </EuiForm>

          {uploading && (
            <>
              <EuiSpacer size="s" />
              <EuiProgress size="xs" color="primary" />
            </>
          )}

          {schema.length > 0 && (
            <>
              <EuiSpacer size="s" />
              <EuiBasicTable items={schema} columns={schemaColumns} compressed />
            </>
          )}

          {preview.length > 0 && (
            <>
              <EuiSpacer size="s" />
              <EuiBasicTable items={preview.slice(0, 3)} columns={previewColumns} compressed />
            </>
          )}

          <EuiSpacer size="s" />
          
          <EuiFlexGroup justifyContent="flexEnd" gutterSize="xs">
            <EuiFlexItem grow={false}>
              <EuiButton onClick={() => navigate('/')} disabled={uploading} size="s">
                Cancel
              </EuiButton>
            </EuiFlexItem>
            <EuiFlexItem grow={false}>
              <EuiButton
                fill
                onClick={handleUpload}
                disabled={!file || !indexName || uploading}
                isLoading={uploading}
                size="s"
                style={{ background: foundryColors.primary }}
              >
                Upload & Continue
              </EuiButton>
            </EuiFlexItem>
          </EuiFlexGroup>
        </EuiPanel>
      )}

      {/* Step 2: Choose Template */}
      {uploadComplete && !selectedTemplate && (
        <>
          <EuiPanel paddingSize="s">
            <EuiTitle size="xs">
              <h3>Step 2: Choose Agent Template</h3>
            </EuiTitle>
            <EuiSpacer size="s" />
            
            {/* Industry Selector */}
            <EuiFlexGroup gutterSize="xs" alignItems="center">
              <EuiFlexItem grow={false}>
                <EuiText size="xs">
                  <strong>Industry:</strong>
                </EuiText>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiBadge
                  color={selectedIndustry === 'all' ? 'primary' : 'hollow'}
                  onClick={() => setSelectedIndustry('all')}
                  onClickAriaLabel="Show all templates"
                  style={{ cursor: 'pointer' }}
                >
                  All
                </EuiBadge>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiBadge
                  color={selectedIndustry === 'finance' ? 'primary' : 'hollow'}
                  onClick={() => setSelectedIndustry('finance')}
                  onClickAriaLabel="Show finance templates"
                  style={{ cursor: 'pointer' }}
                >
                  💰 Finance
                </EuiBadge>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiBadge
                  color={selectedIndustry === 'healthcare' ? 'primary' : 'hollow'}
                  onClick={() => setSelectedIndustry('healthcare')}
                  onClickAriaLabel="Show healthcare templates"
                  style={{ cursor: 'pointer' }}
                >
                  🏥 Healthcare
                </EuiBadge>
              </EuiFlexItem>
              <EuiFlexItem grow={false}>
                <EuiBadge
                  color={selectedIndustry === 'general' ? 'primary' : 'hollow'}
                  onClick={() => setSelectedIndustry('general')}
                  onClickAriaLabel="Show general templates"
                  style={{ cursor: 'pointer' }}
                >
                  📊 General
                </EuiBadge>
              </EuiFlexItem>
            </EuiFlexGroup>
            
            <EuiSpacer size="s" />
            
            <EuiFlexGroup gutterSize="s" wrap>
              {templates
                .filter(t => selectedIndustry === 'all' || t.industry === selectedIndustry)
                .map((template) => {
                const color = templateColors[template.id];
                
                return (
                  <EuiFlexItem key={template.id} style={{ minWidth: '200px', maxWidth: '240px' }}>
                    <EuiCard
                      layout="vertical"
                      icon={<EuiIcon size="l" type={template.icon} style={{ color }} />}
                      title={template.name}
                      titleSize="xs"
                      description={
                        <>
                          <EuiText size="xs">
                            <p style={{ margin: 0 }}>{template.description}</p>
                          </EuiText>
                          <EuiSpacer size="xs" />
                          <EuiText size="xs" color="subdued" style={{ fontStyle: 'italic' }}>
                            <p style={{ margin: 0 }}>💡 {template.useCase}</p>
                          </EuiText>
                        </>
                      }
                      onClick={() => handleTemplateSelect(template.id)}
                      paddingSize="s"
                      style={{
                        border: `1px solid ${foundryColors.lightShade}`,
                        background: '#FFFFFF',
                        transition: 'all 0.2s ease',
                        cursor: 'pointer',
                      }}
                      onMouseEnter={(e) => {
                        e.currentTarget.style.borderColor = color;
                        e.currentTarget.style.transform = 'translateY(-2px)';
                        e.currentTarget.style.boxShadow = `0 4px 8px ${color}33`;
                      }}
                      onMouseLeave={(e) => {
                        e.currentTarget.style.borderColor = foundryColors.lightShade;
                        e.currentTarget.style.transform = 'translateY(0)';
                        e.currentTarget.style.boxShadow = 'none';
                      }}
                    />
                  </EuiFlexItem>
                );
              })}
            </EuiFlexGroup>
          </EuiPanel>
        </>
      )}

      {/* Step 3: Configure Agent */}
      {selectedTemplate && (
        <>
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
                  <h3 style={{ margin: 0 }}>Step 3: Configure Your Agent</h3>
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

export default CreateAgent;
