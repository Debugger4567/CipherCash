import React from 'react';
import CountUp from '../effects/CountUp';
import GradientText from '../effects/GradientText';
import ReflectiveCard from '../effects/ReflectiveCard';
import ElectricBorder from '../effects/ElectricBorder';
import ClickSpark from '../effects/ClickSpark';

const BalanceHero = ({ balance, balanceChange, onSend, onReceive }) => {
  return (
    <section className="balance-hero py-16">
      <ReflectiveCard
        metalness={1}
        roughness={0.5}
        color="#C0C0C0"
        grayscale={0.15}
        className="max-w-4xl mx-auto text-center p-12"
      >
        {/* Balance Number */}
        <div className="mb-4">
          <GradientText
            colors={['#E8E8E8', '#C0C0C0', '#A0A0A0', '#C0C0C0', '#E8E8E8']}
            animationSpeed={8}
            showBorder={false}
            className="text-[120px] font-bold leading-none tracking-tighter"
          >
            <CountUp
              from={0}
              to={balance}
              duration={2}
              decimals={2}
              separator=","
            />
          </GradientText>
        </div>

        {/* Currency Label */}
        <div className="mb-6">
          <div className="text-2xl tracking-[0.3em] text-cc-silver-400 font-mono">
            CIPHERCASH
          </div>
        </div>

        {/* Balance Change */}
        <div className="mb-8 text-cc-success text-lg flex items-center justify-center gap-2">
          <span className="text-2xl">↑</span>
          <CountUp from={0} to={balanceChange} duration={1.5} decimals={2} />
          <span>CC (+2.5%) this week</span>
        </div>

        {/* Quick Actions */}
        <div className="flex items-center justify-center gap-6">
          <ClickSpark sparkColor="#C0C0C0" sparkCount={8}>
            <ElectricBorder color="#C0C0C0" speed={1.5} thickness={2}>
              <button
                onClick={onSend}
                className="px-8 py-4 bg-cc-silver-300 hover:bg-cc-silver-200 
                           text-cc-black font-semibold rounded-xl
                           transition-all duration-300 hover:scale-105 active:scale-95"
              >
                ⚡ Send Coins →
              </button>
            </ElectricBorder>
          </ClickSpark>

          <ClickSpark sparkColor="#C0C0C0" sparkCount={8}>
            <ElectricBorder color="#C0C0C0" speed={1.5} thickness={2}>
              <button
                onClick={onReceive}
                className="px-8 py-4 bg-cc-graphite hover:bg-cc-slate 
                           text-white font-semibold rounded-xl
                           transition-all duration-300 hover:scale-105 active:scale-95"
              >
                📥 Receive ↓
              </button>
            </ElectricBorder>
          </ClickSpark>
        </div>
      </ReflectiveCard>
    </section>
  );
};

export default BalanceHero;
