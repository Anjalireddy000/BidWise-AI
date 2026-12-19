
/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",

  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],

  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0B1120",
          900: "#111827",
          800: "#1E293B",
          700: "#334155",
        },

        brand: {
          50: "#EFF6FF",
          100: "#DBEAFE",
          500: "#3B82F6",
          600: "#2563EB",
          700: "#1D4ED8",
        },
      },

      boxShadow: {
        soft: "0 2px 12px rgba(15, 23, 42, 0.05)",
      },
    },
  },

  plugins: [],
};
