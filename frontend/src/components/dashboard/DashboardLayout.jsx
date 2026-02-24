import Waves from '../effects/Waves';

const DashboardLayout = ({ children }) => {
  return (
    <div className="relative min-h-screen bg-cc-black">
      {/* Background Layer */}
      <div className="fixed inset-0 z-0">
        <Waves
          lineColor="#C0C0C0"
          backgroundColor="#000000"
          waveSpeedX={0.004}
          waveSpeedY={0.002}
          waveAmpX={15}
          waveAmpY={10}
          friction={0.96}
          tension={0.006}
          maxCursorMove={60}
          xGap={18}
          yGap={45}
        />
      </div>

      {/* Content Layer */}
      <div className="relative z-10">{children}</div>
    </div>
  );
};

export default DashboardLayout;
