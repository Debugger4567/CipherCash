import React, { useState } from 'react';
import { X } from 'lucide-react';

const SendCoinsModal = ({ isOpen, onClose, recipientAddress = '', recipientName = '' }) => {
  const [amount, setAmount] = useState('');
  const [address, setAddress] = useState(recipientAddress);
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!address || !amount || !password) {
      setError('Please fill in all fields');
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/wallet/send`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${localStorage.getItem('authToken')}`,
          },
          body: JSON.stringify({
            to_address: address,
            amount: parseFloat(amount),
            password,
          }),
        }
      );

      if (!response.ok) {
        throw new Error('Failed to send coins');
      }

      setSuccess(true);
      setTimeout(() => {
        onClose();
        setAmount('');
        setAddress('');
        setPassword('');
        setSuccess(false);
      }, 2000);
    } catch (err) {
      setError(err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
      <div className="bg-cc-slate/95 backdrop-blur-xl border border-cc-silver-800/30 rounded-xl max-w-md w-full mx-4 shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-cc-silver-800/20">
          <h2 className="text-xl font-bold text-white">
            {recipientName ? `Send to ${recipientName}` : 'Send Coins'}
          </h2>
          <button
            onClick={onClose}
            className="text-cc-silver-400 hover:text-white transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {success ? (
            <div className="text-center py-8">
              <div className="text-4xl mb-2">✓</div>
              <p className="text-cc-success font-semibold">Transaction sent successfully!</p>
            </div>
          ) : (
            <>
              {/* Recipient Address */}
              <div>
                <label className="block text-sm text-cc-silver-400 mb-2">
                  Recipient Address
                </label>
                <input
                  type="text"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  placeholder="CC_..."
                  className="w-full px-4 py-2 bg-cc-graphite border border-cc-silver-800/30
                             rounded-lg text-white placeholder-cc-silver-600
                             focus:outline-none focus:border-cc-silver-400
                             focus:ring-1 focus:ring-cc-silver-400/50"
                />
              </div>

              {/* Amount */}
              <div>
                <label className="block text-sm text-cc-silver-400 mb-2">
                  Amount (CC)
                </label>
                <input
                  type="number"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  placeholder="0.00"
                  step="0.01"
                  min="0"
                  className="w-full px-4 py-2 bg-cc-graphite border border-cc-silver-800/30
                             rounded-lg text-white placeholder-cc-silver-600
                             focus:outline-none focus:border-cc-silver-400
                             focus:ring-1 focus:ring-cc-silver-400/50"
                />
              </div>

              {/* Password */}
              <div>
                <label className="block text-sm text-cc-silver-400 mb-2">
                  Password (for verification)
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full px-4 py-2 bg-cc-graphite border border-cc-silver-800/30
                             rounded-lg text-white placeholder-cc-silver-600
                             focus:outline-none focus:border-cc-silver-400
                             focus:ring-1 focus:ring-cc-silver-400/50"
                />
              </div>

              {/* Error */}
              {error && (
                <div className="p-3 bg-cc-error/10 border border-cc-error/30 rounded-lg text-cc-error text-sm">
                  {error}
                </div>
              )}

              {/* Buttons */}
              <div className="flex gap-3 pt-4">
                <button
                  type="button"
                  onClick={onClose}
                  className="flex-1 px-4 py-2 bg-cc-graphite hover:bg-cc-slate
                             text-white rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="flex-1 px-4 py-2 bg-cc-silver-300 hover:bg-cc-silver-200
                             text-cc-black font-semibold rounded-lg transition-colors
                             disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Sending...' : 'Send'}
                </button>
              </div>
            </>
          )}
        </form>
      </div>
    </div>
  );
};

export default SendCoinsModal;
