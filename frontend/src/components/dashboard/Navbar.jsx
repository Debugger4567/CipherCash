import React, { useState } from 'react';
import { ChevronDown, LogOut, Settings } from 'lucide-react';
import DecryptedText from '../effects/DecryptedText';
import ClickSpark from '../effects/ClickSpark';

const Navbar = ({ username, isAdmin, onLogout }) => {
  const [dropdownOpen, setDropdownOpen] = useState(false);

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('username');
    onLogout();
  };

  return (
    <nav className="navbar sticky top-0 z-50 h-20 bg-cc-slate/80 backdrop-blur-xl border-b border-cc-silver-800/20">
      <div className="container mx-auto flex items-center justify-between h-full px-6">
        {/* Logo */}
        <div className="flex items-center gap-2">
          <span className="text-2xl">🪙</span>
          <DecryptedText
            text="CIPHERCASH"
            speed={40}
            characters="01CC"
            className="text-xl font-bold text-white"
          />
        </div>

        {/* Nav Links */}
        <div className="hidden md:flex items-center gap-8">
          <ClickSpark sparkColor="#C0C0C0">
            <button className="text-cc-silver-300 hover:text-white transition-colors font-medium">
              Dashboard
            </button>
          </ClickSpark>
          <ClickSpark sparkColor="#C0C0C0">
            <button className="text-cc-silver-400 hover:text-cc-silver-300 transition-colors">
              Wallet
            </button>
          </ClickSpark>
          <ClickSpark sparkColor="#C0C0C0">
            <button className="text-cc-silver-400 hover:text-cc-silver-300 transition-colors">
              Blockchain
            </button>
          </ClickSpark>
          {isAdmin && (
            <ClickSpark sparkColor="#C0C0C0">
              <button className="text-cc-silver-400 hover:text-cc-silver-300 transition-colors">
                Admin
              </button>
            </ClickSpark>
          )}
        </div>

        {/* User Menu */}
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 bg-cc-success rounded-full animate-pulse" />
            <span className="text-sm text-cc-silver-400">Online</span>
          </div>

          {/* Dropdown */}
          <div className="relative">
            <button
              onClick={() => setDropdownOpen(!dropdownOpen)}
              className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-cc-graphite/50 transition-colors"
            >
              <div className="w-8 h-8 rounded-full bg-cc-silver-300 flex items-center justify-center text-cc-black font-bold text-sm">
                {username?.[0]?.toUpperCase() || 'U'}
              </div>
              <ChevronDown className="w-4 h-4 text-cc-silver-400" />
            </button>

            {/* Dropdown Menu */}
            {dropdownOpen && (
              <div className="absolute right-0 mt-2 w-48 bg-cc-slate/95 backdrop-blur-xl border border-cc-silver-800/30 rounded-lg overflow-hidden shadow-xl">
                <div className="px-4 py-3 border-b border-cc-silver-800/20">
                  <p className="text-sm text-cc-silver-400">Signed in as</p>
                  <p className="font-medium text-white">{username}</p>
                </div>

                <button className="w-full px-4 py-2 text-left text-cc-silver-300 hover:bg-cc-graphite/50 transition-colors flex items-center gap-2">
                  <Settings className="w-4 h-4" />
                  Settings
                </button>

                <button
                  onClick={handleLogout}
                  className="w-full px-4 py-2 text-left text-cc-error hover:bg-cc-graphite/50 transition-colors flex items-center gap-2"
                >
                  <LogOut className="w-4 h-4" />
                  Logout
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
