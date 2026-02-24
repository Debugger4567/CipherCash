import { useState, useMemo } from 'react';
import { useLocation } from 'react-router-dom';
import { Routes, Route, Navigate } from 'react-router-dom';
import IntroSequence from './components/intro/IntroSequence';
import HyperspaceTest from './components/intro/HyperspaceTest';
import SoundTest from './components/SoundTest';
import Auth from './pages/Auth';
import Dashboard from './pages/Dashboard';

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

function App() {
  const [introComplete, setIntroComplete] = useState(false);
  const location = useLocation();
  
  // Check if user is logged in - recompute on every render to get fresh auth state
  const isLoggedIn = (() => {
    try {
      return !!localStorage.getItem('authToken');
    } catch (error) {
      return false;
    }
  })();

  const handleIntroComplete = () => {
    setIntroComplete(true);
  };

  // Show intro only on first visit to root
  const shouldShowIntro =
    !introComplete && location.pathname === '/';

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
