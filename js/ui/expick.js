// v40: the catalogue inside every exercise picker (Cambia esercizio, Ho fatto un altro esercizio, + Un esercizio,
// Aggiungi esercizio). Rows of the catalogue carry data-cat; picking one makes it one of yours (or finds the one you
// already have), so the rest of the app only ever sees your exercises.
import { live, upsert, uid } from '../store.js';
import { t, getLang } from '../i18n.js';
import { esc } from './format.js';
import { loadCatalog, searchCatalog, nameIn, exerciseFrom, yoursFor } from '../catalog.js';
import { regionColor, regionName, muscleName, musclesOf } from '../body.js';
import { training } from '../data.js';

/** The catalogue, or [] when it can't be read (it ships with the app, so this is rare). */
export async function catalogList() {
  try { return await loadCatalog(); } catch { return []; }
}

const fold = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

/** Does one of your exercises match the search? Every word, accents ignored, in its name or where it is. */
export function matches(ex, q, extra = '') {
  const ws = fold(q).split(' ').filter(Boolean);
  const hay = fold(`${ex.name} ${extra}`);
  return ws.every((w) => hay.includes(w));
}

/**
 * Catalogue entries that are not yours yet: those matching q, or (no q) those for the same muscle as `like`.
 * cardio: only cardio when true, none when false.
 */
export function catalogFor(list, { q = '', like = null, cardio = false, limit = 40, skipNames = [] } = {}) {
  const mine = live('exercises');
  const skip = new Set(skipNames.map(fold));
  const ok = (c) => (c.type === 'cardio') === cardio && !yoursFor(c, mine) && !skip.has(fold(c.it || '')) && !skip.has(fold(c.en));
  if (q) return searchCatalog(list, q).filter(ok).slice(0, limit);
  const main = like ? musclesOf(like)[0] : null;
  if (!main) return [];
  // the same kind of equipment first (a machine for a machine), the ones with an Italian name before the rest
  const eq = like.type === 'weights' ? like.equipment : like.type;
  const kind = (c) => (c.type === 'weights' ? c.equipment : c.type);
  return list.filter((c) => ok(c) && c.muscle === main)
    .map((c, i) => ({ c, k: (kind(c) === eq ? 0 : 1) + (c.it ? 0 : 2), i })).sort((a, b) => a.k - b.k || a.i - b.i).map((x) => x.c).slice(0, limit);
}

/** A catalogue row, in the look of .ax-row. sel = it is ticked (Aggiungi esercizio). */
export function catRow(c, { sel = null } = {}) {
  const lang = getLang();
  const sub = [c.muscle ? muscleName(c.muscle, lang) : regionName(c.region, lang), c.type === 'weights' ? t(`eq_${c.equipment}`) : t(`type_${c.type}`)].filter(Boolean).join(' · ');
  return `<button type="button" class="ax-row cat${sel ? ' sel' : ''}" data-cat="${esc(c.id)}"${sel != null ? ` aria-pressed="${Boolean(sel)}"` : ''} style="--c:${regionColor(c.region)}"><span class="dot"></span>
    <span class="tx"><b>${esc(nameIn(c, lang))}</b><small>${esc(sub)}</small></span>${sel != null ? '<span class="ck">✓</span>' : `<span class="mn cat-new">${esc(t('catNew'))}</span>`}</button>`;
}

/** Your exercise for a catalogue entry: the one you have, else a new one made from it. */
export function adopt(list, catId) {
  const c = list.find((x) => x.id === catId);
  if (!c) return null;
  return yoursFor(c, live('exercises')) || upsert('exercises', { id: uid(), ...exerciseFrom(c, getLang(), training().rest) });
}
