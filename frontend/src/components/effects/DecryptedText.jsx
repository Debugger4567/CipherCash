/**
 * DecryptedText Component
 * Animated text reveal with scramble effect
 */

import { useEffect, useMemo, useState } from 'react';

const DecryptedText = ({ text, speed = 40 }) => {
  const characters = useMemo(() => 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', []);
  const [output, setOutput] = useState('');

  useEffect(() => {
    let frame = 0;
    let raf = null;

    const tick = () => {
      frame += 1;
      const progress = Math.min(text.length, Math.floor(frame / 2));
      const revealed = text.slice(0, progress);
      const scrambled = text
        .slice(progress)
        .split('')
        .map(() => characters[Math.floor(Math.random() * characters.length)])
        .join('');

      setOutput(revealed + scrambled);

      if (progress < text.length) {
        raf = setTimeout(tick, speed);
      } else {
        setOutput(text);
      }
    };

    tick();
    return () => {
      if (raf) clearTimeout(raf);
    };
  }, [text, speed, characters]);

  return <span className="font-mono tracking-wider">{output}</span>;
};

export default DecryptedText;
