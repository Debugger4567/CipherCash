/**
 * HyperspaceJump Component
 * IMAX-level hyperspace transition
 */

import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { useSound } from '../../hooks/useSound';

const HyperspaceJump = ({ onComplete, duration = 2500 }) => {
  const canvasRef = useRef(null);
  const sound = useSound();
  const animationRef = useRef(null);
  const [fps, setFps] = useState(60);
  const fpsRef = useRef({ frameCount: 0, lastUpdate: performance.now() });

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();

    const stars = [];
    const starCount = 420;
    const depth = 1200;

    for (let i = 0; i < starCount; i += 1) {
      stars.push({
        x: (Math.random() - 0.5) * canvas.width,
        y: (Math.random() - 0.5) * canvas.height,
        z: Math.random() * depth,
        pz: Math.random() * depth,
        size: 0.6 + Math.random() * 1.6,
      });
    }

    let speed = 8;
    const maxSpeed = 80;
    const startTime = performance.now();
    let lastTime = startTime;

    sound.init();
    setTimeout(() => sound.windUp(), 120);
    setTimeout(() => sound.whoosh(), 520);

    const animate = (now) => {
      const elapsed = now - startTime;
      const delta = Math.min(32, now - lastTime);
      lastTime = now;

      // FPS calculation
      fpsRef.current.frameCount++;
      if (now - fpsRef.current.lastUpdate > 1000) {
        setFps(fpsRef.current.frameCount);
        fpsRef.current.frameCount = 0;
        fpsRef.current.lastUpdate = now;
      }

      ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      const progress = Math.min(1, elapsed / (duration * 0.6));
      speed = 8 + (maxSpeed - 8) * progress;

      if (elapsed > duration - 700) {
        speed *= 0.85;
      }

      const cx = canvas.width / 2;
      const cy = canvas.height / 2;

      stars.forEach((star) => {
        star.pz = star.z;
        star.z -= speed * (delta / 16);

        if (star.z < 1) {
          star.z = depth;
          star.pz = depth;
          star.x = (Math.random() - 0.5) * canvas.width;
          star.y = (Math.random() - 0.5) * canvas.height;
        }

        const sx = (star.x / star.z) * 700 + cx;
        const sy = (star.y / star.z) * 700 + cy;
        const px = (star.x / star.pz) * 700 + cx;
        const py = (star.y / star.pz) * 700 + cy;

        const alpha = Math.min(1, speed / maxSpeed + 0.2);
        ctx.strokeStyle = `rgba(220, 220, 255, ${alpha})`;
        ctx.lineWidth = star.size;
        ctx.beginPath();
        ctx.moveTo(px, py);
        ctx.lineTo(sx, sy);
        ctx.stroke();
      });

      if (elapsed < duration) {
        animationRef.current = requestAnimationFrame(animate);
      } else {
        sound.landing();
        setTimeout(() => {
          onComplete?.();
        }, 300);
      }
    };

    const handleResize = () => resize();
    window.addEventListener('resize', handleResize);
    animationRef.current = requestAnimationFrame(animate);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [onComplete, duration, sound]);

  return (
    <>
      <canvas ref={canvasRef} className="fixed inset-0 z-50 bg-cc-black" />

      <motion.div
        className="fixed inset-0 z-[51] pointer-events-none"
        style={{
          background:
            'radial-gradient(circle, transparent 20%, rgba(0,0,0,0.8) 80%)',
        }}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5 }}
      />

      {import.meta.env.DEV && (
        <div className="fixed top-4 left-4 z-[52] text-cc-silver-500 text-xs font-mono bg-cc-black/70 px-2 py-1 rounded">
          {fps} FPS
        </div>
      )}
    </>
  );
};

export default HyperspaceJump;
