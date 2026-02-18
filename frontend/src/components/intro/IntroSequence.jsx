/**
 * IntroSequence Component
 * Orchestrates the complete intro experience
 */

import { useState, useEffect } from 'react';
import { useIntroState } from '../../hooks/useIntroState';
import BlackVoid from './BlackVoid';
import TerminalBoot from './TerminalBoot';
import HyperspaceJump from './HyperspaceJump';

const IntroSequence = ({ onComplete }) => {
  const {
    shouldShowFullIntro,
    shouldShowShortIntro,
    markIntroAsSeen,
    username,
    isLoggedIn,
  } = useIntroState();
  const [currentStep, setCurrentStep] = useState('void');
  const [allowSkip, setAllowSkip] = useState(false);
  const [assetsLoaded, setAssetsLoaded] = useState(false);

  const isFullIntro = shouldShowFullIntro();
  const isShortIntro = shouldShowShortIntro();

  // Load assets before showing intro
  useEffect(() => {
    Promise.all([
      document.fonts.ready,
      new Promise(resolve => setTimeout(resolve, 300))
    ]).then(() => setAssetsLoaded(true));
  }, []);

  // Allow skip after 2 seconds
  useEffect(() => {
    const skipTimer = setTimeout(() => setAllowSkip(true), 2000);
    return () => clearTimeout(skipTimer);
  }, []);

  // Keyboard skip handler
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape' && allowSkip && currentStep !== 'void') {
        markIntroAsSeen();
        onComplete?.();
      }
    };

    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [allowSkip, currentStep, markIntroAsSeen, onComplete]);

  useEffect(() => {
    if (!isFullIntro && !isShortIntro) {
      onComplete?.();
    }
  }, [isFullIntro, isShortIntro, onComplete]);

  const handleVoidComplete = () => {
    setCurrentStep('terminal');
  };

  const handleTerminalComplete = () => {
    if (isFullIntro) {
      setCurrentStep('hyperspace');
    } else {
      markIntroAsSeen();
      onComplete?.();
    }
  };

  const handleHyperspaceComplete = () => {
    markIntroAsSeen();
    onComplete?.();
  };

  if (!isFullIntro && !isShortIntro) {
    return null;
  }

  // Show loading state while assets load
  if (!assetsLoaded) {
    return (
      <div className="fixed inset-0 bg-cc-black flex items-center justify-center z-50">
        <div className="text-cc-silver-300 font-mono">Initializing...</div>
      </div>
    );
  }

  return (
    <>
      {allowSkip && currentStep !== 'void' && (
        <div className="fixed bottom-4 right-4 z-[100] text-xs text-cc-silver-500 font-mono">
          Press ESC to skip
        </div>
      )}
      {currentStep === 'void' && (
        <BlackVoid
          onComplete={handleVoidComplete}
          duration={isFullIntro ? 1000 : 500}
        />
      )}

      {currentStep === 'terminal' && (
        <TerminalBoot
          onComplete={handleTerminalComplete}
          isShortVersion={isShortIntro}
          username={username}
          isLoggedIn={isLoggedIn}
        />
      )}

      {currentStep === 'hyperspace' && isFullIntro && (
        <HyperspaceJump onComplete={handleHyperspaceComplete} duration={2500} />
      )}
    </>
  );
};

export default IntroSequence;
