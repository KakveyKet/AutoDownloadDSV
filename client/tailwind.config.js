/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#1D4ED8",
          light: "#60A5FA",
          dark: "#1E40AF",
          soft: "#EFF6FF",
        },
      },
      // Add this section:
      fontFamily: {
        roboto: ['"Roboto Condensed"', "sans-serif"],
      },
      animation: {
        "fade-slow": "fade-in 2s ease-out",
        wiggle: "wiggle 1s ease-in-out infinite",
      },
      keyframes: {
        wiggle: {
          "0%, 100%": { transform: "rotate(-3deg)" },
          "50%": { transform: "rotate(3deg)" },
        },
      },
      // If you want to customize the default duration/delay utilities
      animationDuration: {
        slow: "2s",
        "very-slow": "5s",
      },
      animationDelay: {
        2000: "2000ms",
      },
    },
  },
  plugins: [require("tailwindcss-animated")],
};
