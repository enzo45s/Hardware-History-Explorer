import test from 'node:test';
import assert from 'node:assert/strict';
import { watchCatalog, CATALOG_CHANGED } from '../src/catalog-updates.js';
const tick = () => new Promise(resolve => setImmediate(resolve));
test('external commits and local writes invalidate data; failures, hidden tabs and cleanup preserve state', async () => {
  const target = new EventTarget(), visibility = new EventTarget();
  visibility.hidden = false;
  let token = 'epoch:0', changes = 0, calls = 0, fail = false;
  const stop = watchCatalog(async () => { calls++; if (fail) throw Error('offline'); return token; }, () => changes++, { target, visibility, interval: 100000 });
  await tick(); assert.equal(changes, 0);
  token = 'epoch:1'; target.dispatchEvent(new Event('focus')); await tick(); assert.equal(changes, 1);
  target.dispatchEvent(new Event('focus')); await tick(); assert.equal(changes, 1);
  target.dispatchEvent(new Event(CATALOG_CHANGED)); await tick(); assert.equal(changes, 2);
  fail = true; target.dispatchEvent(new Event('focus')); await tick(); assert.equal(changes, 2);
  fail = false; visibility.hidden = true; const before = calls;
  token = 'restored:1'; target.dispatchEvent(new Event('focus')); await tick(); assert.equal(calls, before);
  visibility.hidden = false; visibility.dispatchEvent(new Event('visibilitychange')); await tick(); assert.equal(changes, 3);
  stop(); token = 'epoch:3'; target.dispatchEvent(new Event('focus')); await tick(); assert.equal(changes, 3);
});
test('a write while a revision check is in flight schedules another check', async () => {
  const target = new EventTarget(), visibility = new EventTarget(); let resolve, calls = 0;
  const stop = watchCatalog(() => { calls++; return calls === 1 ? new Promise(r => resolve = r) : Promise.resolve('b'); }, () => {}, { target, visibility, interval: 100000 });
  target.dispatchEvent(new Event(CATALOG_CHANGED)); resolve('a'); await tick(); assert.equal(calls, 2); stop();
});
