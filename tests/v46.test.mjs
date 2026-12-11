// v46: our own 3D-clay illustrations replace the free-exercise-db photos for every catalogue exercise.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { ART } from '../js/art.js';
import { frameUrl, pictureOf, picImg, framesOf, hasPicture, isArt } from '../js/pictures.js';

test('v46: every id in js/art.js has its picture and its accent mask on disk', () => {
  assert.ok(ART.size >= 780, `only ${ART.size} illustrations`);
  const missing = [...ART].filter((id) => !existsSync(`img/ex/${id}.webp`) || !existsSync(`img/ex/${id}.m.webp`));
  assert.deepEqual(missing, []);
  assert.ok(ART.has('x_pendulum_squat') && ART.has('Barbell_Squat'));
});

test('v46: an exercise from the catalogue shows its illustration, even without a chosen picture', () => {
  const ex = { name: 'Squat', catalogId: 'Barbell_Squat' };
  assert.equal(hasPicture(ex), true);
  assert.equal(frameUrl(pictureOf(ex)), 'img/ex/Barbell_Squat.webp');
  assert.equal(framesOf(pictureOf(ex)), 1);
  assert.equal(pictureOf({ catalogId: 'Barbell_Squat', picture: { none: true } }), null);
  assert.equal(pictureOf({ name: 'Mine' }), null);
  // a picture chosen by hand wins, and a photo keeps its two frames
  const pic = { lib: 'fedb', id: '90_90_Hamstring', n: 2 };
  assert.equal(pictureOf({ catalogId: 'Barbell_Squat', picture: pic }), pic);
  assert.equal(isArt(pic), false);
  assert.equal(framesOf(pic), 2);
});

test('v46: an illustration comes with its accent layer, a photo is a plain image', () => {
  const art = picImg('img/ex/Barbell_Squat.webp', 'alt="x"');
  assert.match(art, /^<span class="art"><img src="img\/ex\/Barbell_Squat\.webp" alt="x"><i style="-webkit-mask-image:url\('img\/ex\/Barbell_Squat\.m\.webp'\);mask-image:url\('img\/ex\/Barbell_Squat\.m\.webp'\)"><\/i><\/span>$/);
  assert.equal(picImg('https://e.x/a.jpg'), '<img src="https://e.x/a.jpg" alt="">');
  assert.equal(picImg(''), '');
});

test('v46: the service worker keeps the illustrations and the app shell lists art.js', () => {
  const sw = readFileSync('sw.js', 'utf8');
  assert.match(sw, /'js\/art\.js'/);
  assert.match(sw, /\/img\/ex\//);
  assert.match(readFileSync('css/style.css', 'utf8'), /\.art i\s*\{[^}]*mix-blend-mode:\s*multiply/);
});
