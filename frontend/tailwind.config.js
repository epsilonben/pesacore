/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'core-navy': '#102A43',
        'signal-teal': '#13B8A6',
        'signal-teal-dark': '#0E9A8B',
        'signal-teal-soft': '#E6F7F5',
        'light-mist': '#F3F6F5',
        'accent-amber': '#E9A23B',
        'app-bg': '#EEF1F7',
        'app-sidebar': '#F7F8FB',
        'app-muted': '#8A94A6',
        'app-line': '#EDF0F5',
        'brand-green': '#2BC48A',
        'brand-purple': '#7C5CF0',
        'forest-green': '#13B8A6',
        'bright-orange': '#13B8A6',
        'light-gray': '#EEF1F7',
        'pure-white': '#FFFFFF',
        'dark-black': '#102A43',
      },
      fontFamily: {
        sans: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
        display: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
        inter: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
        poppins: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
        roboto: ['"Agile Sans"', 'Helvetica', 'Arial', 'sans-serif'],
      },
      borderRadius: {
        lg: '0.375rem',
        xl: '0.5rem',
        '2xl': '0.5rem',
        '3xl': '0.625rem',
      },
      boxShadow: {
        soft: '0 6px 18px rgba(20, 40, 80, 0.05)',
        card: '0 4px 14px rgba(20, 40, 80, 0.06)',
        lift: '0 10px 26px rgba(20, 40, 80, 0.12)',
      },
    },
  },
  plugins: [],
}
