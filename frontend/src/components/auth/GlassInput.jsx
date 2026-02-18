/**
 * GlassInput Component
 * Input field with glass effect and focus glow
 */

import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useState } from 'react';

const GlassInput = ({ label, error, rightElement, className = '', ...props }) => {
  const [isFocused, setIsFocused] = useState(false);

  return (
    <div className="space-y-2">
      {label && (
        <Label className="text-cc-silver-300 text-sm font-medium">
          {label}
        </Label>
      )}
      <div className="relative">
        <Input
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          className={`
            w-full px-4 py-3 ${rightElement ? 'pr-12' : ''}
            bg-cc-graphite/50 backdrop-blur-sm
            border-2 transition-all duration-300
            ${
              isFocused
                ? 'border-cc-silver-300 shadow-[0_0_20px_rgba(192,192,192,0.3)]'
                : error
                  ? 'border-cc-error'
                  : 'border-cc-graphite'
            }
            rounded-lg
            text-white placeholder:text-cc-silver-600
            focus:outline-none
            ${error ? 'border-cc-error' : ''}
            ${className}
          `}
          {...props}
        />
        {rightElement && (
          <div className="absolute inset-y-0 right-3 flex items-center">
            {rightElement}
          </div>
        )}
        {isFocused && (
          <div className="absolute inset-0 rounded-lg pointer-events-none">
            <div className="absolute inset-0 rounded-lg bg-cc-silver-300/5" />
          </div>
        )}
      </div>
      {error && <p className="text-cc-error text-sm mt-1">{error}</p>}
    </div>
  );
};

export default GlassInput;
