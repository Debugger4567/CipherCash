import React, { useEffect, useState } from 'react';

const GradientText = ({
  colors = ['#E8E8E8', '#C0C0C0', '#A0A0A0', '#C0C0C0', '#E8E8E8'],
  animationSpeed = 8,
  children,
  className = '',
  showBorder = false,
}) => {
  const [gradient, setGradient] = useState(0);

  useEffect(() => {
    let animationFrame;
    const animate = () => {
      setGradient((prev) => (prev + 0.02) % 100);
      animationFrame = requestAnimationFrame(animate);
    };
    animationFrame = requestAnimationFrame(animate);

    return () => cancelAnimationFrame(animationFrame);
  }, []);

  // Build gradient string
  const colorStops = colors
    .map((color, idx) => {
      const position = (idx / (colors.length - 1)) * 100;
      return `${color} ${position}%`;
    })
    .join(', ');

  const style = {
    background: `linear-gradient(90deg, ${colorStops})`,
    backgroundPosition: `${gradient}% 0`,
    backgroundSize: '200% 100%',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    backgroundClip: 'text',
    animation: `shimmer ${animationSpeed}s linear infinite`,
  };

  return (
    <div
      style={style}
      className={`${className} ${showBorder ? 'border-b-2 border-cc-silver-300' : ''}`}
    >
      {children}
    </div>
  );
};

export default GradientText;
