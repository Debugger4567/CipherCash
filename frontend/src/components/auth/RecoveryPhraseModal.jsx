/**
 * RecoveryPhraseModal Component
 * Shows recovery phrase after successful registration
 */

import { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import ChromeButton from './ChromeButton';
import { Copy, Check } from 'lucide-react';

const RecoveryPhraseModal = ({ isOpen, onClose, recoveryPhrase, onConfirm }) => {
  const [copied, setCopied] = useState(false);
  const [confirmed, setConfirmed] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(recoveryPhrase || '');
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleConfirm = () => {
    setConfirmed(true);
    setTimeout(() => {
      onConfirm?.();
      onClose?.();
    }, 500);
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="bg-cc-slate border-cc-silver-800/20 max-w-md">
        <DialogHeader>
          <DialogTitle className="text-white text-2xl font-bold flex items-center gap-2">
            ⚠️ Save Your Recovery Phrase
          </DialogTitle>
          <DialogDescription className="text-cc-silver-400">
            This is the ONLY way to recover your account if you forget your password.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="relative">
            <div className="bg-cc-graphite/50 backdrop-blur-sm border border-cc-silver-800/30 rounded-lg p-4">
              <div className="grid grid-cols-3 gap-2 font-mono text-sm text-cc-silver-300">
                {recoveryPhrase?.split(' ').map((word, index) => (
                  <div key={index} className="flex items-center gap-2">
                    <span className="text-cc-silver-600 text-xs">{index + 1}.</span>
                    <span className="text-white font-medium">{word}</span>
                  </div>
                ))}
              </div>
            </div>

            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 p-2 bg-cc-graphite hover:bg-cc-slate rounded-lg transition-colors"
            >
              {copied ? (
                <Check className="w-4 h-4 text-cc-success" />
              ) : (
                <Copy className="w-4 h-4 text-cc-silver-400" />
              )}
            </button>
          </div>

          <div className="bg-cc-error/10 border border-cc-error/30 rounded-lg p-4">
            <p className="text-cc-error text-sm font-medium">
              ⚠️ Warning: We cannot recover this phrase for you!
            </p>
            <p className="text-cc-silver-400 text-xs mt-2">
              Write it down and store it somewhere safe. Never share it with anyone.
            </p>
          </div>

          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={confirmed}
              onChange={(e) => setConfirmed(e.target.checked)}
              className="w-5 h-5 rounded border-cc-silver-600 bg-cc-graphite checked:bg-cc-silver-300 cursor-pointer"
            />
            <span className="text-sm text-cc-silver-300">
              I have saved my recovery phrase in a safe place
            </span>
          </label>

          <ChromeButton
            onClick={handleConfirm}
            disabled={!confirmed}
            className="w-full"
          >
            Continue to Dashboard →
          </ChromeButton>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default RecoveryPhraseModal;
