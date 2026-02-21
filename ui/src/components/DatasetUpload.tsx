import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  EuiFilePicker,
  EuiForm,
  EuiFormRow,
  EuiFieldText,
  EuiButton,
  EuiSpacer,
  EuiTitle,
  EuiText,
  EuiBasicTable,
  EuiCallOut,
  EuiProgress,
  EuiFlexGroup,
  EuiFlexItem,
  EuiBadge,
} from '@elastic/eui';
import { uploadDataset, detectSchema } from '../api/datasets';

interface SchemaField {
  field_name: string;
  detected_type: string;
  confidence_score: number;
  recommendation: string;
}

const DatasetUpload: React.FC = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [indexName, setIndexName] = useState('');
  const [uploading, setUploading] = useState(false);
  const [schema, setSchema] = useState<SchemaField[]>([]);
  const [preview, setPreview] = useState<any[]>([]);
  const [error, setError] = useState('');

  const handleFileChange = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    
    const selectedFile = files[0];
    setFile(selectedFile);
    setError('');
    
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
        // Improved CSV parsing
        const lines = text.trim().split('\n').filter(line => line.trim());
        if (lines.length < 2) {
          throw new Error('CSV file must have at least a header row and one data row');
        }
        
        const headers = lines[0].split(',').map(h => h.trim());
        data = lines.slice(1).map(line => {
          // Handle quoted values and commas within quotes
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
      
      // Detect schema - only send a sample to avoid large payloads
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
          // Fallback: create basic schema from data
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
        // Create basic schema from first object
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
      setError(err.message || 'Failed to parse file. Please check the format.');
      console.error('File parsing error:', err);
      setPreview([]);
      setSchema([]);
    }
  };

  const handleUpload = async () => {
    if (!file || !indexName) {
      setError('Please select a file and provide an index name');
      return;
    }
    
    setUploading(true);
    setError('');
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('index_name', indexName);
      
      const result = await uploadDataset(formData);
      
      console.log('Upload successful:', result);
      
      // Navigate to template selection - use the index_name returned from backend
      // Backend sanitizes the filename, so we must use its returned value
      navigate('/templates', { state: { indexName: result.index_name, schema } });
      
    } catch (err: any) {
      setError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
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
    {
      field: 'recommendation',
      name: 'Recommendation',
    },
  ];

  const previewColumns = preview.length > 0
    ? Object.keys(preview[0]).map(key => ({
        field: key,
        name: key,
        truncateText: true,
      }))
    : [];

  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '8px' }}>
      <EuiFlexGroup justifyContent="spaceBetween" alignItems="center" gutterSize="xs">
        <EuiFlexItem grow={false}>
          <EuiTitle size="xs">
            <h2 style={{ margin: 0 }}>Upload Dataset</h2>
          </EuiTitle>
        </EuiFlexItem>
        <EuiFlexItem grow={false}>
          <EuiButton onClick={() => navigate('/')} size="s">
            Cancel
          </EuiButton>
        </EuiFlexItem>
      </EuiFlexGroup>
      <EuiSpacer size="xs" />
      
      <EuiText color="subdued" size="xs">
        <p style={{ margin: 0 }}>Upload CSV, JSON, or NDJSON files</p>
      </EuiText>
      <EuiSpacer size="s" />

      {error && (
        <>
          <EuiCallOut title="Error" color="danger" iconType="alert" size="s">
            <EuiText size="xs">{error}</EuiText>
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
          <EuiTitle size="xxs">
            <h4 style={{ margin: 0 }}>Schema</h4>
          </EuiTitle>
          <EuiSpacer size="xs" />
          <EuiBasicTable items={schema} columns={schemaColumns} compressed />
        </>
      )}

      {preview.length > 0 && (
        <>
          <EuiSpacer size="s" />
          <EuiTitle size="xxs">
            <h4 style={{ margin: 0 }}>Preview (3 Rows)</h4>
          </EuiTitle>
          <EuiSpacer size="xs" />
          <EuiBasicTable items={preview.slice(0, 3)} columns={previewColumns} compressed />
        </>
      )}

      <EuiSpacer size="s" />
      
      <EuiFlexGroup justifyContent="flexEnd" gutterSize="s">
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
          >
            Upload & Continue
          </EuiButton>
        </EuiFlexItem>
      </EuiFlexGroup>
    </div>
  );
};

export default DatasetUpload;
