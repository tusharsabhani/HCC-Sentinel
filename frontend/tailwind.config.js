/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        medical: {
          50: '#f0f4ff',
          100: '#d9e2ff',
          200: '#bacaff',
          300: '#8ca6ff',
          400: '#5975ff',
          500: '#3348ff',
          600: '#1a24ff',
          700: '#0008f5',
          800: '#0007cc',
          900: '#0005a3',
          950: '#00035e',
        },
      },
    },
  },
  plugins: [],
}
