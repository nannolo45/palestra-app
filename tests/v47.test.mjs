import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pictureOf, artFor, setIndex } from '../js/pictures.js';
import '../js/catalog.js';

test('an exercise typed in by hand gets the illustration of the catalogue entry with its name', () => {
  assert.equal(pictureOf({ name: 'Lento con manubri seduto', type: 'weights' }).id, 'Seated_Dumbbell_Press');
  assert.equal(pictureOf({ name: 'Reverse pectoral machine', type: 'weights' }).id, 'Reverse_Machine_Flyes');
  assert.equal(pictureOf({ name: 'Pendulum squat', type: 'weights' }).id, 'x_pendulum_squat');
  // a choice of its own, or "Nessuna", still wins
  assert.equal(pictureOf({ name: 'Reverse pectoral machine', picture: { none: true } }), null);
  assert.equal(pictureOf({ name: 'Reverse pectoral machine', picture: { lib: 'fedb', id: 'Butterfly', n: 1 } }).id, 'Butterfly');
});

test('with the index: the closest illustration, only when every word of the name matches', () => {
  setIndex(JSON.parse(readFileSync(new URL('../lib/exercise-pictures.json', import.meta.url), 'utf8')));
  assert.equal(artFor({ name: 'Pec deck', type: 'weights', equipment: 'machine' }), 'Butterfly');
  assert.equal(artFor({ name: 'Pressa 45', type: 'weights', equipment: 'machine' }), 'Leg_Press');
  assert.equal(artFor({ name: 'Spinte con manubri seduto', type: 'weights', equipment: 'dumbbell' }), 'Seated_Dumbbell_Press');
  assert.equal(artFor({ name: 'Esercizio inventato di Tom', type: 'weights' }), null);
});
