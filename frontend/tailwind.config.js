/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        forest: "#14532D",
        green: {
          DEFAULT: "#16A34A",
          dark: "#12813D",
          soft: "#E8F5E9",
          mid: "#D6EFE0",
        },
        canvas: "#F8FAFC",
        mint: "#EDF8F0",
        ink: "#172B24",
        muted: "#6B7F76",
        line: "#E4EFE8",
        cream: "#F2FAF4",
      },
      fontFamily: {
        sans: ["'Plus Jakarta Sans'", "Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      borderRadius: {
        xl: "1.25rem",
        "2xl": "1.5rem",
        "3xl": "1.75rem",
        "4xl": "2rem",
      },
      boxShadow: {
        card: "0 10px 30px -18px rgba(20, 83, 45, 0.28)",
        soft: "0 4px 20px -12px rgba(20, 83, 45, 0.22)",
        nav: "0 -8px 24px -18px rgba(20, 83, 45, 0.35)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pop-in": {
          "0%": { opacity: "0", transform: "scale(0.96)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: "0.5" },
          "50%": { opacity: "1" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.35s ease-out both",
        "pop-in": "pop-in 0.25s ease-out both",
        "pulse-soft": "pulseSoft 1.6s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
