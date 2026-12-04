import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

test('foundation shell remains a neutral FinSight application shell', async () => {
  const source = await readFile(new URL('../src/main.ts', import.meta.url), 'utf8');
  assert.match(source, /selector:\s*['"]finsight-root['"]/);
  assert.match(source, /Financial Intelligence Platform/i);
  assert.doesNotMatch(source, /login|registration|workspace provisioning/i);
});
