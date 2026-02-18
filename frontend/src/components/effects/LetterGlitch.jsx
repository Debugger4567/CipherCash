/**
 * LetterGlitch Component
 * Subtle animated character field
 */

import { useEffect, useMemo, useState } from 'react';

const buildLines = (rows, cols, characters) => {
  const chars = characters || '01';
  const lines = [];
  for (let row = 0; row < rows; row += 1) {
    let line = '';
    for (let col = 0; col < cols; col += 1) {
      line += chars[Math.floor(Math.random() * chars.length)];
    }
    lines.push(line);
  }
  return lines;
};

const LetterGlitch = ({
  glitchSpeed = 80,
  centerVignette = true,
  outerVignette = true,
  smooth = true,
  characters = '01',
  color = '#C0C0C0',
  opacity = 0.03,
}) => {
  const [lines, setLines] = useState([]);
  const { rows, cols } = useMemo(() => {
    const colsCalc = Math.max(40, Math.floor(window.innerWidth / 14));
    const rowsCalc = Math.max(12, Math.floor(window.innerHeight / 22));
    return { rows: rowsCalc, cols: colsCalc };
  }, []);

  useEffect(() => {
    setLines(buildLines(rows, cols, characters));
    const interval = setInterval(() => {
      setLines(buildLines(rows, cols, characters));
    }, glitchSpeed);
    return () => clearInterval(interval);
  }, [rows, cols, characters, glitchSpeed]);

  return (
    <div className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
      <div
        className={`absolute inset-0 font-mono text-[10px] leading-[14px] tracking-wide ${
          smooth ? 'blur-[0.2px]' : ''
        }`}
        style={{ color, opacity }}
      >
        {lines.map((line, index) => (
          <div key={index}>{line}</div>
        ))}
      </div>

      {centerVignette && (
        <div className="absolute inset-0 bg-[radial-gradient(circle,transparent_45%,rgba(0,0,0,0.6)_100%)]" />
      )}
      {outerVignette && (
        <div className="absolute inset-0 bg-[radial-gradient(circle,transparent_10%,rgba(0,0,0,0.85)_100%)]" />
      )}
    </div>
  );
};

export default LetterGlitch;
