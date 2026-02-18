/**
 * ChromeButton Component
 * Silver/chrome button with glow effect
 */

import { Button } from '@/components/ui/button';
import ElectricBorder from '../effects/ElectricBorder';
import ClickSpark from '../effects/ClickSpark';

const ChromeButton = ({
  children,
  onClick,
  disabled = false,
  loading = false,
  className = '',
  variant = 'primary',
  ...props
}) => {
  const baseStyles =
    variant === 'primary'
      ? 'bg-cc-silver-300 hover:bg-cc-silver-200 text-cc-black font-semibold'
      : 'bg-cc-graphite hover:bg-cc-slate text-white font-medium';

  return (
    <ClickSpark sparkColor="#C0C0C0" sparkSize={6} sparkRadius={20} sparkCount={6}>
      <ElectricBorder
        color="#C0C0C0"
        speed={1.5}
        thickness={2}
        className="rounded-xl"
      >
        <Button
          onClick={onClick}
          disabled={disabled || loading}
          className={`
            w-full py-6 rounded-xl
            ${baseStyles}
            transition-all duration-300
            shadow-lg hover:shadow-xl
            hover:scale-105 active:scale-95
            disabled:opacity-50 disabled:cursor-not-allowed
            ${className}
          `}
          {...props}
        >
          {loading ? (
            <div className="flex items-center gap-2">
              <div className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
              <span>Processing...</span>
            </div>
          ) : (
            children
          )}
        </Button>
      </ElectricBorder>
    </ClickSpark>
  );
};

export default ChromeButton;
