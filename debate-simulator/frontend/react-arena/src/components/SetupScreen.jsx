import { useState } from 'react';
import { motion } from 'framer-motion';
import { useGame } from '../contexts/GameContext';
import useAudio from '../hooks/useAudio';
import { FaAtom, FaDna, FaFlask, FaLaptopCode, FaBalanceScale, FaCalculator } from 'react-icons/fa';

const subjects = [
  { id: 'physics', name: 'Physics', icon: FaAtom, color: 'var(--physics)' },
  { id: 'mathematics', name: 'Mathematics', icon: FaCalculator, color: 'var(--math)' },
  { id: 'biology', name: 'Biology', icon: FaDna, color: 'var(--biology)' },
  { id: 'chemistry', name: 'Chemistry', icon: FaFlask, color: 'var(--chemistry)' },
  { id: 'computer_science', name: 'Computer Science', icon: FaLaptopCode, color: 'var(--cs)' },
  { id: 'philosophy', name: 'Philosophy', icon: FaBalanceScale, color: 'var(--philosophy)' }
];

const SetupScreen = ({ onStart }) => {
  const { startDebate } = useGame();
  const sounds = useAudio();
  const [playerName, setPlayerName] = useState('');
  const [selectedSubject, setSelectedSubject] = useState('physics');
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState(5);

  const handleSubmit = (e) => {
    e.preventDefault();
    sounds.click();

    if (!playerName || !topic) return;

    const diffKey = difficulty <= 3 ? 'easy' : difficulty <= 6 ? 'medium' : difficulty <= 8 ? 'hard' : 'expert';

    startDebate(playerName, selectedSubject, topic, diffKey);
    onStart({ playerName, subject: selectedSubject, topic, difficulty: diffKey });
  };

  return (
    <div style={{
      position: 'fixed', inset: 0,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      background: 'var(--bg-app)',
      padding: '24px'
    }}>
      <div className="animated-bg" />

      <motion.div
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        className="glass-panel"
        style={{ 
          padding: '48px', 
          maxWidth: '640px', 
          width: '100%', 
          maxHeight: '90vh',
          overflowY: 'auto',
          position: 'relative', 
          zIndex: 10 
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: '40px' }}>
          <h1 className="text-gradient-primary" style={{ fontSize: '2.5rem', marginBottom: '8px' }}>
            Debate Arena
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>
            Step into the intellectual arena. Choose your opponent.
          </p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
          <div>
            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
              YOUR NAME
            </label>
            <input
              type="text"
              value={playerName}
              onChange={(e) => setPlayerName(e.target.value)}
              placeholder="e.g. Athena"
              className="premium-input"
              required
            />
          </div>

          <div>
            <label style={{ display: 'block', marginBottom: '12px', color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
              SELECT DOMAIN
            </label>
            <div className="subject-grid">
              {subjects.map((subject) => {
                const Icon = subject.icon;
                const isSelected = selectedSubject === subject.id;
                return (
                  <motion.div
                    key={subject.id}
                    whileHover={{ y: -2 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => {
                      sounds.click();
                      setSelectedSubject(subject.id);
                    }}
                    style={{
                      padding: '20px 16px',
                      background: isSelected ? `rgba(255, 255, 255, 0.08)` : 'var(--bg-input)',
                      border: `1px solid ${isSelected ? subject.color : 'var(--border-subtle)'}`,
                      borderRadius: '16px',
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.3s ease',
                      boxShadow: isSelected ? `0 4px 20px ${subject.color}20` : 'none'
                    }}
                  >
                    <Icon style={{ fontSize: '2rem', marginBottom: '12px', color: isSelected ? subject.color : 'var(--text-tertiary)' }} />
                    <div style={{ fontWeight: 500, fontSize: '0.85rem', color: isSelected ? 'var(--text-primary)' : 'var(--text-secondary)' }}>
                      {subject.name}
                    </div>
                  </motion.div>
                );
              })}
            </div>
          </div>

          <div>
            <label style={{ display: 'block', marginBottom: '8px', color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
              DEBATE TOPIC
            </label>
            <input
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g. The Ethics of Artificial Intelligence"
              className="premium-input"
              required
            />
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
              <label style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500 }}>
                DIFFICULTY
              </label>
              <span style={{ color: 'var(--primary-light)', fontSize: '0.9rem', fontWeight: 600 }}>
                {difficulty <= 3 ? 'Easy' : difficulty <= 6 ? 'Medium' : difficulty <= 8 ? 'Hard' : 'Expert'}
              </span>
            </div>
            <input
              type="range"
              min="1"
              max="10"
              value={difficulty}
              onChange={(e) => setDifficulty(parseInt(e.target.value))}
              style={{
                width: '100%',
                height: '6px',
                background: 'var(--bg-input)',
                borderRadius: '4px',
                outline: 'none',
                WebkitAppearance: 'none',
                accentColor: 'var(--primary)'
              }}
            />
          </div>

          <motion.button
            type="submit"
            whileHover={{ y: -2 }}
            whileTap={{ y: 1 }}
            className="premium-button"
            style={{ marginTop: '8px' }}
          >
            Enter Arena
          </motion.button>
        </form>
      </motion.div>
    </div>
  );
};

export default SetupScreen;
