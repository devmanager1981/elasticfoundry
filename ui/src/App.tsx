import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import {
  EuiProvider,
  EuiPage,
  EuiPageBody,
  EuiPageSection,
  EuiTitle,
  EuiText,
} from '@elastic/eui';
import '@elastic/eui/dist/eui_theme_light.css';

import Dashboard from './components/Dashboard';
import CreateAgent from './components/CreateAgent';
import WorkflowProgress from './components/WorkflowProgress';
import { foundryColors } from './theme';

const App: React.FC = () => {
  return (
    <EuiProvider colorMode="light">
      <Router>
        <EuiPage 
          paddingSize="none" 
          style={{ 
            minHeight: '100vh',
            background: `linear-gradient(135deg, ${foundryColors.lightShade} 0%, #FFFFFF 50%, ${foundryColors.lightShade} 100%)`,
          }}
        >
          <EuiPageBody>
            {/* Centered Header with Gradient */}
            <div style={{
              background: `linear-gradient(135deg, ${foundryColors.primary} 0%, ${foundryColors.accent} 100%)`,
              padding: '16px 24px',
              textAlign: 'center',
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
            }}>
              <EuiTitle size="m">
                <h1 style={{ color: '#FFFFFF', margin: 0, fontWeight: 600 }}>
                  🔧 Elastic Agent Foundry
                </h1>
              </EuiTitle>
              <EuiText size="s" style={{ color: 'rgba(255, 255, 255, 0.9)', marginTop: '4px' }}>
                Automated AI Agent Creation Platform
              </EuiText>
            </div>
            
            <EuiPageSection paddingSize="s">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/create" element={<CreateAgent />} />
                <Route path="/workflow/:workflowId" element={<WorkflowProgress />} />
              </Routes>
            </EuiPageSection>
          </EuiPageBody>
        </EuiPage>
      </Router>
    </EuiProvider>
  );
};

export default App;
