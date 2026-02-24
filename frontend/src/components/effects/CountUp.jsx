import React, { useEffect, useRef } from 'react';

const CountUp = ({
  from = 0,
  to = 100,
  duration = 1,
  decimals = 0,
  separator = '',
  children,
}) => {
  const [displayValue, setDisplayValue] = React.useState(from);
  const startRef = useRef(null);

  useEffect(() => {
    startRef.current = Date.now();

    const animate = () => {
      const now = Date.now();
      const elapsed = (now - startRef.current) / 1000;
      const progress = Math.min(elapsed / duration, 1);

      const current = from + (to - from) * progress;
      const rounded = parseFloat(current.toFixed(decimals));

      // Add separator
      let formatted = rounded.toString();
      if (separator && decimals === 0) {
        formatted = rounded.toLocaleString('en-US');
      }

      setDisplayValue(formatted);

      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };

    animate();
  }, [from, to, duration, decimals, separator]);

  return <span>{displayValue}</span>;
};

export default CountUp;
