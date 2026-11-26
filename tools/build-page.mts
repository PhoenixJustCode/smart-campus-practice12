import { build } from '/opt/npm-tools/node_modules/esbuild/lib/main.js';
import { readFileSync, writeFileSync } from 'node:fs';
const out = await build({ entryPoints: ['code/src/ui.ts'], bundle: true, format: 'iife', write: false, minify: false, logLevel: 'error' });
const js = out.outputFiles[0].text.replace(/<\/script/g, '<\\/script');
writeFileSync('code/index.html', readFileSync('code/page.template.html', 'utf8').replace('/*BUNDLE*/', () => js));
console.log('built', js.length, 'bytes of script');
