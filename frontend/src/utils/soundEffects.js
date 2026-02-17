/**
 * Procedural Sound Effects using Web Audio API
 * No external files needed!
 */

import { audioEngine } from './audioEngine';

/**
 * Mechanical keyboard typing sound
 */
export const playTypeSound = () => {
  const osc = audioEngine.createOscillator(170 + Math.random() * 120, 'square');
  const gain = audioEngine.createGain(0);
  const filter = audioEngine.createFilter('lowpass', 2200);
  const clickNoise = audioEngine.createNoise(0.03);
  const clickGain = audioEngine.createGain(0);
  const clickFilter = audioEngine.createFilter('bandpass', 1800);

  osc.connect(filter);
  filter.connect(gain);
  gain.connect(audioEngine.masterGain);

  clickNoise.connect(clickFilter);
  clickFilter.connect(clickGain);
  clickGain.connect(audioEngine.masterGain);

  const now = audioEngine.currentTime;

  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.16, now + 0.004);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.045);

  clickGain.gain.setValueAtTime(0, now);
  clickGain.gain.linearRampToValueAtTime(0.08, now + 0.002);
  clickGain.gain.exponentialRampToValueAtTime(0.01, now + 0.02);

  osc.start(now);
  osc.stop(now + 0.05);
  clickNoise.start(now);
  clickNoise.stop(now + 0.03);
};

/**
 * System confirmation beep
 */
export const playBeepSound = () => {
  const osc = audioEngine.createOscillator(800, 'sine');
  const gain = audioEngine.createGain(0);
  
  osc.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.2, now + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.1);
  
  osc.start(now);
  osc.stop(now + 0.1);
};

/**
 * Cursor blink tick (very subtle)
 */
export const playCursorSound = () => {
  const osc = audioEngine.createOscillator(1200, 'square');
  const gain = audioEngine.createGain(0);
  
  osc.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.05, now + 0.005);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.02);
  
  osc.start(now);
  osc.stop(now + 0.02);
};

/**
 * Decryption/glitch sound (when "Hello, Visitor" appears)
 */
export const playDecryptSound = () => {
  const noise = audioEngine.createNoise(0.3);
  const gain = audioEngine.createGain(0);
  const filter = audioEngine.createFilter('highpass', 2000);
  
  noise.connect(filter);
  filter.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Quick burst of filtered noise
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.1, now + 0.05);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.3);
  
  // Sweep filter frequency
  filter.frequency.setValueAtTime(2000, now);
  filter.frequency.exponentialRampToValueAtTime(200, now + 0.3);
  
  noise.start(now);
  noise.stop(now + 0.3);
};

/**
 * Soft fade/whoosh down
 */
export const playFadeSound = () => {
  const osc = audioEngine.createOscillator(400, 'sine');
  const gain = audioEngine.createGain(0);
  
  osc.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Descending pitch
  osc.frequency.setValueAtTime(400, now);
  osc.frequency.exponentialRampToValueAtTime(100, now + 0.5);
  
  // Fade in and out
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.1, now + 0.1);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.5);
  
  osc.start(now);
  osc.stop(now + 0.5);
};

/**
 * Hyperspace wind-up (rising pitch)
 */
export const playWindUpSound = () => {
  const osc = audioEngine.createOscillator(100, 'sawtooth');
  const gain = audioEngine.createGain(0);
  
  osc.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Rising pitch (dramatic build-up)
  osc.frequency.setValueAtTime(100, now);
  osc.frequency.exponentialRampToValueAtTime(1000, now + 0.5);
  
  // Volume crescendo
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.3, now + 0.5);
  
  osc.start(now);
  osc.stop(now + 0.5);
};

/**
 * Deep bass WHOOSH (hyperspace jump)
 */
export const playWhooshSound = () => {
  // Low frequency oscillator for bass
  const bassOsc = audioEngine.createOscillator(60, 'sine');
  const bassGain = audioEngine.createGain(0);
  
  // Noise for texture
  const noise = audioEngine.createNoise(1.5);
  const noiseGain = audioEngine.createGain(0);
  const filter = audioEngine.createFilter('bandpass', 800);
  
  // Connect bass
  bassOsc.connect(bassGain);
  bassGain.connect(audioEngine.masterGain);
  
  // Connect noise
  noise.connect(filter);
  filter.connect(noiseGain);
  noiseGain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Bass envelope (deep rumble)
  bassGain.gain.setValueAtTime(0, now);
  bassGain.gain.linearRampToValueAtTime(0.5, now + 0.2);
  bassGain.gain.linearRampToValueAtTime(0.3, now + 1.0);
  bassGain.gain.exponentialRampToValueAtTime(0.01, now + 1.5);
  
  // Noise envelope (whooshing air)
  noiseGain.gain.setValueAtTime(0, now);
  noiseGain.gain.linearRampToValueAtTime(0.2, now + 0.1);
  noiseGain.gain.exponentialRampToValueAtTime(0.01, now + 1.5);
  
  // Sweep filter (moving air effect)
  filter.frequency.setValueAtTime(800, now);
  filter.frequency.exponentialRampToValueAtTime(200, now + 1.5);
  
  bassOsc.start(now);
  bassOsc.stop(now + 1.5);
  noise.start(now);
  noise.stop(now + 1.5);
};

/**
 * Landing thud (soft impact)
 */
export const playLandingSound = () => {
  const osc = audioEngine.createOscillator(80, 'sine');
  const gain = audioEngine.createGain(0);
  
  osc.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Sharp attack, quick decay (thump)
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.4, now + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.01, now + 0.2);
  
  // Pitch drops slightly (realistic impact)
  osc.frequency.setValueAtTime(80, now);
  osc.frequency.exponentialRampToValueAtTime(40, now + 0.2);
  
  osc.start(now);
  osc.stop(now + 0.2);
};

/**
 * Ambient hum (continuous background)
 */
export const playAmbientHum = (duration = 10) => {
  const osc1 = audioEngine.createOscillator(60, 'sine');
  const osc2 = audioEngine.createOscillator(61, 'sine'); // Slight detune for chorus
  const gain = audioEngine.createGain(0);
  
  osc1.connect(gain);
  osc2.connect(gain);
  gain.connect(audioEngine.masterGain);
  
  const now = audioEngine.currentTime;
  
  // Very quiet, continuous
  gain.gain.setValueAtTime(0, now);
  gain.gain.linearRampToValueAtTime(0.05, now + 1);
  gain.gain.setValueAtTime(0.05, now + duration - 1);
  gain.gain.linearRampToValueAtTime(0, now + duration);
  
  osc1.start(now);
  osc1.stop(now + duration);
  osc2.start(now);
  osc2.stop(now + duration);
  
  return () => {
    // Return stop function
    gain.gain.cancelScheduledValues(audioEngine.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, audioEngine.currentTime + 0.5);
  };
};

/**
 * Initialize audio on user interaction
 */
export const initAudio = () => {
  audioEngine.init();
  audioEngine.resume();
};
