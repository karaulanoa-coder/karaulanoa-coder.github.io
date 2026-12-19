/** Tailwind 3 config for olegwald.com. Same theme as the old CDN config. */
module.exports = {
  content: ['./*.html', './**/*.html', '!./node_modules/**'],
  theme: {
    extend: {
      colors: {
        page: '#f4f8fc',
        darkBg: '#090d16',
        cardBg: '#131b2e',
        cardBorder: '#1e293b',
        neonCyan: '#06b6d4',
        neonPurple: '#a855f7',
        neonEmerald: '#10b981',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
    },
  },
};
