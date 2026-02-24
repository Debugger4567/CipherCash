import React, { useState } from 'react';
import { Copy, Check } from 'lucide-react';
import ClickSpark from '../effects/ClickSpark';

const truncateMiddle = (str, length) => {
  if (str.length <= length) return str;
  const half = Math.floor(length / 2);
  return str.substring(0, half) + '...' + str.substring(str.length - half);
};

const AddressBar = ({ walletAddress, onQR }) => {
  const [copied, setCopied] = useState(false);

  const copyAddress = () => {
    navigator.clipboard.writeText(walletAddress);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <section className="address-bar max-w-4xl mx-auto mb-8">
      <div className="bg-cc-slate/50 backdrop-blur-sm border border-cc-silver-800/30 
                      rounded-xl p-4 flex items-center justify-between">
        <div>
          <p className="text-sm text-cc-silver-400 mb-1">Your Wallet Address</p>
          <p className="font-mono text-cc-silver-300 text-sm md:text-base">
            {truncateMiddle(walletAddress, 40)}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <ClickSpark sparkColor={copied ? '#10B981' : '#C0C0C0'}>
            <button
              onClick={copyAddress}
              className="px-4 py-2 bg-cc-graphite hover:bg-cc-slate 
                         rounded-lg transition-colors flex items-center gap-2 whitespace-nowrap"
            >
              {copied ? (
                <>
                  <Check className="w-4 h-4 text-cc-success" />
                  <span className="text-sm text-cc-success">Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4" />
                  <span className="text-sm">Copy</span>
                </>
              )}
            </button>
          </ClickSpark>

          <ClickSpark sparkColor="#C0C0C0">
            <button
              onClick={onQR}
              className="px-4 py-2 bg-cc-graphite hover:bg-cc-slate 
                         rounded-lg transition-colors whitespace-nowrap"
            >
              📱 QR
            </button>
          </ClickSpark>
        </div>
      </div>
    </section>
  );
};

export default AddressBar;
