import test from 'node:test';
import assert from 'node:assert/strict';
import { displayComputerDate } from '../src/catalog-display.js';

test('a saved announcement is visible with its own label and historical precision', () => {
  for (const date of ['1995', '1995-02', '1995-02-20']) {
    assert.equal(displayComputerDate({ announcement_date: date }), `Annuncio: ${date}`);
  }
});

test('commercial availability retains priority and unknown dates stay unknown', () => {
  assert.equal(displayComputerDate({ first_release: '1996-04', year: 1996, announcement_date: '1995' }), '1996-04');
  assert.equal(displayComputerDate({ year: 1996, announcement_date: '1995' }), '1996');
  assert.equal(displayComputerDate({ announcement_date: null }), 'Data non disponibile');
});
