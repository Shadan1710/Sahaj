/** @type {import('tailwindcss').Config} */
export default {
  content: ['./frontend/index.html', './frontend/src/**/*.{ts,tsx}'],
  theme: { extend: { colors: { forest: '#14532D', saffron: '#F59E0B', paper: '#FAFAF5' }, borderRadius: { card: '16px' } } },
  plugins: [],
}
