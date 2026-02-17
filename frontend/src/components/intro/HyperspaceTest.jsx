/**
 * HyperspaceTest Component
 * Developer replay harness for the hyperspace effect
 */

import { useEffect, useState } from 'react';
import HyperspaceJump from './HyperspaceJump';

const HyperspaceTest = () => {
  const [runKey, setRunKey] = useState(0);

  useEffect(() => {
    const handleKey = (event) => {
      if (event.key.toLowerCase() === 'r') {
        setRunKey((prev) => prev + 1);
      }
    };

    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, []);

  return (
    <div className="fixed inset-0 bg-cc-black">
      <HyperspaceJump key={runKey} onComplete={() => {}} duration={2500} />
      <div className="fixed bottom-6 right-6 z-[60] text-cc-silver-300 text-sm bg-cc-graphite/70 px-3 py-2 rounded-lg">
        Press R to replay
      </div>
    </div>
  );
};

export default HyperspaceTest;
