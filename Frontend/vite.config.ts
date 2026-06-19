import { defineConfig } from "vite";
import { fresh } from "@fresh/plugin-vite";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [
    fresh(), 
    tailwindcss(),
    {
      name: "configure-timeout",
      configureServer(server) {
        server.httpServer?.on("connection", (socket) => {
          socket.setTimeout(60 * 60 * 1000); // 1 hour socket timeout
        });
        if (server.httpServer) {
          server.httpServer.timeout = 60 * 60 * 1000;
          server.httpServer.requestTimeout = 60 * 60 * 1000;
          server.httpServer.headersTimeout = 60 * 60 * 1000;
          server.httpServer.keepAliveTimeout = 60 * 60 * 1000;
        }
      }
    }
  ],
});
