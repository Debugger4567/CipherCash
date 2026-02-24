import React from 'react';

const ReflectiveCard = ({
  children,
  metalness = 1,
  roughness = 0.5,
  color = '#C0C0C0',
  grayscale = 0.15,
  className = '',
}) => {
  return (
    <div
      className={`
        relative overflow-hidden rounded-2xl
        before:absolute before:inset-0 before:-z-10
        before:bg-gradient-to-b before:from-white/10 before:to-transparent
        ${className}
      `}
      style={{
        background: `linear-gradient(135deg, rgba(${
          color === '#C0C0C0' ? '192, 192, 192' : '192, 192, 192'
        }, ${metalness * 0.15}) 0%, rgba(192, 192, 192, ${metalness * 0.05}) 50%, rgba(0, 0, 0, 0.1) 100%)`,
        boxShadow: `
          inset 0 1px 0 rgba(255, 255, 255, 0.3),
          inset 0 -1px 0 rgba(0, 0, 0, 0.5),
          0 4px 6px -1px rgba(0, 0, 0, 0.3),
          0 10px 15px -3px rgba(0, 0, 0, 0.2)
        `,
        filter: `grayscale(${grayscale})`,
      }}
    >
      {/* Shine effect */}
      <div
        className="absolute inset-0 -z-20 opacity-0 hover:opacity-30 transition-opacity duration-300"
        style={{
          background: `radial-gradient(circle at 30% 30%, rgba(255, 255, 255, 0.4), transparent 50%)`,
        }}
      />

      {children}
    </div>
  );
};

export default ReflectiveCard;
