import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import gsap from 'gsap';
import DashboardLayout from '../components/dashboard/DashboardLayout';
import Navbar from '../components/dashboard/Navbar';
import BalanceHero from '../components/dashboard/BalanceHero';
import AddressBar from '../components/dashboard/AddressBar';
import StatsGrid from '../components/dashboard/StatsGrid';
import ActivityGraph from '../components/dashboard/ActivityGraph';
import RecentTransactions from '../components/dashboard/RecentTransactions';
import ContactList from '../components/dashboard/ContactList';
import SendCoinsModal from '../components/dashboard/SendCoinsModal';

const generateMockTransactions = () => {
  return [
    {
      id: '1',
      type: 'received',
      username: 'Alice',
      amount: '50.00',
      timestamp: new Date(Date.now() - 2 * 60000), // 2 minutes ago
    },
    {
      id: '2',
      type: 'sent',
      username: 'Bob',
      amount: '25.00',
      timestamp: new Date(Date.now() - 60 * 60000), // 1 hour ago
    },
    {
      id: '3',
      type: 'received',
      username: 'Charlie',
      amount: '100.00',
      timestamp: new Date(Date.now() - 3 * 60 * 60000), // 3 hours ago
    },
    {
      id: '4',
      type: 'sent',
      username: 'Dave',
      amount: '15.50',
      timestamp: new Date(Date.now() - 5 * 60 * 60000), // 5 hours ago
    },
    {
      id: '5',
      type: 'received',
      username: 'Eve',
      amount: '200.00',
      timestamp: new Date(Date.now() - 24 * 60 * 60000), // 1 day ago
    },
  ];
};

const generateMockContacts = () => {
  return [
    {
      id: '1',
      name: 'Alice',
      address: 'CC_9AABF9AB325F970D2BC8E4A1D6F3E0C',
      lastTransaction: { amount: '50.00', timestamp: new Date(Date.now() - 2 * 60000) },
    },
    {
      id: '2',
      name: 'Bob',
      address: 'CC_1234567890ABCDEF1234567890ABCDEF',
      lastTransaction: { amount: '25.00', timestamp: new Date(Date.now() - 60 * 60000) },
    },
    {
      id: '3',
      name: 'Charlie',
      address: 'CC_5678901234567890ABCDEF1234567890',
      lastTransaction: { amount: '100.00', timestamp: new Date(Date.now() - 3 * 60 * 60000) },
    },
  ];
};

