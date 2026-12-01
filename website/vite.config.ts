import { defineConfig, type Plugin } from "vite";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

// Claim sentences are written into the HTML at build time from claims.json, so the page text matches it exactly.
function claimText(): Plugin {
  const claims: { id: string; text: string }[] = JSON.parse(readFileSync(fileURLToPath(new URL("../claims.json", import.meta.url)), "utf8")).claims;
  const byId = new Map(claims.map((c) => [c.id, c.text]));
  const escape = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return {
    name: "claim-text",
    transformIndexHtml(html) {
      return html.replace(/\{\{(C\d+)\}\}/g, (_, id: string) => {
        const text = byId.get(id);
        if (!text) throw new Error(`unknown claim ${id}`);
        return `<span data-claim="${id}">${escape(text)}</span>`;
      });
    },
  };
}

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimText()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
