import assert from 'node:assert/strict';
import { URL } from 'node:url';
import console from 'node:console';
import { readFile, access } from 'node:fs/promises';

const readJson = async (path) =>
  JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));
const manifest = await readJson('./dist/manifest.json');
const pkg = await readJson('./package.json');
assert.equal(manifest.manifest_version, 3);
assert.equal(manifest.name, 'SafeVision');
assert.equal(manifest.version, pkg.version);
assert.match(manifest.version, /^\d+\.\d+\.\d+$/);
assert.deepEqual(manifest.permissions, ['activeTab', 'scripting']);
for (const field of [
  'host_permissions',
  'optional_permissions',
  'content_scripts',
  'background',
]) {
  assert.equal(manifest[field], undefined, `Unexpected privilege: ${field}`);
}
assert.equal(manifest.action.default_popup, 'popup.html');
for (const file of [
  'popup.html',
  'popup.js',
  'popup.css',
  'capture-spike.html',
  'capture-spike.js',
  'capture.js',
  'controlled-entry.js',
  'controlled-fixture.js',
  'controlled-fixture.html',
]) {
  await access(new URL(`./dist/${file}`, import.meta.url));
}
const html = await readFile(
  new URL('./dist/popup.html', import.meta.url),
  'utf8',
);
assert.ok(html.includes('AI filtering is not implemented.'));
assert.ok(!html.includes('http://') && !html.includes('https://'));
await assert.rejects(
  access(new URL('./dist/engine-bootstrap.json', import.meta.url)),
  'Private bootstrap must not be part of a public build',
);
console.log('MV3 manifest, versions, permissions and popup assets verified.');
