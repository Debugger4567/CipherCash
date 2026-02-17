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

  const isFullIntro = shouldShowFullIntro();
  const isShortIntro = shouldShowShortIntro();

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

  return (
    <>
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
