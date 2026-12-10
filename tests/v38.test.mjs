// v38: sets to failure have no rep target: the reps are asked after the set, and it goes lighter (half kg, twice the reps).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as M from '../js/model.js';

globalThis.indexedDB ??= undefined; // store.js is only imported, not used
const W = await import('../js/workout.js');

const curl = { id: 'cu', name: 'Curl con manubri', type: 'weights', equipment: 'dumbbell' };
const ses = (start, sets) => ({ id: `s${start}`, start, end: start + 1, routineId: 'r', sets: sets.map((x) => ({ exerciseId: 'cu', ...x })) });
const usual = ses(1000, [{ n: 1, reps: 10, weight: 12 }, { n: 2, reps: 10, weight: 12 }, { n: 3, reps: 9, weight: 12 }]);
const failed = ses(2000, [{ n: 1, reps: 19, weight: 6, failure: true }, { n: 2, reps: 17, weight: 6, failure: true }, { n: 3, reps: 15, weight: 6, failure: true }]);

test('v38: the reps to beat come from the last time to failure, set by set', () => {
  assert.equal(M.failureBeat('cu', 1, [usual]), null);
  assert.deepEqual(M.failureBeat('cu', 2, [usual, failed]), { reps: 17, weight: 6 });
  assert.equal(M.failureBeat('cu', 5, [usual, failed]).reps, 15); // more sets than last time: the last one
});

test('v38: half the usual weight, twice the reps', () => {
  assert.deepEqual(M.usualSet('cu', [usual, failed]), { weight: 12, reps: 10 }); // the sets to failure don't count
  assert.deepEqual(M.failureSuggestion({ weight: 12, reps: 10 }, 1), { weight: 6, reps: 20 });
  assert.deepEqual(M.failureSuggestion({ weight: 45, reps: 8 }, 2.5), { weight: 22.5, reps: 16 });
  assert.equal(M.failureSuggestion({ weight: 0 }), null);
  assert.deepEqual(M.repChoices(19), [15, 16, 17, 18, 19, 20, 21, 22, 23, 24]);
  assert.deepEqual(M.repChoices(2).slice(0, 2), [1, 2]);
});

test('v38: a scheda line shows "max" for every set to failure', () => {
  assert.equal(M.setsText({ sets: 3, reps: 10, weight: 6, failure: 'all' }), '3 × ≈ 10 · 6 kg');
  assert.equal(M.setsText({ sets: 3, reps: 10, weight: 6, failure: 'last' }), '3 × 10 · 6 kg');
  assert.equal(M.setsImportText({ sets: 3, reps: 10, weight: 6, failure: 'all' }), '3x10 6 kg cedimento'); // the text still imports
});

test('v38: a set to failure is never "short"; all to failure is left out of the weekly increase and +1 rep', () => {
  const it = { exerciseId: 'cu', sets: 3, reps: 10, weight: 6, failure: 'all' };
  const low = ses(3000, [{ n: 1, reps: 8, weight: 6, failure: true }, { n: 2, reps: 7, weight: 6, failure: true }, { n: 3, reps: 6, weight: 6, failure: true }]);
  assert.equal(M.lastResult(it, curl, [low], 4000).short, null);
  const last = { exerciseId: 'cu', sets: 3, reps: 10, weight: 12, failure: 'last' };
  const lastLow = ses(3000, [{ n: 1, reps: 10, weight: 12 }, { n: 2, reps: 10, weight: 12 }, { n: 3, reps: 6, weight: 12, failure: true }]);
  assert.equal(M.lastResult(last, curl, [lastLow], 4000).complete, true);
  const r = { id: 'r', autoIncrease: true, items: [it] };
  assert.equal(M.increaseProposals(r, [curl], [low], undefined, 4000).proposals.length, 0);
  assert.deepEqual(M.nextOptions(it, curl).map((o) => o.key), ['weight', 'same']);
});

test('v38: the workout carries the number to beat, and logs the set as to failure', () => {
  const r = { id: 'r', items: [{ exerciseId: 'cu', sets: 3, reps: 10, weight: 6, rest: 60, failure: 'all' }] };
  let w = W.newWorkout(r, [curl], { now: 5000, sessions: [usual, failed] });
  assert.deepEqual(w.steps.map((s) => s.plan.beat), [19, 17, 15]);
  assert.ok(w.steps.every((s) => s.plan.failure));
  w = W.completeStep(w, { reps: 21, weight: 6 }, 6000);
  assert.deepEqual(w.log[0], { exerciseId: 'cu', n: 1, dur: 1, item: 0, reps: 21, weight: 6, failure: true });
  const fresh = W.newWorkout(r, [curl], { now: 5000, sessions: [usual] });
  assert.equal(fresh.steps[0].plan.beat, undefined);
});
