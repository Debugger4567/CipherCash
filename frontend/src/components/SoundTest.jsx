/**
 * Sound Effects Test Component
 * Test every sound effect with visual feedback
 */

import { useState } from 'react';
import useSound from '../hooks/useSound';

export const SoundTest = () => {
  const sound = useSound();
  const [playing, setPlaying] = useState(null);
  const [ambientPlaying, setAmbientPlaying] = useState(false);

  const sounds = [
    { name: 'Type Sound', fn: sound.type, description: 'Mechanical keyboard click' },
    { name: 'Beep', fn: sound.beep, description: 'System confirmation beep' },
    { name: 'Cursor', fn: sound.cursor, description: 'Subtle cursor tick' },
    { name: 'Decrypt', fn: sound.decrypt, description: 'Glitch/corruption effect' },
    { name: 'Fade', fn: sound.fade, description: 'Soft whoosh down' },
    { name: 'Wind Up', fn: sound.windUp, description: 'Rising pitch buildup' },
    { name: 'Whoosh', fn: sound.whoosh, description: 'Deep bass hyperspace jump' },
    { name: 'Landing', fn: sound.landing, description: 'Impact thud' },
  ];

  const playSound = (name, fn) => {
    setPlaying(name);
    fn();
    setTimeout(() => setPlaying(null), 1500);
  };

  const toggleAmbient = () => {
    if (ambientPlaying) {
      sound.stopAmbient();
      setAmbientPlaying(false);
    } else {
      sound.ambient(30);
      setAmbientPlaying(true);
    }
  };

  return (
    <div style={{
      padding: '40px',
      maxWidth: '800px',
      margin: '0 auto',
      backgroundColor: '#0f0f1e',
      color: '#00ff00',
      fontFamily: 'monospace',
      minHeight: '100vh'
    }}>
      <h1 style={{ textAlign: 'center', marginBottom: '30px', fontSize: '2.5em' }}>
        🔊 Sound Effects Test
      </h1>

      <p style={{ textAlign: 'center', marginBottom: '30px', opacity: 0.7 }}>
        Audio initialized: <strong>{sound.isInitialized ? '✓ YES' : '✗ NO'}</strong>
        (Click any sound to trigger initialization)
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '30px' }}>
        {sounds.map((s) => (
          <button
            key={s.name}
            onClick={() => playSound(s.name, s.fn)}
            style={{
              padding: '15px',
              backgroundColor: playing === s.name ? '#00ff00' : '#1a1a2e',
              color: playing === s.name ? '#000' : '#00ff00',
              border: '2px solid #00ff00',
              cursor: 'pointer',
              fontSize: '14px',
              fontWeight: 'bold',
              transition: 'all 0.2s',
              transform: playing === s.name ? 'scale(1.05)' : 'scale(1)',
              borderRadius: '4px'
            }}
          >
            <div>{s.name}</div>
            <div style={{ fontSize: '11px', opacity: 0.7, marginTop: '5px' }}>
              {s.description}
            </div>
          </button>
        ))}
      </div>

      <div style={{ marginTop: '30px', paddingTop: '20px', borderTop: '2px solid #00ff00' }}>
        <button
          onClick={toggleAmbient}
          style={{
            width: '100%',
            padding: '20px',
            backgroundColor: ambientPlaying ? '#ff6600' : '#1a1a2e',
            color: ambientPlaying ? '#000' : '#ff6600',
            border: '2px solid #ff6600',
            cursor: 'pointer',
            fontSize: '16px',
            fontWeight: 'bold',
            borderRadius: '4px',
            marginBottom: '20px'
          }}
        >
          {ambientPlaying ? '⏸ Stop Ambient Hum' : '▶ Start Ambient Hum (30s)'}
        </button>

        <div style={{
          padding: '15px',
          backgroundColor: '#1a1a2e',
          border: '1px solid #00ff00',
          borderRadius: '4px',
          fontSize: '12px',
          lineHeight: '1.6',
          opacity: 0.8
        }}>
          <strong>Instructions:</strong>
          <ul style={{ marginTop: '10px', paddingLeft: '20px' }}>
            <li>Click any sound button to play that effect</li>
            <li>Click multiple buttons to layer sounds</li>
            <li>Use "Start Ambient Hum" for background drone</li>
            <li>Open browser DevTools console to see any errors</li>
            <li>All sounds use Web Audio API (no files needed)</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default SoundTest;
