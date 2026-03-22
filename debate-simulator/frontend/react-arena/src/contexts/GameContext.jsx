import { createContext, useContext, useState, useCallback } from 'react';

const GameContext = createContext();

export const useGame = () => {
  const context = useContext(GameContext);
  if (!context) throw new Error('useGame must be used within GameProvider');
  return context;
};

export const GameProvider = ({ children }) => {
  const [gameState, setGameState] = useState({
    playerName: '',
    level: 1,
    xp: 0,
    xpToNextLevel: 100,
    combo: 0,
    maxCombo: 0,
    rank: 'Novice',
    achievements: [],
    stats: {
      debates: 0,
      wins: 0,
      totalScore: 0,
      argumentsCount: 0,
      perfectScores: 0
    },
    sessionId: null,
    subject: '',
    topic: '',
    difficulty: 'medium',
    isConnected: false
  });

  const [powerups, setPowerups] = useState({
    doubleXp: { available: true, cooldown: 0, active: false },
    hint: { available: true, cooldown: 0, active: false },
    timeFreeze: { available: true, cooldown: 0, active: false },
    shield: { available: true, cooldown: 0, active: false }
  });

  const ranks = ['Novice', 'Apprentice', 'Warrior', 'Veteran', 'Elite', 'Master', 'Grandmaster', 'Legend'];

  const addXP = useCallback((amount) => {
    setGameState(prev => {
      let newXp = prev.xp + amount;
      let newLevel = prev.level;
      let newXPToNext = prev.xpToNextLevel;
      let leveledUp = false;

      while (newXp >= newXPToNext) {
        newXp -= newXPToNext;
        newLevel++;
        newXPToNext = Math.floor(newXPToNext * 1.5);
        leveledUp = true;
      }

      const rankIndex = Math.min(Math.floor((newLevel - 1) / 5), ranks.length - 1);
      
      return {
        ...prev,
        xp: newXp,
        level: newLevel,
        xpToNextLevel: newXPToNext,
        rank: ranks[rankIndex],
        leveledUp
      };
    });
  }, []);

  const updateCombo = useCallback((increase) => {
    setGameState(prev => {
      const newCombo = increase ? prev.combo + 1 : 0;
      return {
        ...prev,
        combo: newCombo,
        maxCombo: Math.max(prev.maxCombo, newCombo)
      };
    });
  }, []);

  const unlockAchievement = useCallback((id) => {
    setGameState(prev => {
      if (prev.achievements.includes(id)) return prev;
      return {
        ...prev,
        achievements: [...prev.achievements, id]
      };
    });
  }, []);

  const updateStats = useCallback((updates) => {
    setGameState(prev => ({
      ...prev,
      stats: {
        ...prev.stats,
        ...updates
      }
    }));
  }, []);

  const activatePowerup = useCallback((type) => {
    setPowerups(prev => ({
      ...prev,
      [type]: { ...prev[type], active: true, available: false, cooldown: 30 }
    }));
    
    setTimeout(() => {
      setPowerups(prev => ({
        ...prev,
        [type]: { ...prev[type], active: false }
      }));
    }, 5000);
  }, []);

  const startDebate = useCallback((playerName, subject, topic, difficulty) => {
    setGameState(prev => ({
      ...prev,
      playerName,
      subject,
      topic,
      difficulty,
      combo: 0,
      sessionId: null
    }));
  }, []);

  const endDebate = useCallback(() => {
    setGameState(prev => ({
      ...prev,
      stats: {
        ...prev.stats,
        debates: prev.stats.debates + 1
      },
      sessionId: null
    }));
  }, []);

  const value = {
    gameState,
    powerups,
    addXP,
    updateCombo,
    unlockAchievement,
    updateStats,
    activatePowerup,
    startDebate,
    endDebate,
    setGameState
  };

  return <GameContext.Provider value={value}>{children}</GameContext.Provider>;
};
