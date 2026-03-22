import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import confetti from 'canvas-confetti';
import { GameProvider, useGame } from './contexts/GameContext';
import useAudio from './hooks/useAudio';
import SetupScreen from './components/SetupScreen';
import GameHUD, { AchievementCard, ComboCounter, PowerUpBar } from './components/GameHUD';
import BattleArena from './components/BattleArena';
import { FaTrophy, FaChartLine, FaStar } from 'react-icons/fa';
import './index.css';

const achievements = [
  { id: 'first_argument', name: 'First Blood', icon: '⚔️', description: 'Make your first argument' },
  { id: 'combo_5', name: 'Hot Streak', icon: '🔥', description: 'Reach 5 combo' },
  { id: 'perfect_score', name: 'Perfection', icon: '💎', description: 'Get a perfect score (90+)' },
  { id: 'level_5', name: 'Rising Star', icon: '⭐', description: 'Reach level 5' }
];

const GameContent = () => {
  const { gameState, unlockAchievement } = useGame();
  const sounds = useAudio();
  const [setupData, setSetupData] = useState(null);
  const [showLevelUp, setShowLevelUp] = useState(false);

  const handleStart = (data) => {
    setSetupData(data);
    sounds.success();
  };

  // Check for level up
  useEffect(() => {
    if (gameState.leveledUp) {
      setShowLevelUp(true);
      sounds.levelUp();
      confetti({
        particleCount: 150,
        spread: 80,
        origin: { y: 0.6 },
        colors: ['#6366F1', '#2DD4BF', '#F43F5E']
      });
      const timer = setTimeout(() => setShowLevelUp(false), 3000);
      return () => clearTimeout(timer);
    }
  }, [gameState.leveledUp, sounds]);

  // Check achievements
  useEffect(() => {
    if (gameState.combo === 5) {
      unlockAchievement('combo_5');
    }
    if (gameState.level >= 5) {
      unlockAchievement('level_5');
    }
  }, [gameState.combo, gameState.level, unlockAchievement]);

  if (!setupData) {
    return <SetupScreen onStart={handleStart} />;
  }

  return (
    <div style={{
      minHeight: '100vh',
      position: 'relative',
      padding: '24px',
      overflow: 'hidden'
    }}>
      {/* Premium Animated Background */}
      <div className="animated-bg" />

      <div style={{
        position: 'relative',
        zIndex: 1,
        maxWidth: '1400px',
        margin: '0 auto',
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 48px)',
        gap: '24px'
      }}>
        {/* Header HUD */}
        <GameHUD />

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(250px, 1fr) minmax(600px, 2fr) minmax(250px, 1fr)',
          gap: '24px',
          flex: 1,
          minHeight: 0
        }}>
          {/* Left Panel: Clean Stats & Achievements */}
          <motion.div
            initial={{ x: -50, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 0.5, ease: "easeOut" }}
            className="glass-panel"
            style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '32px', overflowY: 'auto' }}
          >
            <section>
              <h3 style={{
                color: 'var(--text-primary)',
                marginBottom: '16px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '1.2rem'
              }}>
                <FaTrophy style={{ color: 'var(--secondary)' }} /> Achievements
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {achievements.map((achievement) => (
                  <AchievementCard
                    key={achievement.id}
                    achievement={achievement}
                    unlocked={gameState.achievements.includes(achievement.id)}
                  />
                ))}
              </div>
            </section>

            <section>
              <h3 style={{
                color: 'var(--text-primary)',
                marginBottom: '16px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '1.2rem'
              }}>
                <FaChartLine style={{ color: 'var(--primary-light)' }} /> Statistics
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <StatRow label="Debates" value={gameState.stats.debates} />
                <StatRow label="Arguments" value={gameState.stats.argumentsCount} />
                <StatRow label="Max Combo" value={gameState.maxCombo} />
              </div>
            </section>
          </motion.div>

          {/* Center Panel: The Debate Arena (Hero) */}
          <motion.div
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ duration: 0.6, ease: "easeOut" }}
            style={{ display: 'flex', flexDirection: 'column', minHeight: 0 }}
          >
            <BattleArena setupData={setupData} />
          </motion.div>

          {/* Right Panel: Powerups & Leaderboard */}
          <motion.div
            initial={{ x: 50, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 0.5, ease: "easeOut" }}
            className="glass-panel"
            style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '32px', overflowY: 'auto' }}
          >
            <section>
              <h3 style={{
                color: 'var(--text-primary)',
                marginBottom: '16px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '1.2rem'
              }}>
                <FaStar style={{ color: 'var(--accent)' }} /> Power & Combo
              </h3>
              <ComboCounter />
              <div style={{ marginTop: '16px' }}>
                <PowerUpBar />
              </div>
            </section>

            <section>
              <h3 style={{
                color: 'var(--text-primary)',
                marginBottom: '16px',
                fontSize: '1.2rem'
              }}>
                🏆 Leaderboard
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <LeaderboardRow rank={1} name="ProDebater" xp="15,420" />
                <LeaderboardRow rank={2} name="LogicMaster" xp="12,850" />
                <LeaderboardRow rank={3} name="ThinkTank" xp="10,200" />
              </div>
            </section>
          </motion.div>
        </div>
      </div>

      {/* Level Up Modal */}
      <AnimatePresence>
        {showLevelUp && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            style={{
              position: 'fixed',
              top: 0, left: 0, right: 0, bottom: 0,
              background: 'rgba(11, 13, 20, 0.8)',
              backdropFilter: 'blur(8px)',
              zIndex: 2000,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <motion.div
              initial={{ scale: 0.8, y: 50, opacity: 0 }}
              animate={{ scale: 1, y: 0, opacity: 1 }}
              exit={{ scale: 0.8, opacity: 0 }}
              transition={{ type: 'spring', damping: 20 }}
              className="glass-panel-elevated"
              style={{ padding: '48px', textAlign: 'center', minWidth: '400px' }}
            >
              <h1 className="text-gradient-primary" style={{ fontSize: '3rem', marginBottom: '8px' }}>
                LEVEL UP!
              </h1>
              <div style={{ fontSize: '5rem', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '16px' }}>
                {gameState.level}
              </div>
              <div style={{ color: 'var(--secondary)', fontSize: '1.2rem', fontWeight: 600 }}>
                +100 XP Bonus!
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

const StatRow = ({ label, value }) => (
  <div style={{
    display: 'flex', justifyContent: 'space-between', padding: '12px 16px',
    background: 'rgba(255, 255, 255, 0.03)', borderRadius: '12px', border: '1px solid var(--border-subtle)'
  }}>
    <span style={{ color: 'var(--text-secondary)' }}>{label}</span>
    <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{value}</span>
  </div>
);

const LeaderboardRow = ({ rank, name, xp }) => (
  <div style={{
    display: 'flex', alignItems: 'center', gap: '16px', padding: '12px 16px',
    background: 'rgba(255, 255, 255, 0.03)', borderRadius: '12px', border: '1px solid var(--border-subtle)'
  }}>
    <span style={{ fontSize: '1.1rem', fontWeight: 700, color: rank === 1 ? '#FBBF24' : 'var(--text-tertiary)' }}>
      #{rank}
    </span>
    <span style={{ flex: 1, fontWeight: 500, color: 'var(--text-primary)' }}>{name}</span>
    <span style={{ color: 'var(--primary-light)', fontWeight: 600 }}>{xp} XP</span>
  </div>
);

function App() {
  return (
    <GameProvider>
      <GameContent />
    </GameProvider>
  );
}

export default App;
