/**
 * AuthCard Component
 * Glass morphism card for auth forms
 */

import { Card } from '@/components/ui/card';

const AuthCard = ({ children, className = '' }) => {
  return (
    <Card
      className={`
        w-full max-w-md
        bg-cc-slate/80 backdrop-blur-xl
        border border-cc-silver-800/20
        shadow-elevation-2
        rounded-2xl
        p-8
        ${className}
      `}
    >
      {children}
    </Card>
  );
};

export default AuthCard;
