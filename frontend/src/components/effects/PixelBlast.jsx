/**
 * PixelBlast Component
 * Animated pixel field background
 */

import { useEffect, useRef } from 'react';

const hexToRgb = (hex) => {
  const normalized = hex.replace('#', '');
  const bigint = parseInt(normalized.length === 3
    ? normalized.split('').map((c) => c + c).join('')
    : normalized, 16);
  return {
    r: (bigint >> 16) & 255,
    g: (bigint >> 8) & 255,
    b: bigint & 255,
  };
};

const PixelBlast = ({
  variant = 'square',
  pixelSize = 4,
  color = '#B19EEF',
  patternScale = 2,
  patternDensity = 1,
  pixelSizeJitter = 0,
  enableRipples = true,
  rippleSpeed = 0.4,
  rippleThickness = 0.12,
  rippleIntensityScale = 1.5,
  liquid = false,
  liquidStrength = 0.12,
  liquidRadius = 1.2,
  liquidWobbleSpeed = 5,
  speed = 0.5,
  intensityScale = 1.3,
  edgeFade = 0.25,
  transparent = true,
}) => {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');
    const { r, g, b } = hexToRgb(color);

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    const noise = (x, y, t) => {
      return (
        Math.sin(x * 0.12 + t) *
          Math.cos(y * 0.08 - t * 0.8) *
          0.5 +
        0.5
      );
    };

    const render = (time) => {
      const t = time * 0.001 * speed;
      if (!transparent) {
        ctx.fillStyle = 'rgba(0,0,0,0.85)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
      } else {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }

      const step = Math.max(2, pixelSize * patternScale);
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const maxDist = Math.hypot(centerX, centerY);

      for (let y = 0; y < canvas.height; y += step) {
        for (let x = 0; x < canvas.width; x += step) {
          if (Math.random() > patternDensity) continue;
          const baseNoise = noise(x * 0.03, y * 0.03, t * 2);
          let intensity = baseNoise;

          if (enableRipples) {
            const dist = Math.hypot(x - centerX, y - centerY) / maxDist;
            const ripple = Math.sin(dist * 12 - t * rippleSpeed * 6);
            intensity += ripple * rippleThickness * rippleIntensityScale;
          }

          if (liquid) {
            const wobble =
              Math.sin((x + y) * 0.01 + t * liquidWobbleSpeed) *
              liquidStrength;
            intensity += wobble * liquidRadius;
          }

          const edge = distToEdge(x, y, canvas.width, canvas.height);
          const fade = 1 - edge * edgeFade;
          const alpha =
            Math.max(0, Math.min(1, intensity)) * fade * intensityScale;

          if (alpha <= 0) continue;

          const jitter = pixelSizeJitter
            ? (Math.random() - 0.5) * pixelSizeJitter
            : 0;
          const size = Math.max(1, pixelSize + jitter);
          ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${alpha})`;

          if (variant === 'square') {
            ctx.fillRect(x, y, size, size);
          } else {
            ctx.beginPath();
            ctx.arc(x, y, size / 2, 0, Math.PI * 2);
            ctx.fill();
          }
        }
      }

      animationRef.current = requestAnimationFrame(render);
    };

    const distToEdge = (x, y, width, height) => {
      const dx = Math.min(x, width - x) / width;
      const dy = Math.min(y, height - y) / height;
      return 1 - Math.min(dx, dy);
    };

    resize();
    animationRef.current = requestAnimationFrame(render);
    window.addEventListener('resize', resize);

    return () => {
      window.removeEventListener('resize', resize);
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    };
  }, [
    color,
    enableRipples,
    edgeFade,
    liquid,
    liquidRadius,
    liquidStrength,
    liquidWobbleSpeed,
    patternDensity,
    patternScale,
    pixelSize,
    pixelSizeJitter,
    rippleIntensityScale,
    rippleSpeed,
    rippleThickness,
    speed,
    intensityScale,
    transparent,
    variant,
  ]);

  return <canvas ref={canvasRef} className="absolute inset-0 z-0" />;
};

export default PixelBlast;
