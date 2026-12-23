import { resolve } from "node:path";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

const pageEntry = (fileName) => resolve(import.meta.dirname, "frontend/src/pages", fileName);

// Builds the Vue app, and the navbar/footer into main/static/main/dist, which collectstatic picks up
export default defineConfig({
  // "/static/..." addresses in templates are served by Django, so leave them alone
  plugins: [vue({ template: { transformAssetUrls: { includeAbsolute: false } } })],
  base: "./",
  build: {
    outDir: "main/static/main/dist",
    emptyOutDir: true,
    cssCodeSplit: false,
    rollupOptions: {
      input: {
        site: pageEntry("site.js"),
        app: pageEntry("app.js"),
      },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "[name]-[hash].js",
        assetFileNames: "[name][extname]",
      },
    },
  },
});
