// Pictures of exercises, from free-exercise-db (public domain): a small index ships with the app
// (lib/exercise-pictures.json) and the pictures load from the project's GitHub address the first time they're shown;
// the service worker keeps them for offline use. An exercise stores its choice as
//   picture: { lib: 'fedb', id, name, n }   (n = how many frames: start and end)   or   picture: { none: true }
// Exercises have Italian (or the person's own) names, so suggestions translate the usual Italian gym words first.

import { ART } from './art.js';
import { IT_NAMES } from './catalog-it.js';

let index = null;
let loading = null;

function useIndex(j) {
  byName = null; guessed.clear();
  index = { base: j.base, items: j.items.map(([id, name, equipment, category, muscle, n]) => ({ id, name, equipment, category, muscle, n, words: words(name) })) };
  return index;
}
/** For tests: the index as read from the file. */
export const setIndex = (j) => useIndex(j);

/** The index, loaded once. */
export function loadIndex() {
  if (index) return Promise.resolve(index);
  if (!loading) loading = fetch('lib/exercise-pictures.json').then((r) => r.json()).then(useIndex).catch((e) => { loading = null; throw e; });
  return loading;
}
export const indexReady = () => Boolean(index);

const BASE = 'https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/';
// v46: our own illustrations (a 3D clay figure, one picture per exercise) replace the photos wherever there is one:
// img/ex/<id>.webp, plus <id>.m.webp, the mask of the parts drawn in the theme's accent (plates, dumbbells, stacks).
const ART_DIR = 'img/ex/';
export const hasArt = (id) => ART.has(id);
export const isArt = (pic) => Boolean(pic && pic.id && ART.has(pic.id));
/** Address of a frame (0 = start, 1 = end); an illustration has one frame. */
export function frameUrl(pic, frame = 0) {
  if (!pic || pic.none || !pic.id) return '';
  if (ART.has(pic.id)) return `${ART_DIR}${encodeURIComponent(pic.id)}.webp`;
  return `${BASE}${encodeURIComponent(pic.id).replace(/%2F/g, '/')}/${Math.min(frame, (pic.n || 1) - 1)}.jpg`;
}
/** How many frames a picture has: 2 for the photos (start, end), 1 for an illustration. */
export const framesOf = (pic) => (isArt(pic) ? 1 : (pic && pic.n) || 1);
/** The exercise's picture: the one chosen, or (v46) the illustration of the catalogue entry it came from. */
export function pictureOf(ex) {
  if (!ex) return null;
  if (ex.picture && ex.picture.id) return ex.picture;
  if (ex.picture && ex.picture.none) return null;
  if (ex.catalogId && ART.has(ex.catalogId)) return { lib: 'fedb', id: ex.catalogId, name: ex.name, n: 1 };
  // v47: an exercise of yours that isn't linked to the catalogue (imported, typed in): the illustration of the
  // catalogue entry with the same name, otherwise the closest one once the index is there
  const id = artFor(ex);
  return id ? { lib: 'fedb', id, name: ex.name, n: 1, auto: true } : null;
}

