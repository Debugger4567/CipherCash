/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        'cc-black': '#000000',
        'cc-charcoal': '#0A0A0A',
        'cc-slate': '#1A1A1A',
        'cc-graphite': '#2A2A2A',
        'cc-silver': {
          50: '#FFFFFF',
          100: '#F8F8F8',
          200: '#E8E8E8',
          300: '#C0C0C0',
          400: '#A0A0A0',
          500: '#808080',
          600: '#606060',
          700: '#404040',
          800: '#202020',
          900: '#0A0A0A',
        },
        'cc-success': '#10B981',
        'cc-warning': '#F59E0B',
        'cc-error': '#EF4444',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Menlo', 'Monaco', 'monospace'],
      },
      animation: {
        'fade-in': 'fadeIn 0.8s ease-out',
        'slide-up': 'slideUp 0.5s ease-out',
        'terminal-cursor': 'terminalCursor 1.06s infinite',
        hyperspace: 'zoom 1.5s ease-in-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(20px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        terminalCursor: {
          '0%, 50%': { opacity: '1' },
          '51%, 100%': { opacity: '0' },
        },
        zoom: {
          '0%': { transform: 'scale(1)', filter: 'blur(0px)' },
          '50%': { transform: 'scale(50)', filter: 'blur(20px)' },
          '100%': { transform: 'scale(1)', filter: 'blur(0px)' },
        },
      },
    },
  },
  plugins: [],
}

