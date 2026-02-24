import React from 'react';
import ReflectiveCard from '../effects/ReflectiveCard';
import ElectricBorder from '../effects/ElectricBorder';
import ClickSpark from '../effects/ClickSpark';

const truncate = (str, length) => {
  if (str.length <= length) return str;
  return str.substring(0, length) + '...';
};

const formatTimeAgo = (timestamp) => {
  if (!timestamp) return 'now';
  const date = new Date(timestamp);
  const now = new Date();
  const seconds = Math.floor((now - date) / 1000);

  if (seconds < 60) return 'just now';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
};

const ContactList = ({ contacts, onAddContact, onSend }) => {
  return (
    <div className="lg:col-span-2">
      <div className="bg-cc-slate/50 backdrop-blur-sm border border-cc-silver-800/30 
                      rounded-xl p-6">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-semibold text-white">
            Quick Send
          </h3>
          <button
            onClick={onAddContact}
            className="text-cc-silver-400 hover:text-cc-silver-300 
                       transition-colors flex items-center gap-1 text-sm"
          >
            Add +
          </button>
        </div>

        <div className="space-y-3 max-h-[500px] overflow-y-auto">
          {contacts.map((contact) => (
            <ClickSpark key={contact.id} sparkColor="#C0C0C0">
              <ReflectiveCard metalness={0.5} roughness={0.7} color="#C0C0C0">
                <ElectricBorder color="#C0C0C0" thickness={1} speed={2}>
                  <div
                    className="bg-cc-slate/50 p-4 rounded-lg
                               hover:bg-cc-slate/70 transition-all duration-300
                               cursor-pointer group"
                    onClick={() => onSend?.(contact)}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-3 flex-1 min-w-0">
                        <div className="w-10 h-10 rounded-full bg-cc-silver-300 
                                        flex items-center justify-center text-cc-black font-bold flex-shrink-0">
                          {contact.name?.[0]?.toUpperCase() || 'C'}
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="font-medium text-white truncate">{contact.name}</p>
                          <p className="text-xs text-cc-silver-500 font-mono truncate">
                            {truncate(contact.address, 12)}
                          </p>
                        </div>
                      </div>

                      <button
                        className="px-3 py-1 bg-cc-silver-300 hover:bg-cc-silver-200
                                   text-cc-black text-xs font-medium rounded-lg
                                   opacity-0 group-hover:opacity-100
                                   transition-all duration-200 whitespace-nowrap ml-2 flex-shrink-0"
                        onClick={(e) => {
                          e.stopPropagation();
                          onSend?.(contact);
                        }}
                      >
                        Send →
                      </button>
                    </div>

                    {contact.lastTransaction && (
                      <p className="text-xs text-cc-silver-600">
                        Last: {contact.lastTransaction.amount} CC (
                        {formatTimeAgo(contact.lastTransaction.timestamp)})
                      </p>
                    )}
                  </div>
                </ElectricBorder>
              </ReflectiveCard>
            </ClickSpark>
          ))}
        </div>

        <button
          className="w-full mt-4 text-center text-cc-silver-400 
                     hover:text-cc-silver-300 text-sm transition-colors"
        >
          View All Contacts →
        </button>
      </div>
    </div>
  );
};

export default ContactList;
