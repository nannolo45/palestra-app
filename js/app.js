// Palestra: start-up, routing, redrawing, sync triggers and the Update bar.
import './sortable.js';
import { state, load, onChange, COLLECTIONS } from './store.js';
import { t, getLang } from './i18n.js';
import { route, renderTabs, setActiveTab, paint, placeTopActions, paintNavSync } from './shell.js';
import { syncNow, isConfigured, isSyncing } from './sync.js';
import { isDragging as isSorting } from './sortable.js';
import { isDropDragging } from './ui/dropdrag.js';
const isDragging = () => isSorting() || isDropDragging();
import { routinesView, routineView, routineEditView } from './views/routines.js';
import { todayView } from './views/today.js';
import { exercisesView, exerciseView } from './views/exercises.js';
import { gymView } from './views/gym.js';
import { historyView, sessionView } from './views/history.js';
import { settingsView } from './views/settings.js';
import { plansView, planView } from './views/plans.js';
import { importView, importIncoming } from './views/import.js';
import { initWorkout, startView, workoutView, hasActive, activeWorkout, leaveWorkoutScreens, tryView, miniBar, miniTick } from './views/workout.js';
import { refreshEstimates } from './data.js';
import { refreshActiveWeek } from './plans.js';
import { applyTheme, setWorkoutMode } from './theme.js';
import { loadPhotos } from './photos.js';
import { picturesView } from './views/pictures.js';
import { esc } from './ui/format.js';
import { toast } from './ui/dialogs.js';
import { icon } from './ui/icons.js';

const $ = (sel) => document.querySelector(sel);
let current = null; // the view on screen: { html, bind, leave, tick, dark }
let currentKey = '';

function viewFor(r) {
  switch (r.name) {
    case 'today': return todayView();
    case 'routines': return routinesView(r.query);
    case 'routine': return r.sub === 'edit' ? routineEditView(r.id) : routineView(r.id);
    case 'exercises': return exercisesView(r.query);
    case 'pictures': return picturesView();
    case 'exercise': return exerciseView(r.id, r.query);
    case 'gym': return gymView(r.query);
    case 'history': return historyView(r.query);
    case 'session': return sessionView(r.id);
    case 'settings': return settingsView(r.id, r.sub);
    case 'plans': return plansView(r.query);
    case 'plan': return planView(r.id);
    case 'import': return importView(r.query);
    case 'start': return startView(r.id, r.query);
    case 'try': return tryView(r.id, r.query);
    case 'workout': return workoutView();
    default: return todayView();
  }
}

function resumeBanner(r) {
  if (!hasActive() || r.name === 'workout' || r.name === 'start' || r.name === 'try') return '';
  return miniBar();
}

export function render() {
  const view = $('#view');
  const r = route();
  const key = `${r.name}/${r.id || ''}/${r.sub || ''}`;
  if (key !== currentKey) {
    current?.leave?.();
    if (r.name !== 'start') leaveWorkoutScreens();
  }
  currentKey = key;
  document.documentElement.lang = getLang();
  current = viewFor(r);
  const dark = Boolean(current.dark);
  document.body.classList.toggle('mode-workout', dark);
  setWorkoutMode(dark);
  setActiveTab(r.name);
  paint(view, resumeBanner(r) + current.html, (v) => { current.bind?.(v); placeTopActions(v); });
  paintNavSync(isSyncing());
}

// Redraw after data changes, unless the person is in the middle of something.
let pending = false;
function renderIfSafe() {
  const ae = document.activeElement;
  const typing = ae && (ae.tagName === 'INPUT' || ae.tagName === 'TEXTAREA' || ae.tagName === 'SELECT') && $('#view').contains(ae);
  // the workout screen and an exercise card being edited only redraw on their own actions
  const rn = route();
  if (current?.dark || rn.name === 'exercise' || rn.name === 'import' || (rn.name === 'settings' && rn.id && rn.id !== 'everyday' && rn.id !== 'data')) return;
  if (isDragging() || $('#modal')?.open || typing) { pending = true; return; }
  pending = false;
  render();
}
setInterval(() => { if (pending) renderIfSafe(); }, 800);

// Clocks in workout mode tick without redrawing the page.
setInterval(() => { if (current?.tick) current.tick($('#view')); else miniTick(); }, 250);

let syncTimer = null;
function scheduleSync(ms = 4000) {
  clearTimeout(syncTimer);
  syncTimer = setTimeout(() => syncNow(), ms);
}

// ---- Update bar (as in Ricette) ----

function showUpdateBar(worker) {
  let bar = $('#update-bar');
  if (!bar) {
    bar = document.createElement('div');
    bar.id = 'update-bar';
    bar.setAttribute('role', 'status');
    document.body.appendChild(bar);
  }
  bar.innerHTML = `<span>${esc(t('updateReady'))}</span><button type="button">${esc(t('update'))}</button>`;
  bar.querySelector('button').onclick = () => { worker.postMessage({ type: 'SKIP_WAITING' }); };
  bar.classList.add('show');
}

