import { motion, AnimatePresence } from 'framer-motion';
import { useState, useRef, useEffect } from 'react';
import { useGame } from '../contexts/GameContext';
import useAudio from '../hooks/useAudio';
import useWebSocket from '../hooks/useWebSocket';
import { FaMicrophone, FaPaperPlane, FaStop } from 'react-icons/fa';

const aiPersonas = {
  physics: { name: 'Newton', icon: '⚛️', color: 'var(--physics)' },
  mathematics: { name: 'Euclid', icon: '📐', color: 'var(--math)' },
  biology: { name: 'Darwin', icon: '🧬', color: 'var(--biology)' },
  chemistry: { name: 'Curie', icon: '🧪', color: 'var(--chemistry)' },
  computer_science: { name: 'Turing', icon: '💻', color: 'var(--cs)' },
  philosophy: { name: 'Socrates', icon: '🏛️', color: 'var(--philosophy)' }
};

const BattleArena = ({ setupData }) => {
  const { gameState, addXP, updateCombo, unlockAchievement, updateStats, endDebate } = useGame();
  const sounds = useAudio();
  const { ws, isConnected, connect, send, disconnect } = useWebSocket();
  const [messages, setMessages] = useState([]);
  const [argument, setArgument] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [aiHealth, setAiHealth] = useState(100);
  const [sessionId, setSessionId] = useState(null);
  const [isAiThinking, setIsAiThinking] = useState(true);
  const messagesEndRef = useRef(null);

  const persona = aiPersonas[gameState.subject] || aiPersonas.physics;

  // Connect to WebSocket on mount
  useEffect(() => {
    connect();
    return () => disconnect();
  }, []); // Remove connect and disconnect to prevent infinite loops

  // Handle WebSocket messages
  useEffect(() => {
    if (!ws) return;

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        switch (data.type) {
          case 'connected':
            // Automatically start the debate once connected
            if (setupData && !sessionId) {
              send({
                type: 'start_debate',
                subject: setupData.subject,
                topic: setupData.topic,
                difficulty: setupData.difficulty,
                student_name: setupData.playerName
              });
            }
            break;
            
          case 'debate_started':
            setSessionId(data.session_id);
            setMessages([{ role: 'ai', content: data.opening_message, timestamp: new Date() }]);
            setIsAiThinking(false);
            break;

          case 'ai_thinking':
            setIsAiThinking(true);
            break;

          case 'argument_processed':
            setIsAiThinking(false);
            
            const score = data.analysis?.score || 50;
            const aiMsg = { 
              role: 'ai', 
              content: data.ai_response, 
              timestamp: new Date(), 
              score: score 
            };
            
            setMessages(prev => [...prev, aiMsg]);

            // Update game state
            const xpGained = Math.floor(score / 10);
            if (xpGained > 0) {
              addXP(xpGained);
              updateCombo(true);
              sounds.xpGain();
            }

            // Update AI health securely bounding between 0 and 100
            setAiHealth(prev => Math.max(0, prev - (score / 10)));

            // Check achievements
            if (gameState.stats.argumentsCount === 0) {
              unlockAchievement('first_argument');
            }
            if (score >= 90) {
              unlockAchievement('perfect_score');
            }

            updateStats({ argumentsCount: gameState.stats.argumentsCount + 1 });
            break;

          case 'help_provided':
            setIsAiThinking(false);
            if (data.hints && data.hints.length > 0) {
              const hintMsg = {
                role: 'ai',
                content: `💡 **HINT:** ${data.hints[0]}`,
                timestamp: new Date(),
                score: null
              };
              setMessages(prev => [...prev, hintMsg]);
              sounds.success();
            }
            break;

          case 'error':
            setIsAiThinking(false);
            sounds.error();
            console.error('Debate Error:', data.message);
            break;
            
          default:
            break;
        }
      } catch (err) {
        console.error("Failed to parse websocket message", err);
      }
    };
  }, [ws, setupData, sessionId, send, addXP, updateCombo, unlockAchievement, updateStats, gameState.stats.argumentsCount, sounds]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isAiThinking]);

  const submitArgument = () => {
    if (!argument.trim() || !sessionId || isAiThinking) {
      if (!argument.trim() && !isAiThinking) sounds.error();
      return;
    }

    sounds.click();
    
    // Add player message to UI immediately
    const playerMsg = { role: 'player', content: argument, timestamp: new Date() };
    setMessages(prev => [...prev, playerMsg]);
    
    // Send to backend
    send({
      type: 'submit_argument',
      session_id: sessionId,
      argument: argument
    });
    
    setArgument('');
  };

  const requestHint = () => {
    if (sessionId && !isAiThinking) {
      sounds.click();
      setIsAiThinking(true);
      send({ type: 'request_help', session_id: sessionId });
    }
  };

  useEffect(() => {
    window.requestHint = requestHint;
    return () => { delete window.requestHint; };
  }, [sessionId, isAiThinking, send, sounds]);

  const handleVoiceInput = () => {
    sounds.click();
    
    // Check for browser support
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Voice recognition is not supported in this browser. Please try Chrome, Edge, or Safari.");
      sounds.error();
      return;
    }

    if (isRecording) {
      setIsRecording(false);
      return; // The recognition instance will timeout/end on its own
    }

    setIsRecording(true);
    
    try {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = 'en-US'; // Give a hint to the recognition engine

      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setArgument(prev => prev ? prev + ' ' + transcript : transcript);
        setIsRecording(false);
      };

      recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        if (event.error === 'not-allowed') {
          alert("Microphone access was denied! Please click the camera/mic icon in the browser URL bar to allow microphone access.");
        } else if (event.error !== 'aborted') {
          alert("Microphone error: " + event.error);
        }
        setIsRecording(false);
        sounds.error();
      };

      recognition.onend = () => {
        setIsRecording(false);
      };

      recognition.start();
    } catch (err) {
      console.error("Failed to start speech recognition:", err);
      alert("Failed to access speech recognition. Ensure you are on a secure connection (HTTPS or localhost).");
      setIsRecording(false);
      sounds.error();
    }
  };

  const handleEndDebate = () => {
    sounds.click();
    if (sessionId) {
      send({ type: 'end_debate', session_id: sessionId });
    }
    endDebate();
  };

  return (
    <motion.div
      className="glass-panel-elevated"
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        overflow: 'hidden'
      }}
    >
      {/* AI Persona Header */}
      <motion.div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '24px',
          padding: '24px',
          borderBottom: '1px solid var(--border-subtle)',
          background: 'rgba(255, 255, 255, 0.02)'
        }}
      >
        <motion.div
          animate={{ boxShadow: [`0 0 20px ${persona.color}40`, `0 0 40px ${persona.color}60`, `0 0 20px ${persona.color}40`] }}
          transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
          style={{
            width: '80px',
            height: '80px',
            borderRadius: '24px',
            background: `linear-gradient(135deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.01))`,
            border: `1px solid ${persona.color}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '2.5rem',
          }}
        >
          {persona.icon}
        </motion.div>

        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: 'Outfit', fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '4px' }}>
            {persona.name} {isConnected ? (sessionId ? '' : '(Connecting...)') : '(Offline)'}
          </div>
          <div style={{ color: persona.color, fontSize: '0.85rem', fontWeight: 600, letterSpacing: '1px', textTransform: 'uppercase', marginBottom: '12px' }}>
            {gameState.subject.replace('_', ' ')}
          </div>
          <div style={{ width: '100%', height: '6px', background: 'var(--bg-input)', borderRadius: '3px', overflow: 'hidden' }}>
            <motion.div
              animate={{ width: `${aiHealth}%` }}
              transition={{ duration: 0.5 }}
              style={{
                height: '100%',
                background: persona.color,
                borderRadius: '3px',
                boxShadow: `0 0 10px ${persona.color}`
              }}
            />
          </div>
        </div>
      </motion.div>

      {/* Main Chat Scroll Area */}
      <div
        className="chat-container"
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '32px 24px',
          display: 'flex',
          flexDirection: 'column',
          gap: '24px'
        }}
      >
        <AnimatePresence>
          {messages.map((msg, index) => (
            <motion.div
              key={index}
              initial={{ y: 20, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              transition={{ duration: 0.4 }}
              style={{
                display: 'flex',
                justifyContent: msg.role === 'player' ? 'flex-end' : 'flex-start'
              }}
            >
              <div className={msg.role === 'player' ? 'chat-bubble-user' : 'chat-bubble-ai'} 
                   style={{ 
                     padding: '20px', 
                     maxWidth: '85%', 
                     fontSize: '1.05rem', 
                     lineHeight: 1.6,
                     position: 'relative'
                   }}>
                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</div>
                {msg.score && (
                  <div style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    padding: '4px 12px',
                    background: 'rgba(16, 185, 129, 0.2)',
                    color: 'var(--success)',
                    border: '1px solid rgba(16, 185, 129, 0.3)',
                    borderRadius: '12px',
                    fontWeight: 600,
                    fontSize: '0.8rem',
                    marginTop: '12px'
                  }}>
                    +{Math.floor(msg.score / 10)} XP
                  </div>
                )}
              </div>
            </motion.div>
          ))}
          {isAiThinking && sessionId && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              style={{ display: 'flex', justifyContent: 'flex-start' }}
            >
              <div className="chat-bubble-ai" style={{ padding: '16px 24px', color: 'var(--text-secondary)', display: 'flex', gap: '8px' }}>
                <motion.span animate={{ opacity: [0.4, 1, 0.4] }} transition={{ repeat: Infinity, duration: 1.5, delay: 0 }}>•</motion.span>
                <motion.span animate={{ opacity: [0.4, 1, 0.4] }} transition={{ repeat: Infinity, duration: 1.5, delay: 0.2 }}>•</motion.span>
                <motion.span animate={{ opacity: [0.4, 1, 0.4] }} transition={{ repeat: Infinity, duration: 1.5, delay: 0.4 }}>•</motion.span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        <div ref={messagesEndRef} />
      </div>

      {/* Unified Input Dock */}
      <div style={{
        padding: '24px',
        borderTop: '1px solid var(--border-subtle)',
        background: 'rgba(255, 255, 255, 0.01)'
      }}>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-end' }}>
          <textarea
            value={argument}
            onChange={(e) => setArgument(e.target.value)}
            disabled={!sessionId || isAiThinking}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                submitArgument();
              }
            }}
            placeholder={isAiThinking ? "Opponent is formulating a response..." : "Formulate your argument..."}
            className="premium-input"
            style={{
              padding: '16px',
              resize: 'none',
              minHeight: '64px',
              maxHeight: '160px',
              opacity: (!sessionId || isAiThinking) ? 0.6 : 1
            }}
            rows={argument.split('\n').length > 1 ? Math.min(argument.split('\n').length, 5) : 1}
          />
          
          <div style={{ display: 'flex', gap: '12px' }}>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleVoiceInput}
              disabled={!sessionId || isAiThinking}
              animate={isRecording ? { boxShadow: ['0 0 0px var(--accent)', '0 0 20px var(--accent)', '0 0 0px var(--accent)'] } : {}}
              transition={{ duration: 1, repeat: Infinity }}
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '16px',
                background: isRecording ? 'var(--accent)' : 'var(--bg-input)',
                border: `1px solid ${isRecording ? 'var(--accent)' : 'var(--border-subtle)'}`,
                color: isRecording ? 'white' : 'var(--text-secondary)',
                cursor: (!sessionId || isAiThinking) ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: '1.2rem',
                opacity: (!sessionId || isAiThinking) ? 0.6 : 1,
                transition: 'all 0.3s ease'
              }}
            >
              <FaMicrophone />
            </motion.button>
            
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={submitArgument}
              disabled={!sessionId || isAiThinking}
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '16px',
                background: 'linear-gradient(135deg, var(--primary) 0%, #4F46E5 100%)',
                border: 'none',
                color: 'white',
                cursor: (!sessionId || isAiThinking) ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: '1.2rem',
                opacity: (!sessionId || isAiThinking) ? 0.6 : 1,
                boxShadow: '0 4px 15px var(--primary-glow)'
              }}
            >
              <FaPaperPlane />
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleEndDebate}
              title="End Debate"
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '16px',
                background: 'rgba(244, 63, 94, 0.1)',
                border: '1px solid rgba(244, 63, 94, 0.3)',
                color: 'var(--accent)',
                cursor: 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: '1.2rem'
              }}
            >
              <FaStop />
            </motion.button>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default BattleArena;
