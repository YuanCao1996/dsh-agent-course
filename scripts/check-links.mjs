import {readdirSync, readFileSync, statSync} from 'node:fs';
import {join, resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const docs = join(root, 'docs');
const bad = [];

function walk(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    const info = statSync(path);
    if (info.isDirectory()) walk(path);
    else if (name.endsWith('.html')) {
      const text = readFileSync(path, 'utf8');
      for (const match of text.matchAll(/(?:href|src)="([^"]+)"/g)) {
        const url = match[1];
        if (/^(https?:|mailto:|#|data:)/.test(url)) continue;
        const target = resolve(dirname(path), url.split('#')[0]);
        if (!statSync(target, {throwIfNoEntry: false})) {
          bad.push(path.replace(docs + '\\', '') + ' -> ' + url);
        }
      }
    }
  }
}

walk(docs);
if (bad.length) {
  console.error('broken links:', bad.length);
  console.error(bad.join('\n'));
  process.exit(1);
}
console.log('broken links: 0');