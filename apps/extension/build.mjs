import { cp, mkdir, rm } from 'node:fs/promises';
import { build } from 'esbuild';
import { fileURLToPath } from 'node:url';
import { URL } from 'node:url';

// Fixed directory owned by this build, relative to this script, never user input.
const output = new URL('./dist/', import.meta.url);
await rm(output, { recursive: true, force: true });
await mkdir(output, { recursive: true });
await cp(new URL('./public/', import.meta.url), output, { recursive: true });
await build({
  entryPoints: [fileURLToPath(new URL('./src/popup.ts', import.meta.url))],
  outfile: fileURLToPath(new URL('./dist/popup.js', import.meta.url)),
  bundle: true,
  format: 'esm',
  platform: 'browser',
  target: 'chrome120',
  minify: true,
  sourcemap: false,
});
await build({
  entryPoints: ['src/capture-spike.ts'],
  outfile: 'dist/capture-spike.js',
  bundle: true,
  format: 'esm',
  platform: 'browser',
  target: 'chrome120',
  sourcemap: false,
});
await build({
  entryPoints: ['src/capture.ts'],
  outfile: 'dist/capture.js',
  bundle: true,
  format: 'esm',
  platform: 'browser',
  target: 'chrome120',
  sourcemap: false,
});
for (const entry of ['controlled-entry', 'controlled-fixture']) {
  await build({
    entryPoints: [`src/${entry}.ts`],
    outfile: `dist/${entry}.js`,
    bundle: true,
    format: 'iife',
    platform: 'browser',
    target: 'chrome120',
    sourcemap: false,
  });
}
