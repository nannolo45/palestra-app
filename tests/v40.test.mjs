// v40: the rep picker centres on the likeliest number; time away from the app is not workout time, and can be fixed.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as M from '../js/model.js';

globalThis.indexedDB ??= undefined; // store.js is only imported, not used
const W = await import('../js/workout.js');

test('v40: "Quante ne hai fatte?" starts from the set before today, then last time, then a guess', () => {
  assert.equal(M.failureCenter({ prev: 18, beat: 22, all: true, usualReps: 20 }), 18);
  assert.equal(M.failureCenter({ beat: 22, all: true, usualReps: 20 }), 22);
  assert.equal(M.failureCenter({ all: true, usualReps: 10 }), 20);
  assert.equal(M.failureCenter({ all: true }), 20);
  assert.equal(M.failureCenter({ planReps: 8 }), 8);
  assert.ok(M.repChoices(M.failureCenter({ prev: 20, all: true, usualReps: 20 })).includes(20));
});

const routine = { id: 'r', items: [{ exerciseId: 'a', sets: 2, reps: 10, weight: 20, rest: 90 }, { exerciseId: 'b', sets: 1, reps: 10, weight: 20, rest: 90 }] };
const exercises = [{ id: 'a', type: 'weights', name: 'A' }, { id: 'b', type: 'weights', name: 'B' }];
const H = 3600e3;

test('v40: a rest far past its time becomes a pause from the cap, and the time away does not count', () => {
  const t0 = 1e12;
  let w = W.newWorkout(routine, exercises, { now: t0 });
  w = W.completeStep(w, { reps: 10 }, t0 + 60e3); // 1 min set, 90 s rest
  assert.equal(W.capIdle(w, t0 + 60e3 + 5 * 60e3), w); // 5 min of rest: nothing
  const back = t0 + 60e3 + 52 * H;
  const c = W.capIdle(w, back);
  assert.ok(W.isPaused(c) && c.autoPause);
  assert.equal(c.pausedAt, t0 + 60e3 + (90 + 600) * 1000); // paused when the cap was reached
  assert.equal(W.elapsedSec(c, back), 60 + 90 + 600);
  let r = W.resume(c, back);
  assert.equal(r.autoPause, undefined);
  r = W.endRest(r, back + 1000);
  assert.equal(r.log[0].restTaken, 90 + 600 + 1);
  const s = W.toSession(r, back + 120e3);
  assert.ok(s.minutes < 20, `minutes ${s.minutes}`);
  assert.equal(s.breakdown.pause, 0); // time away is not a pause either
});

test('v40: a set left open for hours, and a hand pause, are left alone or capped as they should', () => {
  const t0 = 1e12;
  let w = W.newWorkout(routine, exercises, { now: t0 });
  assert.ok(W.capIdle(w, t0 + 3 * H).autoPause);
  w = W.pause(w, t0 + 60e3);
  assert.equal(W.capIdle(w, t0 + 3 * H), w); // already paused by hand
  assert.equal(W.capIdle({ ...W.newWorkout(routine, exercises, { now: t0 }), trial: true }, t0 + 3 * H).autoPause, undefined);
});

test('v40: Correggi i tempi takes the dead time out of a saved session, or sets the minutes by hand', () => {
  const s = {
    id: 's', start: 0, end: 53 * H, minutes: 53 * 60,
    breakdown: { work: 600, rest: 52 * 3600 + 1200, walk: 300, pause: 0 },
    sets: [
      { exerciseId: 'a', n: 1, reps: 10, dur: 60, restTaken: 90, restPlanned: 90 },
      { exerciseId: 'a', n: 2, reps: 10, dur: 60, restTaken: 52 * 3600, restPlanned: 90 },
      { exerciseId: 'a', n: 3, reps: 10, dur: 60 },
    ],
  };
  const idle = M.idleInSession(s);
  assert.equal(idle, 52 * 3600 - 690);
  const t = M.trimSession(s);
  assert.equal(t.sets[1].restTaken, 690);
  assert.equal(t.breakdown.rest, 52 * 3600 + 1200 - idle);
  assert.equal(t.minutes, Math.round((53 * 3600 - idle) / 60));
  assert.equal(M.idleInSession(t), 0);
  assert.equal(M.trimSession(t), t);
  const h = M.setSessionMinutes(t, 70);
  assert.equal(h.minutes, 70);
  assert.equal(h.breakdown.work + h.breakdown.rest + h.breakdown.walk, 70 * 60);
});

test('v44: after Riprendi the workout does not pause itself again straight away', () => {
  const t0 = 1e12;
  let w = W.newWorkout(routine, exercises, { now: t0 });
  w = W.completeStep(w, { reps: 10 }, t0 + 60e3);
  const back = t0 + 60e3 + 2 * H;
  w = W.resume(W.capIdle(w, back), back);
  assert.equal(W.capIdle(w, back + 5e3), w);
  assert.equal(W.capIdle(w, back + 14 * 60e3), w);
  const again = W.capIdle(w, back + 16 * 60e3);
  assert.ok(again.autoPause); // away again: 15 minutes after Riprendi
  assert.equal(again.pausedAt, back + 15 * 60e3);
});
