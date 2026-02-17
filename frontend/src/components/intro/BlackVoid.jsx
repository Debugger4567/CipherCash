/**
 * BlackVoid Component
 * Pure black screen - the beginning
 */

import { useEffect } from 'react';
import { motion } from 'framer-motion';

const BlackVoid = ({ onComplete, duration = 1000 }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onComplete?.();
    }, duration);

    return () => clearTimeout(timer);
  }, [onComplete, duration]);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="fixed inset-0 bg-cc-black z-50 flex items-center justify-center"
    />
  );
};

export default BlackVoid;
