/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#4a9eff',
        secondary: '#4ecdc4',
        success: '#4ade80',
        warning: '#ffd93d',
        danger: '#ef4444',
        dark: '#0a0a0a',
      },
    },
  },
  plugins: [],
}
