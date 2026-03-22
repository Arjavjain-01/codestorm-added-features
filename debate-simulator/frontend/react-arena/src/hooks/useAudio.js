import { useCallback, useRef } from 'react';

const useAudio = () => {
  const audioContextRef = useRef(null);

  const getAudioContext = useCallback(() => {
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
    }
    return audioContextRef.current;
  }, []);

  const playSound = useCallback((frequency, duration, type = 'sine') => {
    try {
      const ctx = getAudioContext();
      if (ctx.state === 'suspended') ctx.resume();

      const oscillator = ctx.createOscillator();
      const gainNode = ctx.createGain();

      oscillator.connect(gainNode);
      gainNode.connect(ctx.destination);

      oscillator.frequency.value = frequency;
      oscillator.type = type;

      gainNode.gain.setValueAtTime(0.3, ctx.currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + duration);

      oscillator.start(ctx.currentTime);
      oscillator.stop(ctx.currentTime + duration);
    } catch (e) {
      console.error('Audio error:', e);
    }
  }, [getAudioContext]);

  const sounds = useCallback({
    click: () => playSound(800, 0.1, 'sine'),
    hover: () => playSound(600, 0.05, 'sine'),
    success: () => {
      playSound(523.25, 0.2);
      setTimeout(() => playSound(659.25, 0.2), 100);
      setTimeout(() => playSound(783.99, 0.3), 200);
    },
    levelUp: () => {
      [523.25, 659.25, 783.99, 1046.50].forEach((freq, i) => {
        setTimeout(() => playSound(freq, 0.3), i * 150);
      });
    },
    achievement: () => {
      playSound(1046.50, 0.4);
      setTimeout(() => playSound(1318.51, 0.4), 200);
    },
    error: () => playSound(200, 0.3, 'sawtooth'),
    xpGain: () => {
      playSound(880, 0.15);
      setTimeout(() => playSound(1174.66, 0.2), 100);
    },
    combo: () => {
      playSound(660, 0.1);
      setTimeout(() => playSound(880, 0.15), 80);
    },
    powerup: () => {
      playSound(440, 0.2);
      setTimeout(() => playSound(880, 0.3), 150);
      setTimeout(() => playSound(1320, 0.4), 300);
    }
  }, [playSound]);

  return sounds;
};

export default useAudio;
