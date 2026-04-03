/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        wf: {
          red: '#D71E28',
          'red-dark': '#B01820',
          'red-light': '#FDECEA',
          gold: '#FFCD11',
          'gold-dark': '#E6B800',
          navy: '#0A2240',
          'navy-light': '#1B3A5C',
        },
      },
    },
  },
  plugins: [],
}
