// The exercise catalogue (v27): free-exercise-db (the same as the pictures, public domain), about 750 exercises
// without the stretches, with Italian names for the usual ones (catalog-it.js). Each one already knows its muscle,
// equipment and pictures; adding it makes it one of yours (exercises[].catalogId).
import { loadIndex, hasArt, addArtNames } from './pictures.js';
import { IT_NAMES } from './catalog-it.js';
import { regionOfMuscle } from './body.js';

const MUSCLE = { abdominals: 'abs', abductors: 'glutes', neck: 'traps' };
// v40: entries whose muscle in free-exercise-db is plainly wrong
const MUSCLE_FIX = { Cable_Hip_Adduction: 'adductors' };
const fold = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

function typeOf(x) {
  if (x.category === 'cardio') return { type: 'cardio' };
  switch (x.equipment) {
    case 'barbell': case 'e-z curl bar': return { type: 'weights', equipment: 'barbell' };
    case 'dumbbell': case 'kettlebells': return { type: 'weights', equipment: 'dumbbell' };
    case 'cable': return { type: 'weights', equipment: 'cable' };
    case 'machine': return { type: 'weights', equipment: 'machine' };
    default: return { type: 'bodyweight' };
  }
}
function cardioKind(name) {
  const n = fold(name);
  if (/treadmill|running|walking|jogging/.test(n)) return 'treadmill';
  if (/bik|bicycl/.test(n)) return 'bike';
  if (/elliptical/.test(n)) return 'elliptical';
  if (/rowing/.test(n)) return 'rower';
  if (/stair|step mill/.test(n)) return 'stepper';
  return 'custom';
}

// v40: common gym machines and moves that free-exercise-db doesn't have (no pictures): [id, it, en, muscle, type, equipment]
const EXTRA = [
  ['x_pendulum_squat', 'Pendulum squat', 'Pendulum squat', 'quadriceps', 'weights', 'machine'],
  ['x_belt_squat', 'Belt squat', 'Belt squat', 'quadriceps', 'weights', 'machine'],
  ['x_v_squat', 'V-squat alla macchina', 'V-squat machine', 'quadriceps', 'weights', 'machine'],
  ['x_reverse_hack', 'Hack squat inverso', 'Reverse hack squat', 'glutes', 'weights', 'machine'],
  ['x_horizontal_leg_press', 'Pressa orizzontale', 'Horizontal leg press', 'quadriceps', 'weights', 'machine'],
  ['x_single_leg_press', 'Leg press a una gamba', 'Single-leg leg press', 'quadriceps', 'weights', 'machine'],
  ['x_bulgarian', 'Squat bulgaro con manubri', 'Bulgarian split squat', 'quadriceps', 'weights', 'dumbbell'],
  ['x_trap_bar_deadlift', 'Stacco con trap bar', 'Trap bar deadlift', 'quadriceps', 'weights', 'barbell'],
  ['x_db_rdl', 'Stacco rumeno con manubri', 'Dumbbell Romanian deadlift', 'hamstrings', 'weights', 'dumbbell'],
  ['x_hip_thrust_machine', 'Hip thrust alla macchina', 'Hip thrust machine', 'glutes', 'weights', 'machine'],
  ['x_smith_hip_thrust', 'Hip thrust al multipower', 'Smith machine hip thrust', 'glutes', 'weights', 'machine'],
  ['x_glute_machine', 'Glute machine (slanci dietro)', 'Glute kickback machine', 'glutes', 'weights', 'machine'],
  ['x_back_ext_machine', 'Lombari alla macchina', 'Back extension machine', 'lower back', 'weights', 'machine'],
  ['x_chest_supported_row', 'Rematore con appoggio al petto (macchina)', 'Chest-supported row machine', 'middle back', 'weights', 'machine'],
  ['x_seated_row_machine', 'Pulley alla macchina', 'Seated row machine', 'middle back', 'weights', 'machine'],
  ['x_plate_pulldown', 'Lat machine a leve', 'Plate-loaded lat pulldown', 'lats', 'weights', 'machine'],
  ['x_assisted_pullup', 'Trazioni assistite alla macchina', 'Assisted pull-up machine', 'lats', 'weights', 'machine'],
  ['x_meadows_row', 'Meadows row', 'Meadows row', 'middle back', 'weights', 'barbell'],
  ['x_seal_row', 'Seal row', 'Seal row', 'middle back', 'weights', 'barbell'],
  ['x_assisted_dip', 'Dip assistite alla macchina', 'Assisted dip machine', 'triceps', 'weights', 'machine'],
  ['x_seated_dip', 'Dip machine seduto', 'Seated dip machine', 'triceps', 'weights', 'machine'],
  ['x_triceps_machine', 'Tricipiti alla macchina', 'Triceps extension machine', 'triceps', 'weights', 'machine'],
  ['x_biceps_machine', 'Bicipiti alla macchina', 'Biceps curl machine', 'biceps', 'weights', 'machine'],
  ['x_bayesian_curl', 'Curl bayesiano al cavo', 'Bayesian cable curl', 'biceps', 'weights', 'cable'],
  ['x_lateral_machine', 'Alzate laterali alla macchina', 'Lateral raise machine', 'shoulders', 'weights', 'machine'],
  ['x_cable_lateral', 'Alzate laterali al cavo in piedi', 'Standing cable lateral raise', 'shoulders', 'weights', 'cable'],
  ['x_cable_y_raise', 'Y raise al cavo', 'Cable Y raise', 'shoulders', 'weights', 'cable'],
  ['x_landmine_press', 'Landmine press', 'Landmine press', 'shoulders', 'weights', 'barbell'],
  ['x_dead_bug', 'Dead bug', 'Dead bug', 'abdominals', 'bodyweight', null],
];
// v47: so an exercise of yours with one of these names gets its illustration
addArtNames(EXTRA.flatMap(([id, it, en]) => [[id, en], [id, it]]));
const extraEntries = () => EXTRA.map(([id, it, en, m, type, equipment]) => {
  const muscle = MUSCLE[m] || m;
  return { id, en, it, muscle, region: regionOfMuscle(muscle) || 'unsorted', type, ...(equipment ? { equipment } : {}), n: 0, rank: 0, words: fold(`${it} ${en}`) };
});

