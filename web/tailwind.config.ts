import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "var(--bg)",
        surface: {
          DEFAULT: "var(--surface)",
          2: "var(--surface-2)",
        },
        border: {
          DEFAULT: "var(--border)",
          strong: "var(--border-strong)",
        },
        ink: {
          DEFAULT: "var(--ink)",
          2: "var(--ink-2)",
        },
        muted: {
          DEFAULT: "var(--muted)",
          2: "var(--muted-2)",
        },
        brand: {
          DEFAULT: "var(--brand)",
          strong: "var(--brand-strong)",
          soft: "var(--brand-soft)",
        },
        chart: {
          red: "var(--chart-red)",
          green: "var(--chart-green)",
          amber: "var(--chart-amber)",
          blue: "var(--chart-blue)",
          purple: "var(--chart-purple)",
        },
        success: {
          soft: "var(--green-soft)",
          ink: "var(--green-ink)",
        },
        warning: {
          soft: "var(--amber-soft)",
          ink: "var(--amber-ink)",
        },
        danger: {
          soft: "var(--red-soft)",
          ink: "var(--red-ink)",
        },
      },
      fontFamily: {
        sans: ["Manrope", "Segoe UI", "system-ui", "sans-serif"],
        display: ["Sora", "Manrope", "system-ui", "sans-serif"],
      },
      borderRadius: {
        card: "14px",
        control: "9px",
        pill: "999px",
      },
      boxShadow: {
        card: "0 1px 2px rgba(16,16,20,.04)",
        hover: "0 6px 20px rgba(16,16,20,.06)",
      },
      maxWidth: {
        content: "1320px",
      },
    },
  },
  plugins: [],
} satisfies Config;
