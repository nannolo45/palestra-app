import { test } from 'node:test';
import assert from 'node:assert/strict';
import { upsert, get } from '../js/store.js';
import { routineToText, planToText, savePlan } from '../js/plans.js';
import { parseImport } from '../js/importer.js';

test('v36: a scheda shared as text imports back as one scheda, with sets, kg, failure, rest and notes', () => {
  upsert('exercises', { id: 'x1', name: 'Affondi con manubri', type: 'weights', equipment: 'dumbbell', muscles: [], notes: 'Ripetizioni per gamba.' });
  upsert('exercises', { id: 'x2', name: 'Plank', type: 'bodyweight', muscles: [] });
  const r = upsert('routines', { id: 'r36', name: 'Gambe', items: [
    { exerciseId: 'x1', sets: 3, reps: 10, repsMax: 12, weight: 12, rest: 90, failure: 'last' },
    { exerciseId: 'x2', sets: 3, seconds: 45, rest: 45 },
  ] });
  const text = routineToText(r);
  assert.match(text, /^SCHEDA: Gambe\n/);
  assert.match(text, /Affondi con manubri \(manubri\) 3x10-12 12 kg ultima a cedimento rec 1:30\n- Ripetizioni per gamba\./);
  const { data, issues } = parseImport(text);
  assert.equal(data.plan, undefined, 'a lone scheda, not a workout');
  assert.equal(data.routines.length, 1);
  const [a, b] = data.routines[0].items;
  assert.deepEqual([a.sets, a.reps, a.repsMax, a.weight, a.rest, a.failure], [3, 10, 12, 12, 90, 'last']);
  assert.deepEqual([b.sets, b.seconds, b.rest], [3, 45, 45]);
  assert.equal(issues.length, 0);
});

test('v36: the workout text still has every scheda once', () => {
  const p = savePlan({ id: 'p36', name: 'Prova', days: [{ routineId: 'r36', weekday: 2 }, { routineId: 'r36', weekday: 4 }] });
  const text = planToText(get('plans', p.id));
  assert.equal((text.match(/Affondi/g) || []).length, 1);
  assert.equal((text.match(/SCHEDA: Gambe/g) || []).length, 2);
});
