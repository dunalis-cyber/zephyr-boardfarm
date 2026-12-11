import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const api = "http://127.0.0.1:8080";

export default defineConfig({
  plugins: [react()],
  build: {
    // Built into the Python package, which serves it.
    outDir: "../src/zephyr_boardfarm/adapters/http/static",
    emptyOutDir: true,
    // Keeps light-dark() as written: its fallback ignores the color-scheme of the hub, always dark.
    cssTarget: ["chrome123", "firefox120", "safari17.5"],
    // The server only allows its own files, not data: URLs.
    assetsInlineLimit: 0,
  },
  server: { proxy: { "/boards": api, "/ports": api } },
});
