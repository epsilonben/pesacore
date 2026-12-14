/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'core-navy': '#102A43',
        'signal-teal': '#13B8A6',
        'signal-teal-dark': '#0E9A8B',
        'light-mist': '#F3F6F5',
        'accent-amber': '#E9A23B',
      },
      fontFamily: {
        sans: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
        display: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
      },
      borderRadius: {
        lg: '0.375rem',
        xl: '0.5rem',
        '2xl': '0.5rem',
        '3xl': '0.625rem',
      },
      boxShadow: {
        soft: '0 12px 40px -16px rgba(16, 42, 67, 0.25)',
      },
      keyframes: {
        'fade-up': {
          '0%': { opacity: '0', transform: 'translateY(16px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
      animation: {
        'fade-up': 'fade-up 0.6s ease-out both',
      },
    },
  },
  plugins: [],
}
