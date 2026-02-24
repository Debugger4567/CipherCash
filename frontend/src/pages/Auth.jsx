/**
 * Auth Page
 * Unified login and registration page with tab switching
 */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Eye, EyeOff } from 'lucide-react';
import AuthLayout from '../components/auth/AuthLayout';
import AuthCard from '../components/auth/AuthCard';
import GlassInput from '../components/auth/GlassInput';
import ChromeButton from '../components/auth/ChromeButton';
import PasswordStrength from '../components/auth/PasswordStrength';
import RecoveryPhraseModal from '../components/auth/RecoveryPhraseModal';
import DecryptedText from '../components/effects/DecryptedText';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

const Auth = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('login');

  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [showLoginPassword, setShowLoginPassword] = useState(false);
  const [loginLoading, setLoginLoading] = useState(false);
  const [loginError, setLoginError] = useState('');

  const [registerEmail, setRegisterEmail] = useState('');
  const [registerUsername, setRegisterUsername] = useState('');
  const [registerPassword, setRegisterPassword] = useState('');
  const [registerConfirmPassword, setRegisterConfirmPassword] = useState('');
  const [showRegisterPassword, setShowRegisterPassword] = useState(false);
  const [showRegisterConfirmPassword, setShowRegisterConfirmPassword] =
    useState(false);
  const [registerLoading, setRegisterLoading] = useState(false);
  const [registerError, setRegisterError] = useState('');

  const [showRecoveryModal, setShowRecoveryModal] = useState(false);
  const [recoveryPhrase, setRecoveryPhrase] = useState('');

  const [fieldErrors, setFieldErrors] = useState({});

  const validateEmail = (email) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  };

  const validatePassword = (password) => {
    return (
      password.length >= 8 &&
      /[a-z]/.test(password) &&
      /[A-Z]/.test(password) &&
      /[0-9]/.test(password) &&
      /[^a-zA-Z0-9]/.test(password)
    );
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    setFieldErrors({});

    const errors = {};
    if (!validateEmail(loginEmail)) {
      errors.loginEmail = 'Invalid email address';
    }
    if (!loginPassword) {
      errors.loginPassword = 'Password is required';
    }

    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }

    setLoginLoading(true);

    try {
      const response = await axios.post(`${API_URL}/auth/login`, {
        email: loginEmail,
        password: loginPassword,
      });

      const { access_token, username } = response.data;

      localStorage.setItem('authToken', access_token);
      localStorage.setItem('username', username);
      localStorage.setItem(
        'auth_snapshot',
        JSON.stringify({
          token: access_token,
          username,
        })
      );

      setTimeout(() => {
        navigate('/dashboard');
      }, 500);
    } catch (error) {
      const message =
        error?.response?.data?.detail || 'Login failed. Please try again.';
      setLoginError(message);
    } finally {
      setLoginLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setRegisterError('');
    setFieldErrors({});

    const errors = {};

    if (!validateEmail(registerEmail)) {
      errors.registerEmail = 'Invalid email address';
    }

    if (!registerUsername || registerUsername.length < 3) {
      errors.registerUsername = 'Username must be at least 3 characters';
    }

    if (!validatePassword(registerPassword)) {
      errors.registerPassword =
        'Password must be at least 8 characters with uppercase, lowercase, number, and special character';
    }

    if (registerPassword !== registerConfirmPassword) {
      errors.registerConfirmPassword = 'Passwords do not match';
    }

    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }

    setRegisterLoading(true);

    try {
      const response = await axios.post(`${API_URL}/auth/register`, {
        email: registerEmail,
        username: registerUsername,
        password: registerPassword,
      });

      const { access_token, username, recovery_phrase } = response.data;

      localStorage.setItem('authToken', access_token);
      localStorage.setItem('username', username);
      localStorage.setItem(
        'auth_snapshot',
        JSON.stringify({
          token: access_token,
          username,
        })
      );

      setRecoveryPhrase(recovery_phrase);
      setShowRecoveryModal(true);
    } catch (error) {
      const message =
        error?.response?.data?.detail || 'Registration failed. Please try again.';
      setRegisterError(message);
    } finally {
      setRegisterLoading(false);
    }
  };

  const handleRecoveryConfirm = () => {
    navigate('/dashboard');
  };

  return (
    <AuthLayout>
      <AuthCard>
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            <DecryptedText text="CIPHERCASH" speed={40} />
          </h1>
          <p className="text-cc-silver-400 text-sm">
            Elegance in Every Transaction
          </p>
        </div>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-2 bg-cc-graphite/50 p-1 rounded-lg mb-6">
            <TabsTrigger
              value="login"
              className="rounded-md data-[state=active]:bg-cc-silver-300 data-[state=active]:text-cc-black text-cc-silver-400 transition-all"
            >
              Login
            </TabsTrigger>
            <TabsTrigger
              value="register"
              className="rounded-md data-[state=active]:bg-cc-silver-300 data-[state=active]:text-cc-black text-cc-silver-400 transition-all"
            >
              Sign Up
            </TabsTrigger>
          </TabsList>

          <TabsContent value="login">
            <form onSubmit={handleLogin} className="space-y-4">
              <GlassInput
                label="Email"
                type="email"
                placeholder="your@email.com"
                value={loginEmail}
                onChange={(e) => setLoginEmail(e.target.value)}
                error={fieldErrors.loginEmail}
                autoComplete="email"
              />

              <GlassInput
                label="Password"
                type={showLoginPassword ? 'text' : 'password'}
                placeholder="••••••••"
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
                error={fieldErrors.loginPassword}
                autoComplete="current-password"
                rightElement={
                  <button
                    type="button"
                    onClick={() => setShowLoginPassword((prev) => !prev)}
                    className="text-cc-silver-400 hover:text-cc-silver-200 transition-colors"
                    aria-label={showLoginPassword ? 'Hide password' : 'Show password'}
                  >
                    {showLoginPassword ? (
                      <EyeOff className="w-4 h-4" />
                    ) : (
                      <Eye className="w-4 h-4" />
                    )}
                  </button>
                }
              />

              {loginError && (
                <div className="bg-cc-error/10 border border-cc-error/30 rounded-lg p-3 animate-shake">
                  <p className="text-cc-error text-sm">{loginError}</p>
                </div>
              )}

              <ChromeButton
                type="submit"
                loading={loginLoading}
                disabled={loginLoading}
              >
                Sign In →
              </ChromeButton>

              <div className="text-center">
                <button
                  type="button"
                  className="text-cc-silver-400 hover:text-cc-silver-300 text-sm transition-colors disabled:opacity-50"
                  disabled
                  title="Password reset feature coming soon"
                >
                  Forgot password?
                </button>
              </div>
            </form>
          </TabsContent>

          <TabsContent value="register">
            <form onSubmit={handleRegister} className="space-y-4">
              <GlassInput
                label="Email"
                type="email"
                placeholder="your@email.com"
                value={registerEmail}
                onChange={(e) => setRegisterEmail(e.target.value)}
                error={fieldErrors.registerEmail}
                autoComplete="email"
              />

              <GlassInput
                label="Username"
                type="text"
                placeholder="Choose a username"
                value={registerUsername}
                onChange={(e) => setRegisterUsername(e.target.value)}
                error={fieldErrors.registerUsername}
                autoComplete="username"
              />

              <GlassInput
                label="Password"
                type={showRegisterPassword ? 'text' : 'password'}
                placeholder="••••••••"
                value={registerPassword}
                onChange={(e) => setRegisterPassword(e.target.value)}
                error={fieldErrors.registerPassword}
                autoComplete="new-password"
                rightElement={
                  <button
                    type="button"
                    onClick={() => setShowRegisterPassword((prev) => !prev)}
                    className="text-cc-silver-400 hover:text-cc-silver-200 transition-colors"
                    aria-label={showRegisterPassword ? 'Hide password' : 'Show password'}
                  >
                    {showRegisterPassword ? (
                      <EyeOff className="w-4 h-4" />
                    ) : (
                      <Eye className="w-4 h-4" />
                    )}
                  </button>
                }
              />

              {registerPassword && (
                <PasswordStrength password={registerPassword} />
              )}

              <GlassInput
                label="Confirm Password"
                type={showRegisterConfirmPassword ? 'text' : 'password'}
                placeholder="••••••••"
                value={registerConfirmPassword}
                onChange={(e) => setRegisterConfirmPassword(e.target.value)}
                error={fieldErrors.registerConfirmPassword}
                autoComplete="new-password"
                rightElement={
                  <button
                    type="button"
                    onClick={() => setShowRegisterConfirmPassword((prev) => !prev)}
                    className="text-cc-silver-400 hover:text-cc-silver-200 transition-colors"
                    aria-label={
                      showRegisterConfirmPassword ? 'Hide password' : 'Show password'
                    }
                  >
                    {showRegisterConfirmPassword ? (
                      <EyeOff className="w-4 h-4" />
                    ) : (
                      <Eye className="w-4 h-4" />
                    )}
                  </button>
                }
              />

              {registerError && (
                <div className="bg-cc-error/10 border border-cc-error/30 rounded-lg p-3 animate-shake">
                  <p className="text-cc-error text-sm">{registerError}</p>
                </div>
              )}

              <ChromeButton
                type="submit"
                loading={registerLoading}
                disabled={registerLoading}
              >
                Create Account →
              </ChromeButton>
            </form>
          </TabsContent>
        </Tabs>
      </AuthCard>

      <RecoveryPhraseModal
        isOpen={showRecoveryModal}
        onClose={() => {
          // Navigate to dashboard on close (user has seen/stored the recovery phrase)
          setShowRecoveryModal(false);
          navigate('/dashboard');
        }}
        recoveryPhrase={recoveryPhrase}
        onConfirm={handleRecoveryConfirm}
      />
    </AuthLayout>
  );
};

export default Auth;
