/**
 * ElectricBorder Component
 * Simple glowing border wrapper
 */

const ElectricBorder = ({
  children,
  color = '#C0C0C0',
  speed = 1.5,
  thickness = 2,
  className = '',
}) => {
  return (
    <div
      className={`relative ${className}`}
      style={{
        boxShadow: `0 0 ${thickness * 6}px ${color}55, 0 0 ${thickness * 2}px ${color}`,
        borderRadius: 'inherit',
        animation: `electricPulse ${2.5 / speed}s ease-in-out infinite`,
      }}
    >
      <style>{`
        @keyframes electricPulse {
          0% { box-shadow: 0 0 ${thickness * 2}px ${color}66, 0 0 ${thickness * 6}px ${color}44; }
          50% { box-shadow: 0 0 ${thickness * 4}px ${color}99, 0 0 ${thickness * 10}px ${color}66; }
          100% { box-shadow: 0 0 ${thickness * 2}px ${color}66, 0 0 ${thickness * 6}px ${color}44; }
        }
      `}</style>
      {children}
    </div>
  );
};

export default ElectricBorder;
