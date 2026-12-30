// A small local server for the finished site: node serve.mjs [port] [folder under which it appears, as on GitHub Pages]
import { createServer } from 'node:http'; import { readFile } from 'node:fs/promises'; import { dirname, extname, join, normalize, sep } from 'node:path'; import { fileURLToPath } from 'node:url';
const root = join(dirname(fileURLToPath(import.meta.url)), 'dist'), port = +(process.argv[2] ?? 5173), base = '/' + (process.argv[3] ? process.argv[3].replace(/^\/|\/$/g, '') + '/' : '');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.wasm': 'application/wasm', '.webp': 'image/webp' };
createServer(async (q, r) => {
  try {
    const p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (!p.startsWith(base)) throw 0; const f = normalize(join(root, p.slice(base.length) || 'index.html')); if (!f.startsWith(root + sep)) throw 0;
    const b = await readFile(f); r.writeHead(200, { 'content-type': types[extname(f)] ?? 'application/octet-stream', 'cache-control': 'no-cache' }); r.end(b);
  } catch { r.writeHead(404); r.end('Not here'); }
}).listen(port, '127.0.0.1', () => console.log(`http://127.0.0.1:${port}${base}`));
