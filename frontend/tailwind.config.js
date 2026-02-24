/** @type {import('tailwindcss').Config} */
export default {
    darkMode: ["class"],
    content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
  	extend: {
  		colors: {
  			'cc-black': '#000000',
  			'cc-charcoal': '#0A0A0A',
  			'cc-slate': '#1A1A1A',
  			'cc-graphite': '#2A2A2A',
  			'cc-silver': {
  				'50': '#FFFFFF',
  				'100': '#F8F8F8',
  				'200': '#E8E8E8',
  				'300': '#C0C0C0',
  				'400': '#A0A0A0',
  				'500': '#808080',
  				'600': '#606060',
  				'700': '#404040',
  				'800': '#202020',
  				'900': '#0A0A0A'
  			},
  			'cc-success': '#10B981',
  			'cc-warning': '#F59E0B',
  			'cc-error': '#EF4444',
  			background: 'hsl(var(--background))',
  			foreground: 'hsl(var(--foreground))',
  			card: {
  				DEFAULT: 'hsl(var(--card))',
  				foreground: 'hsl(var(--card-foreground))'
  			},
  			popover: {
  				DEFAULT: 'hsl(var(--popover))',
  				foreground: 'hsl(var(--popover-foreground))'
  			},
  			primary: {
  				DEFAULT: 'hsl(var(--primary))',
  				foreground: 'hsl(var(--primary-foreground))'
  			},
  			secondary: {
  				DEFAULT: 'hsl(var(--secondary))',
  				foreground: 'hsl(var(--secondary-foreground))'
  			},
  			muted: {
  				DEFAULT: 'hsl(var(--muted))',
  				foreground: 'hsl(var(--muted-foreground))'
  			},
  			accent: {
  				DEFAULT: 'hsl(var(--accent))',
  				foreground: 'hsl(var(--accent-foreground))'
  			},
  			destructive: {
  				DEFAULT: 'hsl(var(--destructive))',
  				foreground: 'hsl(var(--destructive-foreground))'
  			},
  			border: 'hsl(var(--border))',
  			input: 'hsl(var(--input))',
  			ring: 'hsl(var(--ring))',
  			chart: {
  				'1': 'hsl(var(--chart-1))',
  				'2': 'hsl(var(--chart-2))',
  				'3': 'hsl(var(--chart-3))',
  				'4': 'hsl(var(--chart-4))',
  				'5': 'hsl(var(--chart-5))'
  			}
  		},
  		fontFamily: {
  			sans: [
  				'Inter',
  				'system-ui',
  				'sans-serif'
  			],
  			mono: [
  				'JetBrains Mono',
  				'Menlo',
  				'Monaco',
  				'monospace'
  			]
  		},
  		animation: {
  			'fade-in': 'fadeIn 0.8s ease-out',
  			'slide-up': 'slideUp 0.5s ease-out',
  			'terminal-cursor': 'terminalCursor 1.06s infinite',
				hyperspace: 'zoom 1.5s ease-in-out',
				shake: 'shake 0.5s ease-in-out'
  		},
  		keyframes: {
  			fadeIn: {
  				'0%': {
  					opacity: '0'
  				},
  				'100%': {
  					opacity: '1'
  				}
  			},
  			slideUp: {
  				'0%': {
  					transform: 'translateY(20px)',
  					opacity: '0'
  				},
  				'100%': {
  					transform: 'translateY(0)',
  					opacity: '1'
  				}
  			},
  			terminalCursor: {
  				'0%, 50%': {
  					opacity: '1'
  				},
  				'51%, 100%': {
  					opacity: '0'
  				}
  			},
  			zoom: {
  				'0%': {
  					transform: 'scale(1)',
  					filter: 'blur(0px)'
  				},
  				'50%': {
  					transform: 'scale(50)',
  					filter: 'blur(20px)'
  				},
  				'100%': {
  					transform: 'scale(1)',
  					filter: 'blur(0px)'
  				}
				},
				shake: {
					'0%, 100%': {
						transform: 'translateX(0)'
					},
					'10%, 30%, 50%, 70%, 90%': {
						transform: 'translateX(-4px)'
					},
					'20%, 40%, 60%, 80%': {
						transform: 'translateX(4px)'
					}
  			},
  			shimmer: {
  				'0%': {
  					backgroundPosition: '0% 0'
  				},
  				'100%': {
  					backgroundPosition: '200% 0'
  				}
  			}
  		},
  		borderRadius: {
  			lg: 'var(--radius)',
  			md: 'calc(var(--radius) - 2px)',
  			sm: 'calc(var(--radius) - 4px)'
  		}
  	}
  },
  plugins: [require("tailwindcss-animate")],
}

