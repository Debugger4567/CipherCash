/**
 * DotGrid Component
 * Soft dot grid background with subtle interaction
 */

import { useEffect, useRef } from 'react';

const DotGrid = ({
  dotSize = 3,
  gap = 24,
  baseColor = '#1A1A1A',
  activeColor = '#C0C0C0',
  proximity = 120,
}) => {
  const canvasRef = useRef(null);
  const pointerRef = useRef({ x: -9999, y: -9999 });

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (let y = 0; y <= canvas.height; y += gap) {
        for (let x = 0; x <= canvas.width; x += gap) {
          const dx = x - pointerRef.current.x;
          const dy = y - pointerRef.current.y;
          const distance = Math.sqrt(dx * dx + dy * dy);
          const intensity = Math.max(0, (proximity - distance) / proximity);
          const color = intensity > 0 ? activeColor : baseColor;
          const size = dotSize + intensity * 1.5;

          ctx.fillStyle = color;
          ctx.beginPath();
          ctx.arc(x, y, size / 2, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    };

    const handleMove = (event) => {
      pointerRef.current = { x: event.clientX, y: event.clientY };
      draw();
    };

    const handleLeave = () => {
      pointerRef.current = { x: -9999, y: -9999 };
      draw();
    };

    resize();
    draw();

    window.addEventListener('resize', resize);
    window.addEventListener('mousemove', handleMove);
    window.addEventListener('mouseleave', handleLeave);

    return () => {
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', handleMove);
      window.removeEventListener('mouseleave', handleLeave);
    };
  }, [activeColor, baseColor, dotSize, gap, proximity]);

  return (
    <canvas
      ref={canvasRef}
      className="absolute inset-0 z-0 opacity-70"
    />
  );
};

export default DotGrid;
