/**
 * DebateArena - Main React Component for Socratic Debate Simulator
 * 
 * Features:
 * - Real-time WebSocket communication
 * - Subject selection with AI personas
 * - Live argument analysis
 * - Voice input/output support
 * - Analytics dashboard
 * 
 * Usage:
 * import DebateArena from './components/DebateArena';
 * <DebateArena apiUrl="http://localhost:8000" />
 */

import React, { useState, useEffect, useRef, useCallback } from 'react';
import './debateStyles.css';

// Subject configurations with icons and colors
const SUBJECTS = {
  physics: {
    name: 'Physics',
    persona: 'Newton',
    color: '#6366f1',
    icon: '⚛️',
    description: 'First-principles reasoning & experimental evidence'
  },
  mathematics: {
    name: 'Mathematics',
    persona: 'Euclid',
    color: '#8b5cf6',
    icon: '∑',
    description: 'Rigorous proofs & logical consistency'
  },
  biology: {
    name: 'Biology',
    persona: 'Darwin',
    color: '#10b981',
    icon: '🧬',
    description: 'Evolutionary frameworks & systems thinking'
  },
  chemistry: {
    name: 'Chemistry',
    persona: 'Curie',
    color: '#f59e0b',
    icon: '🧪',
    description: 'Molecular mechanisms & reactions'
  },
  computer_science: {
    name: 'Computer Science',
    persona: 'Turing',
    color: '#3b82f6',
    icon: '💻',
    description: 'Algorithms, complexity & systems'
  },
  philosophy: {
    name: 'Philosophy',
    persona: 'Socrates',
    color: '#ec4899',
    icon: '🏛️',
    description: 'Critical thinking & ethical reasoning'
  }
};

const DIFFICULTY_LEVELS = {
  easy: { label: 'Beginner', description: 'Start with basics' },
  medium: { label: 'Intermediate', description: 'Moderate complexity' },
  hard: { label: 'Advanced', description: 'Deep dive' },
  expert: { label: 'Expert', description: 'Cutting-edge' }
};

// Quality badge colors
const QUALITY_COLORS = {
  excellent: '#10b981',
  good: '#3b82f6',
  fair: '#f59e0b',
  weak: '#ef4444'
};

