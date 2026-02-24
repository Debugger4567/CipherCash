import React from 'react';
import CountUp from '../effects/CountUp';
import ReflectiveCard from '../effects/ReflectiveCard';
import ElectricBorder from '../effects/ElectricBorder';

const StatCard = ({ title, value, subtitle, color = 'text-cc-silver-300' }) => {
  return (
    <ReflectiveCard metalness={0.8} roughness={0.6} color="#C0C0C0">
      <ElectricBorder color="#C0C0C0" thickness={1} speed={2}>
        <div className="stat-card bg-cc-slate/50 backdrop-blur-sm p-6 rounded-xl
                        hover:bg-cc-slate/70 transition-all duration-300
                        hover:scale-105">
          <p className="text-sm text-cc-silver-400 mb-2 font-mono">
            {title}
          </p>
          <div className={`text-4xl font-bold ${color} mb-2`}>
            {typeof value === 'number' ? (
              <CountUp from={0} to={value} duration={1.5} separator="," />
            ) : (
              value
            )}
          </div>
          <p className="text-sm text-cc-success">{subtitle}</p>
        </div>
      </ElectricBorder>
    </ReflectiveCard>
  );
};

const StatsGrid = ({ stats }) => {
  return (
    <section className="max-w-6xl mx-auto mb-12">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Transactions"
          value={stats.totalTx}
          subtitle="↑ +12 today"
          color="text-white"
        />
        <StatCard
          title="Network Blocks"
          value={stats.networkBlocks}
          subtitle="↑ +5 today"
          color="text-white"
        />
        <StatCard
          title="Confirmed TX"
          value={`${stats.confirmedTx}/${stats.confirmedTx}`}
          subtitle="✓ 100% confirmed"
          color="text-cc-success"
        />
        <StatCard
          title="Network Health"
          value="<1s"
          subtitle="● Healthy"
          color="text-white"
        />
      </div>
    </section>
  );
};

export default StatsGrid;
