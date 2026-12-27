/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'Segoe UI', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Cascadia Mono', 'Consolas', 'monospace'],
      },
      colors: {
        obsidian: {
          950: '#04060b',
          900: '#080c15',
          850: '#0c1220',
          800: '#11192b',
          700: '#1a2540',
        },
      },
      boxShadow: {
        glowCyan: '0 0 24px rgba(34, 211, 238, 0.22)',
        glowRed: '0 0 28px rgba(244, 63, 94, 0.35)',
        glowAmber: '0 0 22px rgba(251, 191, 36, 0.28)',
      },
    },
  },
  plugins: [],
}