async function registerSW() {
  if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;
  let reg;
  try { reg = await navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }); } catch { return; }
  if (!reg) return;
  const watch = (w) => {
    if (!w) return;
    const ready = () => { if (w.state === 'installed' && navigator.serviceWorker.controller) showUpdateBar(w); };
    w.addEventListener('statechange', ready);
    ready();
  };
  if (reg.waiting && navigator.serviceWorker.controller) {
    // a fresh start with no workout running: switch to the new version straight away
    if (!hasActive()) reg.waiting.postMessage({ type: 'SKIP_IF_ALONE' });
    else showUpdateBar(reg.waiting);
  }
  reg.addEventListener('updatefound', () => watch(reg.installing));
  let reloading = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!reloading) { reloading = true; location.reload(); } });
  setInterval(() => reg.update().catch(() => {}), 30 * 60 * 1000);
}

// Swiping left or right on an Allenamento list goes to the next or previous tab (not on group tags, fields, dragging).
function initTrainSwipe() {
  const order = ['plans', 'routines', 'exercises'];
  let sx = null; let sy = 0;
  const view = $('#view');
  view.addEventListener('touchstart', (e) => {
    const el = e.target;
    if (!order.includes(route().name) || e.touches.length !== 1 || el.closest('.kit-tags, input, textarea, select, [data-sortable], .no-swipe')) { sx = null; return; }
    sx = e.touches[0].clientX; sy = e.touches[0].clientY;
  }, { passive: true });
  view.addEventListener('touchend', (e) => {
    if (sx == null || isDragging()) { sx = null; return; }
    const dx = e.changedTouches[0].clientX - sx; const dy = e.changedTouches[0].clientY - sy;
    sx = null;
    if (Math.abs(dx) < 70 || Math.abs(dx) < Math.abs(dy) * 2) return;
    const j = order.indexOf(route().name) + (dx < 0 ? 1 : -1);
    if (j >= 0 && j < order.length) location.hash = `#/${order[j]}`;
  }, { passive: true });
}

// ---- start ----

/** The text in ?text= (and ?title=, ?url=, which some apps use instead), taken out of the address. */
function takeIncoming() {
  const q = new URLSearchParams(location.search);
  const text = [q.get('text'), q.get('url')].filter(Boolean).join('\n').trim();
  if (!q.has('text') && !q.has('title') && !q.has('url')) {
    // the app may reload itself right away (a new version taking over): the text waits in sessionStorage
    try { return sessionStorage.getItem('palestra-incoming') || ''; } catch { return ''; }
  }
  history.replaceState(null, '', location.pathname + location.hash);
  try { if (text) sessionStorage.setItem('palestra-incoming', text); } catch { /* private mode */ }
  return text;
}

async function init() {
  await load();
  applyTheme();
  await loadPhotos();
  await initWorkout();
  renderTabs();
  onChange((kind) => {
    if (kind === 'settings') renderTabs();
    if (COLLECTIONS.includes(kind) || kind === 'meta' || kind === 'settings' || kind === 'reset') {
      if (COLLECTIONS.includes(kind) && kind !== 'prefs') scheduleSync();
      if (kind === 'prefs') scheduleSync();
      renderIfSafe();
    } else if (kind === 'meta-time') renderIfSafe();
  });
  window.addEventListener('palestra:render', () => render());
  // a sheet just closed: show what it changed
  for (const d of ['#modal']) $(d)?.addEventListener('close', () => setTimeout(() => { if (pending) renderIfSafe(); }, 0));
  document.addEventListener('close', (e) => { if (e.target?.id === 'confirm' && pending) setTimeout(renderIfSafe, 0); }, true);
  window.addEventListener('hashchange', render);
  initTrainSwipe();
  // the desktop layout changes the markup (sidebar, master-detail), so redraw when crossing 960px
  try { matchMedia('(min-width: 960px)').addEventListener('change', () => render()); } catch { /* old browsers */ }
  window.addEventListener('online', () => syncNow());
  // an A/B workout: on a new week, Everyday gets that week's days
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') { refreshActiveWeek(); if (isConfigured() && !hasActive()) syncNow(); } });
  // v36: a scheda or workout shared to Palestra (share menu, or a link with ?text=): open it in Importa
  const incoming = takeIncoming();
  if (incoming && importIncoming(incoming)) { location.hash = '#/import'; setTimeout(() => toast(t('sharedIn')), 300); }
  // A workout left running: go back to it.
  else if (hasActive() && !location.hash.startsWith('#/workout') && !location.hash.startsWith('#/start')) location.hash = '#/workout';
  refreshActiveWeek();
  render();
  refreshEstimates();
  registerSW();
  if (isConfigured()) syncNow();
}

init();
