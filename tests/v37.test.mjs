import { test } from 'node:test';
import assert from 'node:assert/strict';
import { moveItem } from '../js/model.js';

test('v37: moving an exercise to a gap in the list', () => {
  const xs = ['a', 'b', 'c', 'd'].map((exerciseId) => ({ exerciseId }));
  const ids = (r) => r.items.map((x) => x.exerciseId).join('');
  assert.equal(ids(moveItem(xs, 3, 0)), 'dabc');
  assert.equal(moveItem(xs, 3, 0).at, 0);
  assert.equal(ids(moveItem(xs, 0, 4)), 'bcda');
  assert.equal(moveItem(xs, 0, 4).at, 3);
  assert.equal(ids(moveItem(xs, 1, 3)), 'acbd');
  assert.equal(xs.map((x) => x.exerciseId).join(''), 'abcd', 'the list given is left alone');
});
