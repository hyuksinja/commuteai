/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0a0d12",
        surface: "#12161f",
        surface2: "#1a2030",
        edge: "#232a3b",
        ink: "#f4f6fa",
        muted: "#8b94a7",
        faint: "#5b6376",
        go: "#2fe08a",
        goDim: "#15321f",
        caution: "#ffb23e",
        cautionDim: "#332512",
        danger: "#ff5470",
        dangerDim: "#33141d",
        info: "#5b8cff",
        infoDim: "#141d33",
      },
      fontFamily: {
        mono: ["IBM Plex Mono", "monospace"],
        sans: ["Plus Jakarta Sans", "sans-serif"],
      },
    },
  },
  plugins: [],
};