// ---- v47: illustrations for exercises not linked to the catalogue ----
const fold = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
let byName = null;
const extraNames = [];
/** Names (Italian and English) of the entries that have an illustration but aren't in the index (catalog.js adds them). */
export function addArtNames(pairs) { for (const p of pairs) extraNames.push(p); byName = null; }
function nameMap() {
  if (byName) return byName;
  byName = new Map();
  for (const id of ART) byName.set(fold(id.replace(/_/g, ' ')), id);
  if (index) for (const it of index.items) if (ART.has(it.id)) byName.set(fold(it.name), it.id);
  for (const [id, name] of extraNames) if (ART.has(id)) byName.set(fold(name), id);
  for (const [id, it] of Object.entries(IT_NAMES)) if (ART.has(id)) byName.set(fold(it), id);
  return byName;
}
const guessed = new Map();
/** The illustration for an exercise by its name: the same name in the catalogue, or (index loaded) the best match. */
export function artFor(ex) {
  const key = `${ex.type || ''}|${ex.equipment || ''}|${fold(ex.name)}`;
  if (!fold(ex.name)) return null;
  if (guessed.has(key)) return guessed.get(key);
  let id = nameMap().get(fold(ex.name)) || null;
  if (!id && index) {
    const q = translate(ex.name);
    const qw = words(q).filter((w) => !/^\d+$/.test(w));
    let best = null; let bs = 0;
    for (const it of index.items) {
      if (!ART.has(it.id)) continue;
      const sc = score(it, q, ex);
      // every word of the name has to be in the entry's, so a guess is never a different exercise
      if (sc > bs && qw.length && qw.every((w) => it.words.includes(w))) { bs = sc; best = it; }
    }
    id = best ? best.id : null;
  }
  if (id || index) guessed.set(key, id); // without the index, try again once it's loaded
  return id;
}
export const hasPicture = (ex) => Boolean(pictureOf(ex));
const attr = (s) => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
/** The picture as HTML: a plain <img>, or for an illustration the <img> with its accent layer on top. */
export function picImg(url, attrs = 'alt=""') {
  if (!url) return '';
  if (!url.startsWith(ART_DIR)) return `<img src="${attr(url)}" ${attrs}>`;
  const mask = url.replace(/\.webp$/, '.m.webp');
  // the mask is set inline: a url() inside a custom property would resolve against css/, not the page
  const m = `url('${attr(mask)}')`;
  return `<span class="art"><img src="${attr(url)}" ${attrs}><i style="-webkit-mask-image:${m};mask-image:${m}"></i></span>`;
}

// ---- matching ----

// Italian (and common gym-Italian) → the words the library uses. Longest first.
const PHRASES = [
  // English names, nudged to the library's wording
  ['incline treadmill', 'jogging treadmill'], ['tapis roulant in salita', 'jogging treadmill'], ['french press', 'ez bar skullcrusher'], ['bench press', 'barbell bench press medium grip'], ['lat pulldown', 'wide grip lat pulldown'], ['barbell row', 'bent over barbell row'],
  ['lateral raise', 'side lateral raise'], ['skull crusher', 'ez bar skullcrusher'], ['romanian deadlift', 'romanian deadlift'], ['leg curl', 'lying leg curls'], ['hammer curl', 'hammer curls'],
  ['calf raise', 'standing calf raises'], ['cable fly', 'flat bench cable flyes'], ['chest press', 'leverage chest press'],
  ['curl su panca inclinata', 'incline dumbbell curl'], ['curl con bilanciere', 'barbell curl'], ['curl con manubri', 'dumbbell bicep curl'], ['curl a martello', 'hammer curls'],
  ['dip alle parallele', 'dips triceps version'], ['croci ai cavi', 'cable crossover'], ['crunch ai cavi', 'cable crunch'], ['push down ai cavi', 'triceps pushdown'],
  ['panca inclinata con manubri', 'incline dumbbell press'], ['panca inclinata', 'incline bench press'], ['panca declinata', 'decline bench press'], ['panca piana', 'bench press medium grip'], ['panca scott', 'preacher curl'],
  ['stacco rumeno', 'romanian deadlift'], ['stacco da terra', 'deadlift'], ['stacco', 'deadlift'], ['squat con bilanciere', 'barbell squat'], ['affondi in camminata', 'walking lunge'],
  ['alzate laterali', 'side lateral raise'], ['alzate frontali', 'front raise'], ['lento avanti', 'shoulder press'], ['lento dietro', 'behind the neck press'],
  ['lat machine', 'wide grip lat pulldown'], ['pulley basso', 'seated cable rows'], ['pulley', 'seated cable rows'], ['rematore con bilanciere', 'bent over barbell row'], ['rematore', 'row'],
  ['tapis roulant', 'treadmill'], ['ellittica', 'elliptical trainer'], ['cyclette', 'bicycling stationary'], ['bike', 'bicycling stationary'], ['vogatore', 'rowing stationary'], ['stepper', 'stairmaster'], ['rower', 'rowing stationary'], ['rowing machine', 'rowing stationary'], ['cross trainer', 'elliptical trainer'], ['exercise bike', 'bicycling stationary'], ['stationary bike', 'bicycling stationary'],
  // v47
  ['pec deck', 'butterfly'], ['hip abductor', 'thigh abductor'], ['hip adductor', 'thigh adductor'], ['abductor', 'thigh abductor'], ['adductor', 'thigh adductor'],
  ['rear delt machine', 'reverse machine flyes'], ['reverse pec deck', 'reverse machine flyes'], ['pressa', 'leg press'], ['seduto', 'seated'], ['seduta', 'seated'], ['in piedi', 'standing'],
  ['iperestensioni', 'hyperextensions back extensions'], ['ponte glutei', 'glute bridge'], ['trazioni', 'pullups'], ['piegamenti', 'pushups'], ['polpacci', 'calf raise'],
  ['french press', 'skullcrusher'], ['push down', 'triceps pushdown'], ['pushdown', 'triceps pushdown'], ['croci', 'flyes'], ['affondi', 'lunges'], ['addominali', 'crunch'], ['scrollate', 'shrug'],
  ['panca', 'bench press'], ['spalle', 'shoulder'], ['petto', 'chest'], ['schiena', 'back'], ['gambe', 'leg'], ['tricipiti', 'triceps'], ['bicipiti', 'biceps'], ['spinte', 'press'], ['in salita', 'incline'], ['inclinata', 'incline'], ['manubri', 'dumbbell'], ['manubrio', 'dumbbell'], ['bilanciere', 'barbell'], ['cavi', 'cable'], ['cavo', 'cable'], ['macchina', 'machine'],
];
const EQUIP = { barbell: 'barbell', dumbbell: 'dumbbell', cable: 'cable', machine: 'machine' };
const STOP = new Set(['the', 'a', 'with', 'on', 'to', 'and', 'of', 'con', 'su', 'al', 'ai', 'alla', 'alle', 'di', 'da', 'in']);

