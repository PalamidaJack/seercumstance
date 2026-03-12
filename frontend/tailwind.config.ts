import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: "#0d0d0d",
          card: "#161616",
          hover: "#1c1c1c",
        },
        border: "#2a2a2a",
        green: "#00d26a",
        red: "#ff4d4d",
      },
      fontFamily: {
        mono: ["GeistMono", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
