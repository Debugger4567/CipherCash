import { useState, useMemo } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Routes, Route, Navigate } from 'react-router-dom';
import IntroSequence from './components/intro/IntroSequence';
import HyperspaceTest from './components/intro/HyperspaceTest';
import SoundTest from './components/SoundTest';

const LandingPage = () => (
  <div className="min-h-screen bg-cc-charcoal flex items-center justify-center">
    <div className="text-center">
      <h1 className="text-6xl font-bold text-white mb-4">CIPHERCASH</h1>
      <p className="text-cc-silver-400 text-xl mb-8">
        The Future of Private Payments
      </p>
      <div className="space-x-4">
        <button className="btn-primary">Sign In</button>
        <button className="bg-cc-graphite hover:bg-cc-slate text-white px-6 py-3 rounded-lg">
          Sign Up
        </button>
      </div>
    </div>
  </div>
);

const LoginPage = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (event) => {
    event.preventDefault();
    setStatus('');
    setLoading(true);

    try {
      const response = await axios.post(
        `${import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'}/auth/login`,
        { email, password }
      );
      const token = response.data?.access_token || '';
      const username = response.data?.username || '';
      if (token) {
        localStorage.setItem('token', token);
      }
      if (username) {
        localStorage.setItem('username', username);
      }
      if (token || username) {
        localStorage.setItem(
          'auth_snapshot',
          JSON.stringify({ token, username })
        );
      }
      setStatus('Logged in!');
      if (onLogin) onLogin();
    } catch (error) {
      const message = error?.response?.data?.detail || 'Login failed.';
      setStatus(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-cc-charcoal flex items-center justify-center">
      <div className="w-full max-w-md bg-cc-slate p-8 rounded-2xl shadow-xl text-white">
        <h2 className="text-3xl font-semibold mb-6">Login</h2>
        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm text-cc-silver-400 mb-2">Email</label>
            <input
              className="w-full rounded-lg bg-cc-graphite text-white px-4 py-3 focus:outline-none"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-sm text-cc-silver-400 mb-2">Password</label>
            <input
              className="w-full rounded-lg bg-cc-graphite text-white px-4 py-3 focus:outline-none"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </div>
          <button
            className="btn-primary w-full"
            type="submit"
            disabled={loading}
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
        {status && <div className="mt-4 text-sm text-cc-silver-400">{status}</div>}
      </div>
    </div>
  );
};

const Dashboard = () => (
  <div className="min-h-screen bg-cc-charcoal flex items-center justify-center">
    <div className="text-center text-white">
      <h2 className="text-4xl mb-4">Dashboard</h2>
      <p className="text-cc-silver-400">Dashboard coming soon...</p>
    </div>
  </div>
);

function App() {
  const [introComplete, setIntroComplete] = useState(false);
  const [playIntroAfterLogin, setPlayIntroAfterLogin] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const isLoggedIn = useMemo(() => {
    try {
      return !!localStorage.getItem('token');
    } catch (error) {
      return false;
    }
  }, [introComplete]);

  const handleIntroComplete = () => {
    setIntroComplete(true);
    // If we just logged in, go to dashboard after intro
    if (playIntroAfterLogin) {
      setPlayIntroAfterLogin(false);
      navigate('/dashboard', { replace: true });
    }
  };

  // Only show intro on landing page or after login
  const shouldShowIntro =
    (location.pathname === '/' && !introComplete) ||
    (playIntroAfterLogin && !introComplete);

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
          <Route path="/login" element={<LoginPage onLogin={() => {
            setIntroComplete(false);
            setPlayIntroAfterLogin(true);
          }} />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/sound-test" element={<SoundTest />} />
          <Route path="/hyperspace" element={<HyperspaceTest />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </>
  );
}

export default App;