export default function DebateArena({ 
  apiUrl = 'http://localhost:8000',
  wsUrl = 'ws://localhost:8000',
  onDebateComplete 
}) {
  // State management
  const [appState, setAppState] = useState('setup'); // setup, debating, completed
  const [selectedSubject, setSelectedSubject] = useState('physics');
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState('medium');
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentArgument, setCurrentArgument] = useState('');
  const [isThinking, setIsThinking] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  const [error, setError] = useState(null);
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [isListening, setIsListening] = useState(false);
  
  // Refs
  const wsRef = useRef(null);
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  
  // Auto-scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };
  
  useEffect(() => {
    scrollToBottom();
  }, [messages]);
  
  // Initialize speech recognition
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      
      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setCurrentArgument(prev => prev + ' ' + transcript);
        setIsListening(false);
      };
      
      recognitionRef.current.onerror = () => {
        setIsListening(false);
      };
      
      setVoiceEnabled(true);
    }
  }, []);
  
  // WebSocket connection
  const connectWebSocket = useCallback((newSessionId = null) => {
    const ws = new WebSocket(`${wsUrl}/api/debate/ws${newSessionId ? '/' + newSessionId : ''}`);
    
    ws.onopen = () => {
      console.log('WebSocket connected');
      setError(null);
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleWebSocketMessage(data);
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setError('Connection lost. Reconnecting...');
    };
    
    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };
    
    wsRef.current = ws;
  }, [wsUrl]);
  
  // Handle WebSocket messages
  const handleWebSocketMessage = useCallback((data) => {
    switch (data.type) {
      case 'connected':
        console.log('Connected to debate server');
        break;
      
      case 'debate_started':
        setSessionId(data.session_id);
        setMessages([{
          role: 'system',
          content: data.opening_message,
          timestamp: new Date()
        }]);
        setAppState('debating');
        break;
      
      case 'ai_thinking':
        setIsThinking(true);
        break;
      
      case 'argument_processed':
        setIsThinking(false);
        
        // Add AI response to messages
        setMessages(prev => [...prev, {
          role: 'ai',
          content: data.ai_response,
          timestamp: new Date(),
          analysis: data.analysis
        }]);
        
        if (data.debate_state === 'completed') {
          setAppState('completed');
          if (data.final_analytics && onDebateComplete) {
            onDebateComplete(data.final_analytics);
          }
        }
        break;
      
      case 'debate_completed':
        setAppState('completed');
        setAnalytics(data.final_analytics);
        break;
      
      case 'error':
        setError(data.message);
        setIsThinking(false);
        break;
      
      default:
        console.log('Unknown message type:', data.type);
    }
  }, [onDebateComplete]);
  
  // Start new debate
  const startDebate = async () => {
    if (!topic.trim()) {
      setError('Please enter a topic');
      return;
    }
    
    setError(null);
    
    try {
      // Connect WebSocket first
      connectWebSocket();
      
      // Wait for connection
      await new Promise(resolve => setTimeout(resolve, 500));
      
      // Send start debate message
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'start_debate',
          subject: selectedSubject,
          topic: topic.trim(),
          difficulty: difficulty,
          context: ''
        }));
      }
    } catch (err) {
      setError(`Failed to start debate: ${err.message}`);
    }
  };
  
  // Submit argument
  const submitArgument = useCallback(() => {
    if (!currentArgument.trim() || !sessionId) return;
    
    setError(null);
    
    // Add user message to UI immediately
    setMessages(prev => [...prev, {
      role: 'student',
      content: currentArgument,
      timestamp: new Date()
    }]);
    
    const argumentToSend = currentArgument;
    setCurrentArgument('');
    
    // Send via WebSocket
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'submit_argument',
        argument: argumentToSend
      }));
    }
  }, [currentArgument, sessionId]);
  
  // End debate
  const endDebate = useCallback(() => {
    if (!sessionId) return;
    
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'end_debate'
      }));
    }
  }, [sessionId]);
  
  // Toggle voice input
  const toggleVoiceInput = () => {
    if (!recognitionRef.current) return;
    
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      recognitionRef.current.start();
      setIsListening(true);
    }
  };
  
  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (recognitionRef.current && isListening) {
        try {
          recognitionRef.current.stop();
        } catch (e) {
          // Ignore cleanup errors
        }
      }
    };
  }, [isListening]);
  
  // Render setup screen
  if (appState === 'setup') {
    return (
      <div className="debate-arena">
        <div className="debate-setup">
          <h1 className="debate-title">
            🎓 Socratic Debate Simulator
          </h1>
          <p className="debate-subtitle">
            Engage in intellectual sparring with AI experts
          </p>
          
          {error && <div className="error-message">{error}</div>}
          
          {/* Subject Selection */}
          <div className="setup-section">
            <h3>Choose Your Subject</h3>
            <div className="subject-grid">
              {Object.entries(SUBJECTS).map(([key, config]) => (
                <button
                  key={key}
                  className={`subject-card ${selectedSubject === key ? 'selected' : ''}`}
                  onClick={() => setSelectedSubject(key)}
                  style={{
                    '--subject-color': config.color
                  }}
                >
                  <div className="subject-icon">{config.icon}</div>
                  <div className="subject-name">{config.name}</div>
                  <div className="subject-persona">{config.persona}</div>
                </button>
              ))}
            </div>
          </div>
          
          {/* Topic Input */}
          <div className="setup-section">
            <h3>Debate Topic</h3>
            <input
              type="text"
              className="topic-input"
              placeholder="e.g., Newton's Laws of Motion, Pythagorean Theorem, Evolution by Natural Selection..."
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && startDebate()}
            />
          </div>
          
          {/* Difficulty Selection */}
          <div className="setup-section">
            <h3>Difficulty Level</h3>
            <div className="difficulty-grid">
              {Object.entries(DIFFICULTY_LEVELS).map(([key, config]) => (
                <button
                  key={key}
                  className={`difficulty-card ${difficulty === key ? 'selected' : ''}`}
                  onClick={() => setDifficulty(key)}
                >
                  <div className="difficulty-label">{config.label}</div>
                  <div className="difficulty-desc">{config.description}</div>
                </button>
              ))}
            </div>
          </div>
          
          {/* Start Button */}
          <button className="start-debate-btn" onClick={startDebate}>
            🚀 Start Debate
          </button>
        </div>
      </div>
    );
  }
  
  // Render debate arena
  if (appState === 'debating') {
    const subjectConfig = SUBJECTS[selectedSubject];
    
    return (
      <div className="debate-arena active">
        {/* Header */}
        <div className="debate-header" style={{ '--subject-color': subjectConfig.color }}>
          <div className="debate-info">
            <span className="subject-badge">
              {subjectConfig.icon} {subjectConfig.name}
            </span>
            <span className="topic-display">{topic}</span>
          </div>
          <button className="end-debate-btn" onClick={endDebate}>
            End Debate
          </button>
        </div>
        
        {/* Messages */}
        <div className="messages-container">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              <div className="message-avatar">
                {msg.role === 'student' ? '👤' : 
                 msg.role === 'system' ? '🎯' : 
                 subjectConfig.icon}
              </div>
              <div className="message-content">
                <div className="message-text">{msg.content}</div>
                
                {/* Show analysis for AI responses */}
                {msg.analysis && (
                  <div className="argument-analysis">
                    <div className="quality-badge" style={{ 
                      backgroundColor: QUALITY_COLORS[msg.analysis.quality] 
                    }}>
                      {msg.analysis.quality.toUpperCase()}
                    </div>
                    <div className="score-display">
                      Score: {msg.analysis.score}/100
                    </div>
                    {msg.analysis.strengths.length > 0 && (
                      <div className="strengths">
                        <strong>✓ Strengths:</strong>
                        <ul>
                          {msg.analysis.strengths.map((s, i) => (
                            <li key={i}>{s}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {msg.analysis.weaknesses.length > 0 && (
                      <div className="weaknesses">
                        <strong>⚠ Areas to improve:</strong>
                        <ul>
                          {msg.analysis.weaknesses.map((w, i) => (
                            <li key={i}>{w}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
                
                <div className="message-timestamp">
                  {msg.timestamp.toLocaleTimeString()}
                </div>
              </div>
            </div>
          ))}
          
          {isThinking && (
            <div className="message ai thinking">
              <div className="message-avatar">{subjectConfig.icon}</div>
              <div className="message-content">
                <div className="thinking-indicator">
                  <span className="thinking-dot"></span>
                  <span className="thinking-dot"></span>
                  <span className="thinking-dot"></span>
                  <span>Analyzing your argument...</span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
        
        {/* Input Area */}
        <div className="input-area">
          <textarea
            className="argument-input"
            placeholder="Type your argument here... Be clear, logical, and support your claims with evidence!"
            value={currentArgument}
            onChange={(e) => setCurrentArgument(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                submitArgument();
              }
            }}
            rows={3}
          />
          
          <div className="input-actions">
            {voiceEnabled && (
              <button
                className={`voice-btn ${isListening ? 'listening' : ''}`}
                onClick={toggleVoiceInput}
                title="Voice input"
              >
                {isListening ? '🎤' : '🎤'}
              </button>
            )}
            
            <button
              className="submit-btn"
              onClick={submitArgument}
              disabled={!currentArgument.trim() || isThinking}
            >
              Submit Argument {isThinking ? '⏳' : '➤'}
            </button>
          </div>
          
          {error && <div className="error-message">{error}</div>}
        </div>
      </div>
    );
  }
  
  // Render completion screen
  if (appState === 'completed') {
    return (
      <div className="debate-arena completed">
        <div className="completion-screen">
          <h1>🎉 Debate Completed!</h1>
          
          {analytics && (
            <div className="analytics-summary">
              <div className="stat-card">
                <div className="stat-value">{analytics.total_arguments}</div>
                <div className="stat-label">Arguments Made</div>
              </div>
              
              <div className="stat-card">
                <div className="stat-value">{analytics.average_score?.toFixed(1)}</div>
                <div className="stat-label">Average Score</div>
              </div>
              
              <div className="stat-card">
                <div className="stat-value">{analytics.best_score?.toFixed(1)}</div>
                <div className="stat-label">Best Argument</div>
              </div>
              
              <div className="stat-card">
                <div className={`stat-value ${analytics.improvement_rate > 5 ? 'positive' : ''}`}>
                  {analytics.improvement_rate > 0 ? '+' : ''}{analytics.improvement_rate?.toFixed(1)}%
                </div>
                <div className="stat-label">Improvement Rate</div>
              </div>
            </div>
          )}
          
          <div className="completion-actions">
            <button className="new-debate-btn" onClick={() => setAppState('setup')}>
              Start New Debate
            </button>
          </div>
        </div>
      </div>
    );
  }
  
  return null;
}
