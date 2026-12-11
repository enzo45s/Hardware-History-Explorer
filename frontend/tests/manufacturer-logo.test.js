import test from 'node:test';
import assert from 'node:assert/strict';
import { manufacturerLogoUrl } from '../src/manufacturer-logo.js';

test('manufacturer logos support local portable media and existing HTTP URLs', () => {
  assert.equal(manufacturerLogoUrl('/media/lawrie-ltm-af4eb000335bc232e61e.png'), '/media/lawrie-ltm-af4eb000335bc232e61e.png');
  assert.equal(manufacturerLogoUrl('https://example.org/logo.svg'), 'https://example.org/logo.svg');
  for (const value of [null, '', '/media/../private.png', '/media/%2e%2e/private.png', '/media/logo.png?x=1',
    '/media/logo.png#fragment', '//example.org/logo.png', 'javascript:alert(1)', 'data:image/png;base64,abc',
    'file:///tmp/logo.png', 'https://user:pass@example.org/logo.png']) assert.equal(manufacturerLogoUrl(value), null, value);
});