function words(s) {
  return String(s).toLowerCase().replace(/[^a-z0-9àèéìòù]+/g, ' ').trim().split(' ')
    .filter((w) => w && !STOP.has(w)).map((w) => (w.length > 4 && w.endsWith('s') ? w.slice(0, -1) : w));
}

/** The query in the library's words. */
export function translate(name) {
  let s = ` ${String(name).toLowerCase()} `;
  for (const [it, en] of PHRASES) s = s.replace(new RegExp(`(^|\\W)${it}(?=\\W|$)`, 'g'), `$1${en}`);
  return s.trim();
}

/** Score one library entry for a query (already translated) and an exercise (for its type and equipment). */
function score(item, q, ex) {
  let sc = 0;
  const name = item.name.toLowerCase();
  const phrase = q.toLowerCase();
  if (phrase && name.includes(phrase)) sc += 8;
  const qw = words(phrase);
  const hit = qw.filter((w) => item.words.includes(w)).length;
  sc += hit * 3;
  if (!hit) return 0;
  sc -= Math.max(0, item.words.length - hit) * 0.4; // prefer the plain version
  if (ex) {
    const eq = EQUIP[ex.equipment];
    if (ex.type === 'cardio') sc += item.category === 'cardio' ? 5 : -4;
    else if (item.category === 'cardio') sc -= 4;
    if (eq && (item.equipment === eq || (eq === 'machine' && /leverage|machine/i.test(item.name)))) sc += 2;
    if (ex.type === 'bodyweight' && item.equipment === 'body only') sc += 2;
  }
  if (item.category === 'stretching') sc -= 5;
  return sc;
}

/** Up to `limit` suggestions for an exercise, best first. */
export async function suggest(ex, { query = '', limit = 6 } = {}) {
  const ix = await loadIndex();
  const q = translate(query || ex?.name || '');
  return ix.items.map((it) => ({ it, sc: score(it, q, query ? null : ex) }))
    .filter((x) => x.sc > 0).sort((a, b) => b.sc - a.sc || a.it.name.length - b.it.name.length)
    .slice(0, limit).map((x) => x.it);
}

/** What an exercise stores when one is chosen. */
export const toPicture = (it) => ({ lib: 'fedb', id: it.id, name: it.name, n: it.n });
