import { motion, AnimatePresence } from 'framer-motion';
import { useGame } from '../contexts/GameContext';
import useAudio from '../hooks/useAudio';
import { FaTrophy, FaStar, FaBolt, FaShieldAlt, FaLightbulb, FaClock, FaTimes } from 'react-icons/fa';

const achievements = [
  { id: 'first_argument', name: 'First Blood', icon: '⚔️', description: 'Make your first argument' },
  { id: 'combo_5', name: 'Hot Streak', icon: '🔥', description: 'Reach 5 combo' },
  { id: 'perfect_score', name: 'Perfection', icon: '💎', description: 'Get a perfect score (90+)' },
  { id: 'level_5', name: 'Rising Star', icon: '⭐', description: 'Reach level 5' }
];

const GameHUD = () => {
  const { gameState } = useGame();
  const xpPercent = (gameState.xp / gameState.xpToNextLevel) * 100;

  return (
    <motion.header
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="hud-header"
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '20px 30px',
        background: 'linear-gradient(135deg, rgba(0, 245, 255, 0.1), rgba(255, 0, 255, 0.1))',
        border: '2px solid rgba(0, 245, 255, 0.5)',
        borderRadius: '20px',
        backdropFilter: 'blur(20px)',
        boxShadow: '0 0 30px rgba(0, 245, 255, 0.3), inset 0 0 30px rgba(0, 245, 255, 0.1)',
        marginBottom: '30px'
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
        <motion.div
          animate={{ 
            y: [0, -10, 0],
            rotate: [0, 360]
          }}
          transition={{ 
            y: { duration: 3, repeat: Infinity, ease: 'easeInOut' },
            rotate: { duration: 10, repeat: Infinity, ease: 'linear' }
          }}
          style={{ fontSize: '3rem' }}
        >
          🎮
        </motion.div>
        <h1
          className="gradient-text"
          style={{
            fontFamily: 'Orbitron',
            fontSize: '2rem',
            fontWeight: 900
          }}
        >
          DEBATE ARENA
        </h1>
      </div>

      <div style={{ display: 'flex', gap: '30px', alignItems: 'center' }}>
        <motion.div
          whileHover={{ scale: 1.05 }}
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            padding: '10px 20px',
            background: 'rgba(0, 0, 0, 0.3)',
            border: '1px solid rgba(0, 245, 255, 0.5)',
            borderRadius: '12px',
            minWidth: '120px',
            position: 'relative',
            overflow: 'hidden'
          }}
        >
          <div className="shimmer" style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: '100%'
          }} />
          <span style={{ fontSize: '0.75rem', color: '#a0a0c0', textTransform: 'uppercase', letterSpacing: '2px' }}>
            Level
          </span>
          <span style={{
            fontFamily: 'Orbitron',
            fontSize: '1.5rem',
            fontWeight: 700,
            color: '#00f5ff'
          }}>
            {gameState.level}
          </span>
        </motion.div>

        <div style={{ width: '300px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '5px', fontSize: '0.85rem' }}>
            <span>EXPERIENCE</span>
            <span id="xpText">{gameState.xp} / {gameState.xpToNextLevel} XP</span>
          </div>
          <div style={{
            height: '20px',
            background: 'rgba(0, 0, 0, 0.5)',
            border: '2px solid #ffd700',
            borderRadius: '10px',
            overflow: 'hidden',
            position: 'relative'
          }}>
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${xpPercent}%` }}
              transition={{ duration: 0.5 }}
              style={{
                height: '100%',
                background: 'linear-gradient(90deg, #ffd700, #ffaa00, #ffd700)',
                backgroundSize: '200% auto',
                animation: 'xpFlow 2s linear infinite',
                borderRadius: '10px',
                boxShadow: '0 0 20px rgba(255, 215, 0, 0.5)'
              }}
            />
          </div>
        </div>

        <motion.div
          animate={{ 
            scale: [1, 1.05, 1],
            boxShadow: ['0 0 15px rgba(191, 0, 255, 0.5)', '0 0 25px rgba(191, 0, 255, 0.8)', '0 0 15px rgba(191, 0, 255, 0.5)']
          }}
          transition={{ duration: 2, repeat: Infinity }}
          style={{
            padding: '5px 15px',
            background: 'linear-gradient(135deg, #bf00ff, #ff00ff)',
            borderRadius: '20px',
            fontFamily: 'Orbitron',
            fontWeight: 700,
            fontSize: '0.9rem',
            boxShadow: '0 0 15px rgba(191, 0, 255, 0.5)'
          }}
        >
          {gameState.rank}
        </motion.div>
      </div>
    </motion.header>
  );
};

export const AchievementCard = ({ achievement, unlocked }) => {
  const sounds = useAudio();

  return (
    <motion.div
      whileHover={{ scale: 1.05, y: -5 }}
      style={{
        background: unlocked 
          ? 'linear-gradient(135deg, rgba(255, 215, 0, 0.1), rgba(255, 170, 0, 0.1))'
          : 'rgba(0, 0, 0, 0.4)',
        border: `2px solid ${unlocked ? '#ffd700' : 'rgba(255, 255, 255, 0.1)'}`,
        borderRadius: '12px',
        padding: '15px 10px',
        textAlign: 'center',
        cursor: 'pointer',
        position: 'relative',
        overflow: 'hidden',
        filter: unlocked ? 'none' : 'grayscale(100%)'
      }}
      onClick={() => sounds.click()}
    >
      {unlocked && (
        <motion.span
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          style={{
            position: 'absolute',
            top: '5px',
            right: '5px',
            fontSize: '1rem'
          }}
        >
          ✨
        </motion.span>
      )}
      <div style={{ fontSize: '2rem', marginBottom: '8px' }}>{achievement.icon}</div>
      <div style={{
        fontSize: '0.75rem',
        color: unlocked ? '#ffd700' : '#a0a0c0',
        fontWeight: unlocked ? 600 : 400
      }}>
        {achievement.name}
      </div>
    </motion.div>
  );
};

export const ComboCounter = () => {
  const { gameState } = useGame();
  const multiplier = 1 + gameState.combo * 0.1;

  return (
    <motion.div
      animate={gameState.combo > 0 ? { 
        scale: [1, 1.05, 1],
        boxShadow: ['0 0 30px rgba(255, 102, 0, 0.3)', '0 0 50px rgba(255, 102, 0, 0.6)', '0 0 30px rgba(255, 102, 0, 0.3)']
      } : {}}
      transition={{ duration: 0.5 }}
      style={{
        textAlign: 'center',
        padding: '20px',
        background: 'linear-gradient(135deg, rgba(255, 102, 0, 0.2), rgba(255, 68, 68, 0.2))',
        border: '2px solid #ff6600',
        borderRadius: '15px',
        position: 'relative',
        overflow: 'hidden'
      }}
    >
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
        style={{
          position: 'absolute',
          top: '-50%',
          left: '-50%',
          width: '200%',
          height: '200%',
          background: 'conic-gradient(transparent, #ff6600, transparent 30%)'
        }}
      />
      <div style={{ position: 'relative', zIndex: 1 }}>
        <div style={{ fontSize: '0.85rem', color: '#a0a0c0', textTransform: 'uppercase', letterSpacing: '3px' }}>
          Combo
        </div>
        <motion.div
          key={gameState.combo}
          initial={{ scale: 1.5 }}
          animate={{ scale: 1 }}
          style={{
            fontFamily: 'Orbitron',
            fontSize: '3rem',
            fontWeight: 900,
            background: 'linear-gradient(180deg, #ff6600, #ff4444)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text',
            textShadow: '0 0 30px rgba(255, 102, 0, 0.5)'
          }}
        >
          {gameState.combo}
        </motion.div>
        <div style={{ fontSize: '1.2rem', color: '#ffd700', fontWeight: 700 }}>
          x{multiplier.toFixed(1)}
        </div>
      </div>
    </motion.div>
  );
};

export const PowerUpBar = () => {
  const { powerups, activatePowerup } = useGame();
  const sounds = useAudio();

  const powerupList = [
    { id: 'doubleXp', icon: '2️⃣', name: 'Double XP' },
    { id: 'hint', icon: '💡', name: 'Hint' },
    { id: 'timeFreeze', icon: '⏰', name: 'Extra Time' },
    { id: 'shield', icon: '🛡️', name: 'Protection' }
  ];

  return (
    <div style={{
      display: 'flex',
      gap: '10px',
      padding: '15px',
      background: 'rgba(0, 0, 0, 0.3)',
      borderRadius: '15px',
      marginBottom: '20px'
    }}>
      {powerupList.map((powerup) => (
        <motion.div
          key={powerup.id}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
          onClick={() => {
            if (powerups[powerup.id].available) {
              sounds.powerup();
              activatePowerup(powerup.id);
              // Provide an immediate visual cue that the hint was requested via bubbling or context
              if (powerup.id === 'hint' && window.requestHint) {
                window.requestHint();
              }
            }
          }}
          style={{
            width: '60px',
            height: '60px',
            borderRadius: '12px',
            background: powerups[powerup.id].available 
              ? 'rgba(255, 255, 255, 0.05)' 
              : 'rgba(0, 0, 0, 0.7)',
            border: `2px solid ${powerups[powerup.id].available ? '#ffd700' : 'rgba(255, 255, 255, 0.1)'}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '1.5rem',
            cursor: powerups[powerup.id].available ? 'pointer' : 'not-allowed',
            position: 'relative',
            boxShadow: powerups[powerup.id].available ? '0 0 20px rgba(255, 215, 0, 0.3)' : 'none'
          }}
          title={powerup.name}
        >
          {powerup.icon}
          {powerups[powerup.id].active && (
            <motion.div
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1, repeat: Infinity }}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                background: 'rgba(0, 255, 136, 0.3)',
                borderRadius: '10px'
              }}
            />
          )}
        </motion.div>
      ))}
    </div>
  );
};

export default GameHUD;
