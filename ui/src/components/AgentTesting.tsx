import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  EuiCommentList,
  EuiFieldText,
  EuiButton,
  EuiSpacer,
  EuiTitle,
  EuiText,
  EuiFlexGroup,
  EuiFlexItem,
  EuiLoadingSpinner,
  EuiPanel,
  EuiCallOut,
  EuiLink,
} from '@elastic/eui';
import { testAgent } from '../api/agents';

interface Message {
  username: string;
  event: string;
  timestamp: string;
  children: React.ReactNode;
}

const AgentTesting: React.FC = () => {
  const { agentId } = useParams<{ agentId: string }>();
  const navigate = useNavigate();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim() || !agentId) return;
    
    const userMessage: Message = {
      username: 'You',
      event: 'added a comment',
      timestamp: new Date().toLocaleTimeString(),
      children: <EuiText size="s"><p>{input}</p></EuiText>,
    };
    
    setMessages([...messages, userMessage]);
    setInput('');
    setLoading(true);
    
    try {
      const response = await testAgent(agentId, input);
      
      const agentMessage: Message = {
        username: agentId,
        event: 'responded',
        timestamp: new Date().toLocaleTimeString(),
        children: <EuiText size="s"><p>{response.message}</p></EuiText>,
      };
      
      setMessages(prev => [...prev, agentMessage]);
      
    } catch (error: any) {
      // Check if it's an API error with details
      const errorMsg = error?.response?.data?.detail || error?.message || 'Unknown error';
      
      const errorMessage: Message = {
        username: 'System',
        event: 'error',
        timestamp: new Date().toLocaleTimeString(),
        children: (
          <EuiText size="s" color="danger">
            <p>Failed to get response: {errorMsg}</p>
            <p style={{ marginTop: '8px' }}>
              <strong>Note:</strong> Agent testing via API may not be fully supported yet. 
              You can test your agent directly in{' '}
              <a 
                href={`${process.env.REACT_APP_KIBANA_URL || 'http://localhost:5601'}/app/agent_builder/agents/${agentId}`}
                target="_blank"
                rel="noopener noreferrer"
              >
                Kibana Agent Builder
              </a>.
            </p>
          </EuiText>
        ),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <>
      <EuiFlexGroup justifyContent="spaceBetween" alignItems="center">
        <EuiFlexItem grow={false}>
          <EuiTitle size="l">
            <h2>Test Agent: {agentId}</h2>
          </EuiTitle>
        </EuiFlexItem>
        <EuiFlexItem grow={false}>
          <EuiButton onClick={() => navigate('/')}>
            Back to Dashboard
          </EuiButton>
        </EuiFlexItem>
      </EuiFlexGroup>
      
      <EuiSpacer size="m" />
      
      <EuiCallOut 
        title="Testing in Kibana Agent Builder" 
        color="primary" 
        iconType="iInCircle"
      >
        <p>
          For full agent testing capabilities, you can test your agent directly in{' '}
          <EuiLink 
            href={`${process.env.REACT_APP_KIBANA_URL || 'http://localhost:5601'}/app/agent_builder/agents/${agentId}`}
            target="_blank"
            external
          >
            Kibana Agent Builder
          </EuiLink>
          . The agent will have access to all tools and can query your indexed data.
        </p>
      </EuiCallOut>
      
      <EuiSpacer size="m" />
      
      <EuiText color="subdued">
        <p>Chat with your agent to test its capabilities. The agent will use its search tools to query your data.</p>
      </EuiText>
      
      <EuiSpacer size="l" />

      <EuiPanel style={{ minHeight: '400px', maxHeight: '600px', overflowY: 'auto' }}>
        {messages.length === 0 ? (
          <EuiText color="subdued" textAlign="center">
            <p>No messages yet. Start a conversation!</p>
          </EuiText>
        ) : (
          <EuiCommentList comments={messages} />
        )}
        
        {loading && (
          <EuiFlexGroup justifyContent="center" alignItems="center">
            <EuiFlexItem grow={false}>
              <EuiLoadingSpinner size="m" />
              <EuiSpacer size="s" />
              <EuiText size="s" color="subdued">Agent is thinking...</EuiText>
            </EuiFlexItem>
          </EuiFlexGroup>
        )}
      </EuiPanel>

      <EuiSpacer size="m" />

      <EuiFlexGroup>
        <EuiFlexItem>
          <EuiFieldText
            placeholder="Type your message..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading}
            fullWidth
          />
        </EuiFlexItem>
        <EuiFlexItem grow={false}>
          <EuiButton
            fill
            onClick={handleSend}
            disabled={!input.trim() || loading}
            isLoading={loading}
          >
            Send
          </EuiButton>
        </EuiFlexItem>
      </EuiFlexGroup>
    </>
  );
};

export default AgentTesting;