let cat = null;
/** The catalogue, loaded once: [{ id, en, it, muscle, region, type, equipment, n, words }]. */
export async function loadCatalog() {
  if (cat) return cat;
  const idx = await loadIndex();
  cat = idx.items.filter((x) => x.category !== 'stretching').map((x) => {
    const muscle = MUSCLE_FIX[x.id] || MUSCLE[x.muscle] || x.muscle || null;
    const it = IT_NAMES[x.id] || null;
    return { id: x.id, en: x.name, it, muscle, region: x.category === 'cardio' ? 'cardio' : regionOfMuscle(muscle) || 'unsorted', ...typeOf(x), n: x.n, rank: it ? 0 : 1, words: fold(`${it || ''} ${x.name}`) };
  });
  const have = new Set(cat.map((c) => fold(c.en)));
  cat = [...cat, ...extraEntries().filter((c) => !have.has(fold(c.en)))].sort((a, b) => a.rank - b.rank || (a.it || a.en).localeCompare(b.it || b.en));
  return cat;
}
export const catalogReady = () => Boolean(cat);
export const nameIn = (c, lang) => (lang === 'it' && c.it ? c.it : c.en);

/** Search in Italian and English; every word has to match somewhere. */
export function searchCatalog(list, q, { region = '', equipment = '' } = {}) {
  const ws = fold(q).split(' ').filter(Boolean);
  const found = list.filter((c) => (!region || c.region === region) && (!equipment || (equipment === 'bodyweight' ? c.type === 'bodyweight' : c.equipment === equipment))
    && ws.every((w) => c.words.includes(w)));
  if (!ws.length) return found;
  return found
    // v40: the likeliest first: a name that starts with the search, then shorter (more common) names
    .map((c) => { const n = fold(c.it || c.en); return { c, k: (n.startsWith(ws[0] || '') ? 0 : 1) + (c.it ? 0 : 0.5), len: n.length }; })
    .sort((a, b) => a.k - b.k || a.len - b.len)
    .map((x) => x.c);
}

/** The exercise record for a catalogue entry. */
export function exerciseFrom(c, lang, rest = 90) {
  const ex = { name: nameIn(c, lang), type: c.type, muscles: c.type === 'cardio' || !c.muscle ? [] : [c.muscle], notes: '', increase: { mode: 'type' }, catalogId: c.id, ...(c.n !== 0 || hasArt(c.id) ? { picture: { lib: 'fedb', id: c.id, name: c.en, n: c.n || 1 } } : {}) };
  if (c.type === 'weights') ex.equipment = c.equipment;
  if (c.type === 'cardio') ex.cardio = { kind: cardioKind(c.en), targets: {} };
  if (c.type !== 'cardio') ex.defaultRest = rest;
  return ex;
}

/** Which of your exercises is this entry? (by its link, or by the same name in either language) */
export function yoursFor(c, mine) {
  return mine.find((e) => e.catalogId === c.id) || mine.find((e) => !e.catalogId && (fold(e.name) === fold(c.en) || (c.it && fold(e.name) === fold(c.it))));
}
