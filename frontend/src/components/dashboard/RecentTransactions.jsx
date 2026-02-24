import React from 'react';
import { formatDistanceToNow } from 'date-fns';
import AnimatedList from '../effects/AnimatedList';
import ClickSpark from '../effects/ClickSpark';
import CountUp from '../effects/CountUp';
import DecryptedText from '../effects/DecryptedText';

const truncateAddress = (address) => {
  if (!address) return '';
  if (address.length <= 20) return address;
  return `${address.slice(0, 10)}...${address.slice(-6)}`;
};

const formatTimeAgo = (timestamp) => {
  try {
    return formatDistanceToNow(new Date(timestamp), { addSuffix: true });
  } catch {
    return 'Recently';
  }
};

const RecentTransactions = ({ transactions, onViewAll, onRowClick }) => {
  if (!transactions || transactions.length === 0) {
    return (
      <div className="bg-cc-slate/50 backdrop-blur-sm border border-cc-silver-800/30 
                      rounded-xl p-12 text-center">
        <p className="text-cc-silver-400">No transactions yet</p>
      </div>
    );
  }

  return (
    <div className="lg:col-span-3">
      <div className="bg-cc-slate/50 backdrop-blur-sm border border-cc-silver-800/30 
                      rounded-xl p-6 h-full">
        <div className="flex items-center justify-between mb-6">
          <DecryptedText
            text="Recent Activity"
            speed={30}
            className="text-xl font-semibold text-white"
          />
          <button
            onClick={onViewAll}
            className="text-cc-silver-400 hover:text-cc-silver-300 
                       transition-colors flex items-center gap-1 text-sm"
          >
            View All →
          </button>
        </div>

        <AnimatedList
          items={transactions}
          showGradients
          enableArrowNavigation
          displayScrollbar
        >
          {(tx, index) => {
            const userAddress = localStorage.getItem('wallet_address') || '';
            const isReceived = tx.to_address === userAddress;
            
            // Get the correct party name
            let otherParty = 'System';
            
            if (isReceived) {
              // Getting coins from someone
              otherParty = tx.from_username || 
                           tx.sender_username || 
                           (tx.from_address === 'CC_SYSTEM_MINER_AUTO' ? 'Mining Reward' : truncateAddress(tx.from_address)) ||
                           'System';
            } else {
              // Sending coins to someone
              otherParty = tx.to_username || 
                           tx.recipient_username || 
                           truncateAddress(tx.to_address) ||
                           'System';
            }
            
            return (
              <ClickSpark
                key={tx.id || tx.transaction_hash || index}
                sparkColor={isReceived ? '#10B981' : '#EF4444'}
              >
                <div
                  className={`
                    p-4 rounded-lg
                    ${isReceived ? 'bg-cc-success/5' : 'bg-cc-error/5'}
                    border ${isReceived ? 'border-cc-success/20' : 'border-cc-error/20'}
                    hover:bg-cc-slate/50 transition-all duration-200
                    cursor-pointer group
                    transaction-row
                  `}
                  style={{ animationDelay: `${index * 0.05}s` }}
                  onClick={() => onRowClick?.(tx)}
                >
                  <div className="flex items-center justify-between gap-4">
                    <div className="flex items-center gap-3 flex-1 min-w-0">
                      <div
                        className={`
                          w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0
                          ${isReceived ? 'bg-cc-success/10' : 'bg-cc-error/10'}
                        `}
                      >
                        <span className="text-xl">
                          {isReceived ? '↓' : '↑'}
                        </span>
                      </div>

                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-white capitalize">
                          {isReceived ? 'Received' : 'Sent'}
                        </p>
                        <p className="text-sm text-cc-silver-400 truncate">
                          {isReceived ? 'from' : 'to'} {otherParty}
                        </p>
                      </div>
                    </div>

                    <div className="text-right flex-shrink-0">
                      <p
                        className={`
                          font-bold text-lg
                          ${isReceived ? 'text-cc-success' : 'text-cc-error'}
                        `}
                      >
                        {isReceived ? '+' : '-'}
                        {parseFloat(tx.amount).toFixed(2)} CC
                      </p>
                      <p className="text-sm text-cc-silver-500">
                        {formatTimeAgo(tx.timestamp)}
                      </p>
                    </div>

                    <div className="opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
                      <span className="text-cc-silver-400">→</span>
                    </div>
                  </div>
                </div>
              </ClickSpark>
            );
          }}
        </AnimatedList>
      </div>
    </div>
  );
};

export default RecentTransactions;
