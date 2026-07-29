// @ts-check
import { defineConfig } from 'astro/config';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

import tailwindcss from '@tailwindcss/vite';
import sitemap from '@astrojs/sitemap';

const blogDir = fileURLToPath(new URL('./src/content/blog', import.meta.url));

const postLastmodByPath = new Map();
for (const file of readdirSync(blogDir)) {
  if (!file.endsWith('.md')) continue;
  const frontmatter = readFileSync(`${blogDir}/${file}`, 'utf-8').split('---')[1] ?? '';
  const url = frontmatter.match(/^url:\s*(.+)$/m)?.[1]?.trim();
  const date = frontmatter.match(/^date:\s*(.+)$/m)?.[1]?.trim();
  if (url && date) {
    postLastmodByPath.set(`/${url}/`, new Date(date).toISOString());
  }
}

// https://astro.build/config
export default defineConfig({
  site: 'https://madeleineham.au',
  integrations: [
    sitemap({
      serialize(item) {
        const lastmod = postLastmodByPath.get(new URL(item.url).pathname);
        return lastmod ? { ...item, lastmod } : item;
      },
    }),
  ],
  vite: {
    plugins: [tailwindcss()]
  }
});