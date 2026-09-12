/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Pesacore brand palette
        'core-navy': '#102A43',
        'signal-teal': '#13B8A6',
        'light-mist': '#F3F6F5',
        'accent-amber': '#E9A23B',
        // Legacy aliases mapped to new identity
        'forest-green': '#13B8A6',
        'bright-orange': '#E9A23B',
        'light-gray': '#F3F6F5',
        'pure-white': '#FFFFFF',
        'dark-black': '#102A43'
      },
      fontFamily: {
        'inter': ['Inter', 'sans-serif'],
        'poppins': ['Inter', 'sans-serif'],
        'roboto': ['Inter', 'sans-serif']
      }
    },
  },
  plugins: [],
}
