#!/usr/bin/env node

/**
 * CipherCash Dashboard - Mock API Server
 * For development/testing without backend
 * 
 * This file demonstrates the expected API response formats
 * Replace with actual backend calls in services/api.js
 */

// Mock responses for reference
const mockResponses = {
  // Dashboard overview
  dashboard: {
    balance: 10000.00,
    balanceChange: 250.00,
    balanceChangePercent: 2.5,
    walletAddress: 'CC_9AABF9AB325F970D2BC8E4A1D6F3E0C8B7A5D4E2F1C0A9B8',
    stats: {
      totalTransactions: 156,
      networkBlocks: 1042,
      confirmedTransactions: 156,
      networkHealthMs: '<1s',
      uptime: 99.9,
    },
  },

  // Transaction history
  transactions: [
    {
      id: 'tx_1',
      type: 'received', // 'received' | 'sent'
      username: 'Alice',
      walletAddress: 'CC_ALICE123...',
      amount: 50.00,
      timestamp: new Date(Date.now() - 2 * 60000),
      status: 'confirmed', // 'pending' | 'confirmed' | 'failed'
      txHash: '0x1234567890abcdef...',
    },
    {
      id: 'tx_2',
      type: 'sent',
      username: 'Bob',
      walletAddress: 'CC_BOB456...',
      amount: 25.00,
      timestamp: new Date(Date.now() - 60 * 60000),
      status: 'confirmed',
      txHash: '0xfedcba0987654321...',
    },
  ],

  // Chart data for activity graph
  chartData: [
    { date: '1', sent: 150, received: 200 },
    { date: '2', sent: 120, received: 180 },
    { date: '3', sent: 200, received: 250 },
    // ... 27 more days
  ],

  // Contacts
  contacts: [
    {
      id: 'contact_1',
      name: 'Alice',
      walletAddress: 'CC_9AABF9AB325F970D2BC8E4A1D6F3E0C',
      note: 'Work payments',
      lastTransaction: {
        type: 'received',
        amount: 50.00,
        timestamp: new Date(Date.now() - 2 * 60000),
      },
    },
    {
      id: 'contact_2',
      name: 'Bob',
      walletAddress: 'CC_1234567890ABCDEF1234567890ABCDEF',
      note: 'Monthly subscription',
      lastTransaction: {
        type: 'sent',
        amount: 25.00,
        timestamp: new Date(Date.now() - 60 * 60000),
      },
    },
  ],
};

/**
 * API Integration Guide
 * 
 * Replace mock data in Dashboard.jsx with actual API calls:
 */

const apiIntegrationExample = `
import { useEffect, useState } from 'react';

// In src/pages/Dashboard.jsx:

export default function Dashboard() {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch(
        \`\${import.meta.env.VITE_API_URL}/dashboard\`,
        {
          headers: {
            'Authorization': \`Bearer \${localStorage.getItem('authToken')}\`
          }
        }
      );
      
      if (!response.ok) throw new Error('Failed to fetch dashboard data');
      
      const data = await response.json();
      setDashboardData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <DashboardLayout>
      <Navbar username={dashboardData.username} />
      <BalanceHero 
        balance={dashboardData.balance}
        balanceChange={dashboardData.balanceChange}
      />
      {/* ... rest of components */}
    </DashboardLayout>
  );
}
`;

/**
 * Backend Requirements
 * 
 * POST /auth/login
 * POST /auth/register
 * GET  /dashboard
 * GET  /transactions/history
 * GET  /transactions/chart
 * GET  /contacts
 * POST /contacts
 * DELETE /contacts/:id
 * POST /wallet/send
 * GET  /wallet/address
 * GET  /wallet/receive
 */

export { mockResponses, apiIntegrationExample };
