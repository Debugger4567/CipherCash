/**
 * Web Audio API Engine
 * Generates procedural sound effects without external files
 */

class AudioEngine {
  constructor() {
    this.context = null;
    this.masterGain = null;
    this.initialized = false;
  }

  /**
   * Initialize audio context (call on user interaction)
   */
  init() {
    if (this.initialized) return;

    this.context = new (window.AudioContext || window.webkitAudioContext)();
    this.masterGain = this.context.createGain();
    this.masterGain.gain.value = 0.3; // Master volume (30%)
    this.masterGain.connect(this.context.destination);
    
    this.initialized = true;
    console.log('🔊 Audio Engine initialized');
  }

  /**
   * Create oscillator (tone generator)
   */
  createOscillator(frequency, type = 'sine') {
    if (!this.initialized) this.init();
    
    const osc = this.context.createOscillator();
    osc.type = type; // 'sine', 'square', 'sawtooth', 'triangle'
    osc.frequency.value = frequency;
    return osc;
  }

  /**
   * Create gain node (volume control)
   */
  createGain(initialValue = 1) {
    if (!this.initialized) this.init();
    
    const gain = this.context.createGain();
    gain.gain.value = initialValue;
    return gain;
  }

  /**
   * Create filter (tone shaping)
   */
  createFilter(type = 'lowpass', frequency = 1000) {
    if (!this.initialized) this.init();
    
    const filter = this.context.createBiquadFilter();
    filter.type = type;
    filter.frequency.value = frequency;
    return filter;
  }

  /**
   * Create noise generator (white noise)
   */
  createNoise(duration = 1) {
    if (!this.initialized) this.init();
    
    const bufferSize = this.context.sampleRate * duration;
    const buffer = this.context.createBuffer(1, bufferSize, this.context.sampleRate);
    const data = buffer.getChannelData(0);
    
    for (let i = 0; i < bufferSize; i++) {
      data[i] = Math.random() * 2 - 1; // Random values between -1 and 1
    }
    
    const noise = this.context.createBufferSource();
    noise.buffer = buffer;
    return noise;
  }

  /**
   * Get current time
   */
  get currentTime() {
    return this.context?.currentTime || 0;
  }

  /**
   * Resume context (for browsers that suspend audio)
   */
  resume() {
    if (this.context?.state === 'suspended') {
      this.context.resume();
    }
  }
}

// Singleton instance
export const audioEngine = new AudioEngine();
