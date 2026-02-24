import React, { useEffect, useState } from 'react';

const AnimatedList = ({
  items = [],
  children,
  showGradients = true,
  enableArrowNavigation = false,
  displayScrollbar = false,
}) => {
  const [visibleItems, setVisibleItems] = useState([]);

  useEffect(() => {
    // Stagger entrance animation
    items.forEach((item, idx) => {
      setTimeout(() => {
        setVisibleItems((prev) => [...prev, item]);
      }, idx * 50);
    });
  }, [items]);

  return (
    <div
      className={`
        relative overflow-hidden
        ${displayScrollbar ? 'overflow-y-auto' : ''}
      `}
      style={{
        maxHeight: displayScrollbar ? '500px' : 'auto',
      }}
    >
      {/* Top gradient fade */}
      {showGradients && (
        <div
          className="absolute top-0 left-0 right-0 h-8 bg-gradient-to-b from-cc-slate/50 to-transparent pointer-events-none z-10"
          style={{
            background: 'linear-gradient(to bottom, rgba(26, 26, 26, 0.8), transparent)',
          }}
        />
      )}

      {/* Bottom gradient fade */}
      {showGradients && (
        <div
          className="absolute bottom-0 left-0 right-0 h-8 bg-gradient-to-t from-cc-slate/50 to-transparent pointer-events-none z-10"
          style={{
            background: 'linear-gradient(to top, rgba(26, 26, 26, 0.8), transparent)',
          }}
        />
      )}

      {/* Content */}
      <div className="relative z-0">
        {children
          ? visibleItems.map((item, idx) => (
              <div
                key={idx}
                style={{
                  animation: `slideIn 0.3s ease-out ${idx * 0.05}s both`,
                  opacity: visibleItems.includes(item) ? 1 : 0,
                }}
              >
                {children(item, idx)}
              </div>
            ))
          : null}
      </div>

      <style>{`
        @keyframes slideIn {
          from {
            opacity: 0;
            transform: translateX(-20px);
          }
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }
      `}</style>
    </div>
  );
};

export default AnimatedList;
