import test from 'node:test';
import assert from 'node:assert/strict';
import { computerSources, commercializationSource, descriptionCredit } from '../src/computer-sources.js';

test('bibliography includes scoped technical and historical citations once, without claiming verification', () => {
  const root = { id: 1, title: 'Root' }, technical = { id: 2, title: 'Technical document' }, release = { id: 3, title: 'Price document' };
  const computer = { sources: [root], configurations: [{ specifications: [{ sources: [technical, root] }, { sources: [technical] }] }],
    releases: [{ sources: [release] }], sales: [{ sources: [root] }], reviews: [], facts: [] };
  assert.deepEqual(computerSources(computer), [root, technical, release]);
  assert.deepEqual(computerSources({}), []);
  assert.equal('verification_status' in technical, false);
});

test('commercialization uses one price citation even when the date citation is first', () => {
  const dated = { id: 1, title: 'Date', url: 'https://example.org/date' };
  const priced = { id: 2, title: 'Price', url: 'https://example.org/price' };
  assert.equal(commercializationSource({ price: 3298, sources: [dated, priced], field_sources: { price: [2], release_date: [1] } }), priced);
  assert.equal(commercializationSource({ price: 0, sources: [dated, priced], field_sources: { price: [2] } }), priced);
  assert.equal(commercializationSource({ sources: [priced, dated], field_sources: { release_date: [1] } }), dated);
  assert.equal(commercializationSource({ price: 100, sources: [dated] }), dated);
  assert.equal(commercializationSource({ sources: [{ id: 3, title: 'Without URL' }, dated] }), dated);
  assert.equal(commercializationSource({ sources: [] }), null);
  assert.equal(commercializationSource({}), null);
});


test('description credits follow the source author and actual license version', () => {
  const url = 'https://chrisacorns.computinghistory.org.uk/Computers/LTMPortable.html';
  const credit = descriptionCredit({ sources: [{ id: 1, url, author: 'Chris Whytehead' }], description_attribution: { url, license_url: 'https://creativecommons.org/licenses/by-sa/3.0/' } });
  assert.equal(credit.author, 'Chris Whytehead');
  assert.equal(credit.license_label, 'CC BY-SA 3.0');
  const wiki = descriptionCredit({ description_attribution: { url: 'https://it.wikipedia.org/wiki/Acorn', license_url: 'https://creativecommons.org/licenses/by-sa/4.0/' } });
  assert.equal(wiki.author, 'Collaboratori di Wikipedia');
  assert.equal(wiki.license_label, 'CC BY-SA 4.0');
  const other = descriptionCredit({ description_attribution: { url: 'https://wikipedia.org.example.org/', license_url: 'https://example.org/terms' } });
  assert.equal(other.author, null);
  assert.equal(other.license_label, 'Licenza del testo');
  assert.equal(descriptionCredit({}), null);
});