const Dashboard = () => {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [isAdmin, setIsAdmin] = useState(false);
  const [sendModalOpen, setSendModalOpen] = useState(false);
  const [sendModalRecipient, setSendModalRecipient] = useState({ address: '', name: '' });

  // Real data state
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch real dashboard data
  useEffect(() => {
    // Create abort controller for cleanup
    const controller = new AbortController();
    
    const fetchDashboardData = async () => {
      try {
        const authToken = localStorage.getItem('authToken');
        const username = localStorage.getItem('username');

        if (!authToken || !username) {
          navigate('/auth');
          return;
        }

        setUsername(username);

        // Fetch user balance
        const balanceRes = await fetch(
          `${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/wallet/balance`,
          {
            headers: {
              'Authorization': `Bearer ${authToken}`,
              'Content-Type': 'application/json'
            }
          }
        );

        if (!balanceRes.ok) {
          throw new Error('Failed to fetch balance');
        }

        const balanceData = await balanceRes.json();

        // Store user address for calculations
        localStorage.setItem('userAddress', balanceData.address);

        // Fetch transaction history
        const txRes = await fetch(
          `${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/transactions/history`,
          {
            headers: {
              'Authorization': `Bearer ${authToken}`,
              'Content-Type': 'application/json'
            }
          }
        );

        const txData = txRes.ok ? await txRes.json() : { transactions: [] };

        // Fetch blockchain stats
        const statsRes = await fetch(
          `${import.meta.env.VITE_API_URL || 'http://localhost:5000'}/blockchain/stats`,
          {
            headers: {
              'Content-Type': 'application/json'
            }
          }
        );

        const statsData = statsRes.ok ? await statsRes.json() : {};

        // Transform transactions to chart data (30 days)
        const chartData = generateChartDataFromTransactions(txData.transactions || [], balanceData.address);

        // Transform API data to dashboard format
        setDashboardData({
          balance: balanceData.confirmed_balance || 0,
          balanceChange: calculateBalanceChange(txData.transactions || [], balanceData.address),
          walletAddress: balanceData.address || '',
          stats: {
            totalTx: statsData.total_transactions || 0,
            networkBlocks: statsData.total_blocks || 0,
            confirmedTx: statsData.confirmed_transactions || 0,
            networkHealth: '<1s',
          },
          chartData: chartData,
          transactions: formatTransactions(txData.transactions || [], balanceData.address),
          contacts: [], // Contacts would come from a separate API
        });

        setLoading(false);
      } catch (err) {
        // Ignore abort errors
        if (err.name === 'AbortError') {
          return;
        }
        console.error('Error fetching dashboard data:', err);
        setError(err.message);
        setLoading(false);
      }
    };

    fetchDashboardData();
    
    // Cleanup: abort fetch if component unmounts
    return () => controller.abort();
  }, [navigate]);

  // Animation timeline after data loads
  useEffect(() => {
    if (!loading && dashboardData) {
      const timeline = gsap.timeline();
      timeline
        .from('.navbar', { y: -100, opacity: 0, duration: 0.5 })
        .from('.balance-hero', { scale: 0.9, opacity: 0, duration: 0.8 }, '-=0.3')
        .from('.address-bar', { y: 20, opacity: 0, duration: 0.5 }, '-=0.4')
        .from('.stat-card', { y: 20, opacity: 0, duration: 0.5, stagger: 0.1 }, '-=0.3')
        .from('.activity-graph', { y: 20, opacity: 0, duration: 0.5 }, '-=0.3');
    }
  }, [loading, dashboardData]);

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('username');
    localStorage.removeItem('userAddress');
    navigate('/auth');
  };

  const handleSendCoins = (recipient = null) => {
    if (recipient) {
      setSendModalRecipient({ address: recipient.address, name: recipient.name });
    } else {
      setSendModalRecipient({ address: '', name: '' });
    }
    setSendModalOpen(true);
  };

  const handleReceive = () => {
    alert('QR Code feature coming soon!');
  };

  // Show loading state
  if (loading) {
    return (
      <DashboardLayout>
        <div className="min-h-screen flex items-center justify-center">
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-12 h-12 rounded-full border-2 border-cc-silver-300 border-t-transparent animate-spin mb-4" />
            <p className="text-cc-silver-400">Loading your dashboard...</p>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  // Show error state
  if (error) {
    return (
      <DashboardLayout>
        <div className="min-h-screen flex items-center justify-center">
          <div className="text-center">
            <p className="text-cc-error mb-4">Error loading dashboard</p>
            <p className="text-cc-silver-400 mb-6">{error}</p>
            <button
              onClick={() => {
                localStorage.removeItem('authToken');
                localStorage.removeItem('username');
                navigate('/auth');
              }}
              className="px-6 py-2 bg-cc-silver-300 text-cc-black rounded-lg font-semibold"
            >
              Back to Login
            </button>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  // No data
  if (!dashboardData) {
    return (
      <DashboardLayout>
        <div className="min-h-screen flex items-center justify-center">
          <div className="text-center">
            <p className="text-cc-silver-400">No data available</p>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <Navbar
        username={username}
        isAdmin={isAdmin}
        onLogout={handleLogout}
      />

      <div className="container mx-auto px-4 py-8">
        {/* Balance Hero */}
        <BalanceHero
          balance={dashboardData.balance}
          balanceChange={dashboardData.balanceChange}
          onSend={() => handleSendCoins()}
          onReceive={handleReceive}
        />

        {/* Address Bar */}
        <AddressBar
          walletAddress={dashboardData.walletAddress}
          onQR={handleReceive}
        />

        {/* Stats Grid */}
        <StatsGrid stats={dashboardData.stats} />

        {/* Activity Graph */}
        <ActivityGraph chartData={dashboardData.chartData} />

        {/* Transactions + Contacts */}
        <section className="max-w-6xl mx-auto mb-12">
          <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
            <RecentTransactions
              transactions={dashboardData.transactions}
              onViewAll={() => navigate('/wallet')}
              onRowClick={(tx) => console.log('Transaction clicked:', tx)}
            />

            <ContactList
              contacts={dashboardData.contacts}
              onAddContact={() => alert('Add contact feature coming soon!')}
              onSend={handleSendCoins}
            />
          </div>
        </section>
      </div>

      {/* Send Modal */}
      <SendCoinsModal
        isOpen={sendModalOpen}
        onClose={() => setSendModalOpen(false)}
        recipientAddress={sendModalRecipient.address}
        recipientName={sendModalRecipient.name}
      />
    </DashboardLayout>
  );
};

// Helper functions

function formatTransactions(transactions, userAddress) {
  if (!Array.isArray(transactions)) return [];

  return transactions.map((tx) => {
    // Use stable transaction ID (not random)
    const txId = tx.id || tx.hash || tx.tx_hash || `${tx.tx_hash || tx.hash}-${tx.timestamp}`;
    
    // Determine if transaction was sent or received
    const isSent = tx.to_address !== userAddress;
    const otherParty = isSent ? tx.to_address : tx.from_address;
    
    return {
      id: txId,
      type: isSent ? 'sent' : 'received',
      username: otherParty?.substring(0, 8) || 'Unknown',
      amount: (tx.amount || 0).toString(),
      timestamp: new Date(tx.timestamp || Date.now()),
      status: tx.status || 'confirmed',
    };
  }).slice(0, 10); // Recent 10 transactions
}

function generateChartDataFromTransactions(transactions, userAddress) {
  // Group transactions by day for last 30 days
  const data = {};
  
  // Initialize last 30 days
  for (let i = 29; i >= 0; i--) {
    const date = new Date();
    date.setDate(date.getDate() - i);
    const dateStr = (i - 29) * -1 + '';
    data[dateStr] = { date: dateStr, sent: 0, received: 0 };
  }

  // If no transactions, return initialized data
  if (!Array.isArray(transactions) || transactions.length === 0) {
    return Object.values(data);
  }

  // Aggregate transactions by day
  transactions.forEach((tx) => {
    const txDate = new Date(tx.timestamp || Date.now());
    const daysDiff = Math.floor((Date.now() - txDate.getTime()) / (1000 * 60 * 60 * 24));
    
    if (daysDiff >= 0 && daysDiff < 30) {
      const dateStr = (daysDiff - 29) * -1 + '';
      if (data[dateStr]) {
        const amount = tx.amount || 0;
        if (tx.to_address === userAddress) {
          data[dateStr].received += amount;
        } else {
          data[dateStr].sent += amount;
        }
      }
    }
  });

  return Object.values(data);
}

function calculateBalanceChange(transactions, userAddress) {
  if (!Array.isArray(transactions) || transactions.length === 0) return 0;

  // Calculate change in last 7 days
  const sevenDaysAgo = Date.now() - 7 * 24 * 60 * 60 * 1000;
  const recentTxs = transactions.filter(tx => new Date(tx.timestamp || Date.now()).getTime() > sevenDaysAgo);

  let change = 0;
  recentTxs.forEach((tx) => {
    if (tx.to_address === userAddress) {
      change += tx.amount || 0;
    } else {
      change -= tx.amount || 0;
    }
  });

  return change;
}

export default Dashboard;
