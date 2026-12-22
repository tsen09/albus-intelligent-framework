import path from "node:path";
import { fileURLToPath } from "node:url";

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const currentDirectory = path.dirname(
  fileURLToPath(import.meta.url),
);

const frontendHost =
  process.env.ALBUS_FRONTEND_HOST ?? "127.0.0.1";

const frontendPort = Number(
  process.env.ALBUS_FRONTEND_PORT ?? "3000",
);

const backendUrl =
  process.env.ALBUS_BACKEND_URL ?? "http://127.0.0.1:8000";

if (
  !Number.isInteger(frontendPort) ||
  frontendPort < 1 ||
  frontendPort > 65535
) {
  throw new Error("Invalid Albus frontend port.");
}

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],

  resolve: {
    alias: {
      "@": path.resolve(currentDirectory, "src"),
    },
  },

  server: {
    host: frontendHost,
    port: frontendPort,
    strictPort: true,

    proxy: {
      "^/docs(?:/|[?]|$)": {
        target: process.env.ALBUS_DOCS_URL ?? "http://127.0.0.1:3001",
        changeOrigin: true,
        ws: true,
      },
      "/api": {
        target: backendUrl,
        changeOrigin: true,
        ws: true,
      },
    },
  },
});