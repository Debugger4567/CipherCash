/**
 * React Hook for Sound Effects Management
 * Handles audio context initialization and sound playback
 */

import { useCallback, useEffect, useMemo, useRef } from 'react';
import {
  playTypeSound,
  playCursorSound,
  playBeepSound,
  playDecryptSound,
  playFadeSound,
  playWindUpSound,
  playWhooshSound,
  playLandingSound,
  playAmbientHum,
  initAudio,
} from '../utils/soundEffects';

export const useSound = () => {
  const audioInitializedRef = useRef(false);
  const ambientStopRef = useRef(null);

  const init = useCallback(() => {
    if (!audioInitializedRef.current) {
      initAudio();
      audioInitializedRef.current = true;
    }
  }, []);

  // Initialize audio on first user interaction
  useEffect(() => {
    const handleUserInteraction = () => {
      init();
      // Remove listeners after first interaction
      document.removeEventListener('click', handleUserInteraction);
      document.removeEventListener('keydown', handleUserInteraction);
      document.removeEventListener('touchstart', handleUserInteraction);
    };

    document.addEventListener('click', handleUserInteraction);
    document.addEventListener('keydown', handleUserInteraction);
    document.addEventListener('touchstart', handleUserInteraction);

    return () => {
      document.removeEventListener('click', handleUserInteraction);
      document.removeEventListener('keydown', handleUserInteraction);
      document.removeEventListener('touchstart', handleUserInteraction);
    };
  }, []);

  // Memoized sound effect callbacks
  const type = useCallback(() => {
    if (audioInitializedRef.current) playTypeSound();
  }, []);

  const beep = useCallback(() => {
    if (audioInitializedRef.current) playBeepSound();
  }, []);

  const cursor = useCallback(() => {
    if (audioInitializedRef.current) playCursorSound();
  }, []);

  const decrypt = useCallback(() => {
    if (audioInitializedRef.current) playDecryptSound();
  }, []);

  const fade = useCallback(() => {
    if (audioInitializedRef.current) playFadeSound();
  }, []);

  const windUp = useCallback(() => {
    if (audioInitializedRef.current) playWindUpSound();
  }, []);

  const whoosh = useCallback(() => {
    if (audioInitializedRef.current) playWhooshSound();
  }, []);

  const landing = useCallback(() => {
    if (audioInitializedRef.current) playLandingSound();
  }, []);

  const ambient = useCallback((duration = 10) => {
    if (audioInitializedRef.current) {
      if (ambientStopRef.current) {
        ambientStopRef.current();
      }
      ambientStopRef.current = playAmbientHum(duration);
      return ambientStopRef.current;
    }
    return null;
  }, []);

  const stopAmbient = useCallback(() => {
    if (ambientStopRef.current) {
      ambientStopRef.current();
      ambientStopRef.current = null;
    }
  }, []);

  // Return all sound methods in an object
  return useMemo(
    () => ({
      init,
      type,
      beep,
      cursor,
      decrypt,
      fade,
      windUp,
      whoosh,
      landing,
      ambient,
      stopAmbient,
      isInitialized: audioInitializedRef.current,
    }),
    [
      init,
      type,
      beep,
      cursor,
      decrypt,
      fade,
      windUp,
      whoosh,
      landing,
      ambient,
      stopAmbient,
    ]
  );
};

export default useSound;
