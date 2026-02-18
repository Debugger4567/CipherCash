import { useState, useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import { Routes, Route, Navigate } from 'react-router-dom';
import IntroSequence from './components/intro/IntroSequence';
import HyperspaceTest from './components/intro/HyperspaceTest';
import SoundTest from './components/SoundTest';
import Auth from './pages/Auth';

const LandingPage = () => (
  <div className="min-h-screen bg-cc-charcoal flex items-center justify-center">
    <div className="text-center">
      <h1 className="text-6xl font-bold text-white mb-4">CIPHERCASH</h1>
      <p className="text-cc-silver-400 text-xl mb-8">
        The Future of Private Payments
      </p>
      <div className="space-x-4">
        <a href="/auth" className="btn-primary inline-block">
          Get Started
        </a>
      </div>
    </div>
  </div>
);

const Dashboard = () => {
  const [showHyperspace, setShowHyperspace] = useState(true);

  const handleHyperspaceComplete = () => {
    setShowHyperspace(false);
  };

  if (showHyperspace) {
    return <HyperspaceTest onComplete={handleHyperspaceComplete} />;
  }

  return (
    <div className="min-h-screen bg-cc-charcoal flex items-center justify-center">
      <div className="text-center text-white">
        <h2 className="text-4xl mb-4">Dashboard</h2>
        <p className="text-cc-silver-400">Dashboard coming soon...</p>
      </div>
    </div>
  );
};

function App() {
  const [introComplete, setIntroComplete] = useState(false);
  const location = useLocation();
  const isLoggedIn = useMemo(() => {
    try {
      return !!localStorage.getItem('token');
    } catch (error) {
      return false;
    }
  }, [introComplete]);

  const handleIntroComplete = () => {
    setIntroComplete(true);
  };

  const shouldShowIntro =
    !introComplete && (location.pathname === '/' || location.pathname === '/auth');

  return (
    <>
      {shouldShowIntro ? (
        <IntroSequence onComplete={handleIntroComplete} />
      ) : (
        <Routes>
          <Route
            path="/"
            element={isLoggedIn ? <Navigate to="/dashboard" replace /> : <LandingPage />}
          />
          <Route path="/auth" element={<Auth />} />
          <Route
            path="/dashboard"
            element={isLoggedIn ? <Dashboard /> : <Navigate to="/auth" replace />}
          />
          <Route path="/sound-test" element={<SoundTest />} />
          <Route path="/hyperspace" element={<HyperspaceTest />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </>
  );
}

export default App;
