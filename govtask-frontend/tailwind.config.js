/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        gov: {
          'green-deepest': '#0f2e1f',
          'green-dark': '#1a4731',
          'green-mid': '#2d7a4f',
          'green-light': '#4caf7d',
          'green-soft': '#dff0e3',
          saffron: '#e07b39',
          gold: '#c9a227',
          bg: '#f4f7f4',
          surface: '#ffffff',
          panel: '#fbfdfb',
          text: '#1c2b1e',
          muted: '#6b7c6e',
          urgent: '#c0392b',
          border: '#dfe6df',
        },
      },
      fontFamily: {
        display: ['"Tiro Devanagari Hindi"', 'serif'],
        sans: ['"DM Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      boxShadow: {
        'card': '0 1px 2px rgba(28,43,30,0.04), 0 6px 20px rgba(28,43,30,0.06)',
        'card-hover': '0 1px 2px rgba(28,43,30,0.06), 0 16px 40px rgba(28,43,30,0.10)',
        'glow': '0 0 0 4px rgba(76,175,125,0.18)',
      },
      keyframes: {
        fadeIn: {
          from: { opacity: 0, transform: 'translateY(4px)' },
          to: { opacity: 1, transform: 'translateY(0)' },
        },
        pulseRing: {
          '0%': { boxShadow: '0 0 0 0 rgba(192,57,43,0.45)' },
          '70%': { boxShadow: '0 0 0 18px rgba(192,57,43,0)' },
          '100%': { boxShadow: '0 0 0 0 rgba(192,57,43,0)' },
        },
      },
      animation: {
        fadeIn: 'fadeIn 0.25s ease-out',
        pulseRing: 'pulseRing 1.4s infinite',
      },
    },
  },
  plugins: [],
};
