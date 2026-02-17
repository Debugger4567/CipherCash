/**
 * useIntroState Hook
 * Manages intro sequence state and user preferences
 */

import { useState, useEffect } from 'react';
import axios from 'axios';

const STORAGE_KEY = 'ciphercash_intro_seen';
const USERNAME_KEY = 'username';
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
const TOKEN_KEYS = [
  'token',
  'access_token',
  'accessToken',
  'cc_token',
  'ciphercash_token',
];
const AUTH_PAYLOAD_KEYS = ['auth', 'session', 'ciphercash_auth', 'user', 'auth_snapshot'];

const getStoredAuth = () => {
  let token = '';
  let username = '';

  const readFromStorage = (storage, key) => {
    try {
      return storage.getItem(key);
    } catch (error) {
      return null;
    }
  };

  const storages = [localStorage, sessionStorage];

  storages.forEach((storage) => {
    TOKEN_KEYS.forEach((key) => {
      if (token) return;
      const value = readFromStorage(storage, key);
      if (value) token = value;
    });

    AUTH_PAYLOAD_KEYS.forEach((key) => {
      const raw = readFromStorage(storage, key);
      if (!raw || (!raw.startsWith('{') && !raw.startsWith('"{'))) return;
      try {
        const parsed = JSON.parse(raw);
        if (!token) token = parsed.access_token || parsed.token || '';
        if (!username) username = parsed.username || parsed.user?.username || '';
      } catch (error) {
        // ignore parsing errors
      }
    });
  });

  let storedUsername = localStorage.getItem(USERNAME_KEY) || username;

  const snapshotRaw = localStorage.getItem('auth_snapshot');
  if (snapshotRaw) {
    try {
      const snapshot = JSON.parse(snapshotRaw);
      if (snapshot?.token && token && snapshot.token === token) {
        storedUsername = snapshot.username || storedUsername;
      } else if (snapshot?.token && token && snapshot.token !== token) {
        storedUsername = '';
      }
    } catch (error) {
      // ignore parsing errors
    }
  }

  return { token, storedUsername };
};

export const useIntroState = () => {
  const [hasSeenIntro, setHasSeenIntro] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [loading, setLoading] = useState(true);
  const [username, setUsername] = useState('');

  useEffect(() => {
    const introSeen = localStorage.getItem(STORAGE_KEY) === 'true';
    const { token, storedUsername } = getStoredAuth();
    const loggedIn = !!token;

    setHasSeenIntro(introSeen);
    setIsLoggedIn(loggedIn);
    setUsername(storedUsername);

    const fetchUsername = async () => {
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const response = await axios.get(`${API_URL}/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
        });

        const fetchedUsername = response.data?.username || '';
        if (fetchedUsername) {
          localStorage.setItem(USERNAME_KEY, fetchedUsername);
          setUsername(fetchedUsername);
        }
      } catch (error) {
        const status = error?.response?.status;
        if (status === 401 || status === 403) {
          setIsLoggedIn(false);
        }
      } finally {
        setLoading(false);
      }
    };

    fetchUsername();
  }, []);

  const markIntroAsSeen = () => {
    localStorage.setItem(STORAGE_KEY, 'true');
    setHasSeenIntro(true);
  };

  const shouldShowFullIntro = () => {
    return !isLoggedIn;
  };

  const shouldShowShortIntro = () => {
    return isLoggedIn;
  };

  const shouldSkipToApp = () => {
    return false;
  };

  return {
    hasSeenIntro,
    isLoggedIn,
    loading,
    username,
    markIntroAsSeen,
    shouldShowFullIntro,
    shouldShowShortIntro,
    shouldSkipToApp,
  };
};
