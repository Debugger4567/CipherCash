/**
 * ReceiveModal Component
 * Shows QR code and address
 */

import { useState, useEffect, useRef } from 'react';
import { X, Copy, Check } from 'lucide-react';
import QRCode from 'qrcode';
import DecryptedText from '../effects/DecryptedText';

const ReceiveModal = ({ isOpen, onClose, address }) => {
  const [copied, setCopied] = useState(false);
  const canvasRef = useRef(null);

  useEffect(() => {
    if (isOpen && address && canvasRef.current) {
      QRCode.toCanvas(
        canvasRef.current,
        address,
        {
          width: 256,
          margin: 2,
          color: {
            dark: '#000000',
            light: '#FFFFFF',
          },
        },
        (error) => {
          if (error) console.error('QR Code generation failed:', error);
        }
      );
    }
  }, [isOpen, address]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(address);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
      <div className="bg-cc-slate border border-cc-silver-800/30 rounded-2xl p-8 max-w-md w-full relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-cc-silver-400 hover:text-white transition-colors"
        >
          <X className="w-6 h-6" />
        </button>

        <h2 className="text-2xl font-bold text-white mb-6">
          <DecryptedText text="Receive CipherCash" speed={40} />
        </h2>

        <div className="bg-white p-4 rounded-xl mb-6 flex items-center justify-center">
          <canvas ref={canvasRef} />
        </div>

        <div className="bg-cc-graphite/50 rounded-lg p-4 mb-4">
          <p className="text-sm text-cc-silver-400 mb-2">Your Address</p>
          <p className="font-mono text-white text-sm break-all">{address}</p>
        </div>

        <button
          onClick={handleCopy}
          className="w-full py-3 bg-cc-silver-300 hover:bg-cc-silver-200 
                     text-cc-black font-semibold rounded-xl transition-colors
                     flex items-center justify-center gap-2"
        >
          {copied ? (
            <>
              <Check className="w-5 h-5" />
              Copied!
            </>
          ) : (
            <>
              <Copy className="w-5 h-5" />
              Copy Address
            </>
          )}
        </button>

        <p className="text-center text-sm text-cc-silver-500 mt-4">
          Share this address to receive CipherCash
        </p>
      </div>
    </div>
  );
};

export default ReceiveModal;
