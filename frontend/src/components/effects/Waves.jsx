/**
 * Waves Component - FIXED
 * Flowing silver lines background
 */

import { useEffect, useRef } from 'react';

const Waves = ({
  lineColor = '#C0C0C0',
  backgroundColor = '#000000',
  waveSpeedX = 0.004,
  waveSpeedY = 0.002,
  waveAmpX = 15,
  waveAmpY = 10,
  friction = 0.96,
  tension = 0.006,
  maxCursorMove = 60,
  xGap = 18,
  yGap = 45,
}) => {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);
  const mouseRef = useRef({ x: window.innerWidth / 2, y: window.innerHeight / 2 });

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    
    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();

    const cols = Math.ceil(canvas.width / xGap) + 1;
    const rows = Math.ceil(canvas.height / yGap) + 1;

    // Initialize points
    const points = [];
    for (let i = 0; i < cols; i++) {
      points[i] = [];
      for (let j = 0; j < rows; j++) {
        points[i][j] = {
          x: i * xGap,
          y: j * yGap,
          baseX: i * xGap,
          baseY: j * yGap,
          vx: 0,
          vy: 0,
        };
      }
    }

    let time = 0;

    const animate = () => {
      time += 0.016;

      // Clear canvas with background color
      ctx.fillStyle = backgroundColor;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Update points
      for (let i = 0; i < cols; i++) {
        for (let j = 0; j < rows; j++) {
          const point = points[i][j];

          // Wave motion
          const waveX = Math.sin(point.baseY * 0.01 + time * waveSpeedX) * waveAmpX;
          const waveY = Math.cos(point.baseX * 0.01 + time * waveSpeedY) * waveAmpY;

          // Mouse influence
          const dx = mouseRef.current.x - point.x;
          const dy = mouseRef.current.y - point.y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < maxCursorMove) {
            const force = (maxCursorMove - dist) / maxCursorMove;
            point.vx += dx * force * tension;
            point.vy += dy * force * tension;
          }

          // Apply forces
          point.vx += (point.baseX + waveX - point.x) * tension;
          point.vy += (point.baseY + waveY - point.y) * tension;

          point.vx *= friction;
          point.vy *= friction;

          point.x += point.vx;
          point.y += point.vy;
        }
      }

      // Draw horizontal lines
      ctx.strokeStyle = lineColor;
      ctx.lineWidth = 2;
      ctx.globalAlpha = 0.5;

      for (let j = 0; j < rows; j++) {
        ctx.beginPath();
        for (let i = 0; i < cols; i++) {
          const point = points[i][j];
          if (i === 0) {
            ctx.moveTo(point.x, point.y);
          } else {
            ctx.lineTo(point.x, point.y);
          }
        }
        ctx.stroke();
      }

      ctx.globalAlpha = 1;

      animationRef.current = requestAnimationFrame(animate);
    };

    const handleMouseMove = (e) => {
      mouseRef.current.x = e.clientX;
      mouseRef.current.y = e.clientY;
    };

    const handleResize = () => {
      resize();
    };

    window.addEventListener('mousemove', handleMouseMove);
    window.addEventListener('resize', handleResize);
    
    animationRef.current = requestAnimationFrame(animate);

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('resize', handleResize);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [lineColor, backgroundColor, waveSpeedX, waveSpeedY, waveAmpX, waveAmpY, friction, tension, maxCursorMove, xGap, yGap]);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 pointer-events-none"
      style={{ 
        zIndex: 0,
        background: '#000000'
      }}
    />
  );
};

export default Waves;
