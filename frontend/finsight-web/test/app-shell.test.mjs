import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const readSource = path => readFile(new URL(path, import.meta.url), 'utf8');

test('foundation shell bootstraps Angular Router without product journeys', async () => {
  const source = await readSource('../src/main.ts');
  assert.match(source, /selector:\s*['"]finsight-root['"]/);
  assert.match(source, /RouterOutlet/);
  assert.match(source, /provideRouter\(APP_ROUTES\)/);
  assert.doesNotMatch(source, /login|registration|workspace provisioning/i);
});

test('foundation routes provide a neutral home and a not-found fallback', async () => {
  const source = await readSource('../src/app.routes.ts');
  assert.match(source, /path:\s*['']\s*,\s*pathMatch:\s*['"]full['"]/);
  assert.match(source, /path:\s*['"]\*\*['"]/);
  assert.match(source, /PlatformHomeComponent/);
  assert.match(source, /NotFoundPageComponent/);
  assert.match(source, /routerLink="\/"|routerLink='\/'/);
  assert.doesNotMatch(source, /login|registration|workspace provisioning/i);
});
