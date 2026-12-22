import { resolve } from "node:path";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

const pageEntry = (fileName) => resolve(import.meta.dirname, "frontend/src/pages", fileName);

// Builds one script per Django page into main/static/main/dist, which collectstatic picks up
export default defineConfig({
  plugins: [vue()],
  base: "./",
  build: {
    outDir: "main/static/main/dist",
    emptyOutDir: true,
    cssCodeSplit: false,
    rollupOptions: {
      input: {
        community_map: pageEntry("community_map.js"),
        my_communities: pageEntry("my_communities.js"),
        submission: pageEntry("submission.js"),
        entry_form_map: pageEntry("entry_form_map.js"),
      },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "[name]-[hash].js",
        assetFileNames: "[name][extname]",
      },
    },
  },
});
