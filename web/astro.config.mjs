import { defineConfig } from "astro/config";

const base = process.env.ASTRO_BASE || "/";
const site = process.env.ASTRO_SITE || undefined;

export default defineConfig({
  site,
  base,
  output: "static",
  build: {
    assets: "_astro",
  },
});
