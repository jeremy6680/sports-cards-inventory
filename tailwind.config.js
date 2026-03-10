/** @type {import('tailwindcss').Config} */
module.exports = {
  // Scan all Jinja2 templates for class names
  content: [
    "./templates/**/*.html",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"DM Sans"', 'sans-serif'],
        mono: ['"DM Mono"', 'monospace'],
      },
      colors: {
        surface: '#F7F7F5',
        card:    '#FFFFFF',
        border:  '#E8E8E4',
        ink:     '#1A1A18',
        muted:   '#888884',
        accent:  '#2563EB',
        gain:    '#16A34A',
        loss:    '#DC2626',
      },
    },
  },
  plugins: [],
};
