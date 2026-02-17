/**
 * TerminalBoot Component
 * Cyberpunk terminal loading sequence
 */

import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useSound } from '../../hooks/useSound';

const TerminalBoot = ({
  onComplete,
  isShortVersion = false,
  username: providedUsername,
  isLoggedIn = false,
}) => {
  const sound = useSound();
  const [lines, setLines] = useState([]);
  const [currentLine, setCurrentLine] = useState('');
  const [currentLineIndex, setCurrentLineIndex] = useState(0);
  const [showGreeting, setShowGreeting] = useState(false);
  const [showTagline, setShowTagline] = useState(false);
  const [started, setStarted] = useState(false);
  const [pendingStart, setPendingStart] = useState(false);
  const startedRef = useRef(false);
  const typingTimeoutRef = useRef(null);
  const startTimeoutRef = useRef(null);

  const getStoredUsername = () => {
    const candidates = [
      providedUsername,
      localStorage.getItem('username'),
      localStorage.getItem('user_name'),
      localStorage.getItem('user'),
    ];
    const found = candidates.find((value) => value && value.trim());
    return found ? found.trim() : '';
  };

  const username = isShortVersion ? getStoredUsername() : 'UNKNOWN';
  const displayUsername = username || 'Traveler';

  const bootSequence = isShortVersion
    ? [
        { text: '> Syncing chain headers...', delay: 320 },
        { text: '> Verifying proof-of-work...', delay: 360 },
        { text: '> Loading wallet state...', delay: 340 },
      { text: `> Identity: ${displayUsername}`, delay: 300 },
        { text: '> Status: AUTHORIZED', delay: 400 },
      ]
    : [
        { text: '> Breaking encryption...', delay: 300 },
        { text: '> Accessing mainframe...', delay: 400 },
        { text: '> Bypassing security...', delay: 350 },
        { text: '> Identity: UNKNOWN', delay: 300 },
        { text: '> Status: AUTHORIZED', delay: 400 },
      ];

  useEffect(() => {
    if (!started) return undefined;
    const stopAmbient = sound.ambient(15);

    return () => {
      stopAmbient?.();
    };
  }, [sound, started]);

  useEffect(() => {
    const handleStart = (event) => {
      if (startedRef.current) return;
      sound.init();
      if (isShortVersion && isLoggedIn && !username) {
        setPendingStart(true);
        return;
      }
      startedRef.current = true;
      setStarted(true);
    };

    window.addEventListener('click', handleStart);
    window.addEventListener('keydown', handleStart);

    return () => {
      window.removeEventListener('click', handleStart);
      window.removeEventListener('keydown', handleStart);
      if (startTimeoutRef.current) {
        clearTimeout(startTimeoutRef.current);
        startTimeoutRef.current = null;
      }
    };
  }, [sound, isShortVersion, username, isLoggedIn]);

  useEffect(() => {
    if (!pendingStart) return;
    if (!isShortVersion) return;
    if (username) {
      startedRef.current = true;
      setStarted(true);
      setPendingStart(false);
      return;
    }

    if (startTimeoutRef.current) return;
    startTimeoutRef.current = setTimeout(() => {
      startedRef.current = true;
      setStarted(true);
      setPendingStart(false);
      startTimeoutRef.current = null;
    }, 2500);
  }, [pendingStart, isShortVersion, username]);

  const getTypingDelay = (char) => {
    if (char === '.' || char === ',' || char === ':') {
      return 140 + Math.random() * 120;
    }
    if (char === ' ') {
      return 40 + Math.random() * 40;
    }
    return 30 + Math.random() * 60;
  };

  useEffect(() => {
    if (!started) return undefined;
    if (currentLineIndex >= bootSequence.length) {
      const greetingTimer = setTimeout(() => {
        sound.decrypt();
        setShowGreeting(true);
      }, 500);
      return () => clearTimeout(greetingTimer);
    }

    const line = bootSequence[currentLineIndex];
    let charIndex = 0;

    const typeNextChar = () => {
      if (charIndex < line.text.length) {
        const char = line.text[charIndex];
        setCurrentLine((prev) => prev + char);
        sound.type();
        charIndex += 1;
        typingTimeoutRef.current = setTimeout(typeNextChar, getTypingDelay(char));
      } else {
        typingTimeoutRef.current = setTimeout(() => {
          sound.beep();
          setLines((prev) => [...prev, line.text + ' ✓']);
          setCurrentLine('');
          setCurrentLineIndex((prev) => prev + 1);
        }, line.delay);
      }
    };

    const startDelay = setTimeout(typeNextChar, 250);

    return () => {
      clearTimeout(startDelay);
      if (typingTimeoutRef.current) {
        clearTimeout(typingTimeoutRef.current);
      }
    };
  }, [currentLineIndex, sound, started]);

  useEffect(() => {
    if (showGreeting) {
      setTimeout(() => {
        setShowTagline(true);
      }, 800);
    }
  }, [showGreeting]);

  useEffect(() => {
    if (showTagline) {
      setTimeout(() => {
        sound.fade();
        setTimeout(() => {
          onComplete?.();
        }, 500);
      }, isShortVersion ? 800 : 1500);
    }
  }, [showTagline, onComplete, sound, isShortVersion]);

  return (
    <div className="fixed inset-0 bg-cc-black z-50 flex items-center justify-center font-mono text-cc-silver-300">
      {!started && (
        <div className="absolute inset-0 flex items-center justify-center bg-cc-black/90 z-[60]">
          <div className="text-center">
            <div className="text-lg text-cc-silver-300 mb-2">
              {pendingStart ? 'Fetching identity...' : 'Press any key or Click to Start'}
            </div>
            <div className="text-sm text-cc-silver-500">
              {pendingStart ? 'Waiting for secure profile sync' : 'Audio requires a user gesture'}
            </div>
          </div>
        </div>
      )}
      <div className="max-w-2xl w-full px-8">
        <div className="space-y-2 mb-8">
          {lines.map((line, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.2 }}
              className="text-sm tracking-wide"
            >
              {line}
            </motion.div>
          ))}

          {currentLine && (
            <div className="text-sm tracking-wide">
              {currentLine}
              <span className="inline-block w-2 h-4 bg-cc-silver-300 ml-1 animate-terminal-cursor" />
            </div>
          )}
        </div>

        <AnimatePresence>
          {showGreeting && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center mb-4"
            >
              <motion.h1
                className="text-5xl font-bold text-white mb-2"
                initial={{ filter: 'blur(10px)' }}
                animate={{ filter: 'blur(0px)' }}
                transition={{ duration: 0.8 }}
              >
                {isShortVersion ? 'Welcome Back' : 'Greetings, Traveler'}
              </motion.h1>
            </motion.div>
          )}
        </AnimatePresence>

        <AnimatePresence>
          {showTagline && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center"
            >
              <p className="text-xl text-cc-silver-400">
                {isShortVersion
                  ? 'Accessing CipherCash Protocol'
                  : "You've Found CipherCash"}
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default TerminalBoot;
