/**
 * AddContactModal Component
 * Add new contact
 */

import { useState } from 'react';
import { X } from 'lucide-react';
import GlassInput from '../auth/GlassInput';
import ChromeButton from '../auth/ChromeButton';
import DecryptedText from '../effects/DecryptedText';

const AddContactModal = ({ isOpen, onClose, onAdd }) => {
  const [name, setName] = useState('');
  const [address, setAddress] = useState('');
  const [note, setNote] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const existingContacts = JSON.parse(localStorage.getItem('contacts') || '[]');
    
    const newContact = {
      id: Date.now().toString(),
      name,
      address,
      note,
      addedAt: new Date().toISOString(),
    };
    
    existingContacts.push(newContact);
    localStorage.setItem('contacts', JSON.stringify(existingContacts));
    
    onAdd?.(newContact);
    onClose();
    setName('');
    setAddress('');
    setNote('');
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
          <DecryptedText text="Add Contact" speed={40} />
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <GlassInput
            label="Name"
            placeholder="Alice"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />

          <GlassInput
            label="Wallet Address"
            placeholder="CC_..."
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            required
          />

          <GlassInput
            label="Note (optional)"
            placeholder="Friend from college"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />

          <div className="flex gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 py-3 bg-cc-graphite hover:bg-cc-slate 
                         text-white font-semibold rounded-xl transition-colors"
            >
              Cancel
            </button>
            <ChromeButton type="submit" className="flex-1">
              Add Contact
            </ChromeButton>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AddContactModal;
