/**
 * PasswordStrength Component
 * Visual password strength meter
 */

import { useMemo } from 'react';

const PasswordStrength = ({ password }) => {
  const strength = useMemo(() => {
    if (!password) return { level: 0, label: '', color: '' };

    let score = 0;

    if (password.length >= 8) score += 1;
    if (password.length >= 12) score += 1;

    if (/[a-z]/.test(password)) score += 1;
    if (/[A-Z]/.test(password)) score += 1;
    if (/[0-9]/.test(password)) score += 1;
    if (/[^a-zA-Z0-9]/.test(password)) score += 1;

    if (score <= 2) return { level: 1, label: 'Weak', color: 'bg-cc-error' };
    if (score <= 4) return { level: 2, label: 'Medium', color: 'bg-cc-warning' };
    return { level: 3, label: 'Strong', color: 'bg-cc-success' };
  }, [password]);

  if (!password) return null;

  return (
    <div className="space-y-2">
      <div className="flex gap-1">
        {[1, 2, 3].map((level) => (
          <div
            key={level}
            className={`h-1 flex-1 rounded-full transition-all duration-300 ${
              level <= strength.level ? strength.color : 'bg-cc-graphite'
            }`}
          />
        ))}
      </div>
      <p className={`text-xs ${strength.color.replace('bg-', 'text-')}`}>
        Password strength: {strength.label}
      </p>
    </div>
  );
};

export default PasswordStrength;
