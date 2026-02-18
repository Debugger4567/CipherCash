/**
 * ClickSpark Component
 * Spark animation on click
 */

import { useState } from 'react';

const ClickSpark = ({
  children,
  sparkColor = '#C0C0C0',
  sparkSize = 6,
  sparkRadius = 20,
  sparkCount = 6,
}) => {
  const [sparks, setSparks] = useState([]);

  const handleClick = (event) => {
    const rect = event.currentTarget.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const id = Date.now();

    const newSparks = Array.from({ length: sparkCount }, (_, index) => {
      const angle = (Math.PI * 2 * index) / sparkCount;
      return {
        id: `${id}-${index}`,
        x: x + Math.cos(angle) * sparkRadius,
        y: y + Math.sin(angle) * sparkRadius,
      };
    });

    setSparks((prev) => [...prev, ...newSparks]);

    setTimeout(() => {
      setSparks((prev) => prev.filter((spark) => !newSparks.some((s) => s.id === spark.id)));
    }, 350);
  };

  return (
    <div className="relative" onClick={handleClick}>
      {children}
      {sparks.map((spark) => (
        <span
          key={spark.id}
          className="absolute rounded-full animate-ping"
          style={{
            left: spark.x - sparkSize / 2,
            top: spark.y - sparkSize / 2,
            width: sparkSize,
            height: sparkSize,
            backgroundColor: sparkColor,
            boxShadow: `0 0 12px ${sparkColor}`,
          }}
        />
      ))}
    </div>
  );
};

export default ClickSpark;
