import React, { useState } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import ReflectiveCard from '../effects/ReflectiveCard';

const ActivityGraph = ({ chartData }) => {
  const [timeRange, setTimeRange] = useState('30D');

  // Calculate totals
  const totalSent = chartData.reduce((sum, item) => sum + (item.sent || 0), 0);
  const totalReceived = chartData.reduce((sum, item) => sum + (item.received || 0), 0);

  return (
    <section className="activity-graph max-w-6xl mx-auto mb-12">
      <ReflectiveCard metalness={0.6} roughness={0.7} color="#C0C0C0">
        <div className="bg-cc-slate/50 backdrop-blur-sm p-6 rounded-xl">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-white">
              📊 Transaction History (Last 30 Days)
            </h3>
            <div className="flex gap-2">
              {['7D', '30D', 'All'].map((range) => (
                <button
                  key={range}
                  onClick={() => setTimeRange(range)}
                  className={`px-3 py-1 rounded-lg text-sm transition-all ${
                    timeRange === range
                      ? 'bg-cc-silver-300 text-cc-black'
                      : 'bg-cc-graphite text-white hover:bg-cc-slate'
                  }`}
                >
                  {range}
                </button>
              ))}
            </div>
          </div>

          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={chartData}>
              <XAxis
                dataKey="date"
                stroke="#808080"
                style={{ fontSize: '12px' }}
              />
              <YAxis
                stroke="#808080"
                style={{ fontSize: '12px' }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1A1A1A',
                  border: '1px solid #404040',
                  borderRadius: '8px',
                  color: '#E0E0E0',
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="sent"
                stroke="#EF4444"
                strokeWidth={2}
                dot={{ fill: '#EF4444', r: 4 }}
                activeDot={{ r: 6 }}
                name="Sent (CC)"
              />
              <Line
                type="monotone"
                dataKey="received"
                stroke="#10B981"
                strokeWidth={2}
                dot={{ fill: '#10B981', r: 4 }}
                activeDot={{ r: 6 }}
                name="Received (CC)"
              />
            </LineChart>
          </ResponsiveContainer>

          <div className="flex items-center justify-center gap-6 mt-4 text-sm flex-wrap">
            <div className="flex items-center gap-2">
              <div className="w-4 h-0.5 bg-cc-error" />
              <span className="text-cc-silver-400">
                Sent: {totalSent.toLocaleString('en-US', { maximumFractionDigits: 2 })} CC
              </span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-4 h-0.5 bg-cc-success" />
              <span className="text-cc-silver-400">
                Received: {totalReceived.toLocaleString('en-US', { maximumFractionDigits: 2 })} CC
              </span>
            </div>
          </div>
        </div>
      </ReflectiveCard>
    </section>
  );
};

export default ActivityGraph;
