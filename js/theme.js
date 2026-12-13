// The look (v45): a theme (Svizzero, Grafite, Salvia, Sabbia), light / dark / automatic, and the choices in
// Impostazioni → Tema (accent, typeface, weights, density, the workout screen). All of it stays on this device:
// the mode in localStorage "palestra-theme" (the guide pages read it too), the rest in "palestra-look".
// index.html applies the saved look before the first paint from "palestra-look".pre, which applyLook() keeps up to date.
// The colours and type of each theme are in css/themes.css.
import { nativeBars, nativeIcon } from './native.js';

export const MODES = ['auto', 'light', 'dark'];
export const THEMES = ['svizzero', 'grafite', 'salvia', 'sabbia'];
/** The theme's own mode when the mode is automatic and the phone says nothing: Grafite is a dark theme. */
const NATIVE_DARK = { grafite: true };
/** Accents: [colour, text on it]. '' = the theme's own. */
export const ACCENTS = {
  giallo: ['#E9BC2E', '#17181B'], blu: ['#2F5BD3', '#FFFFFF'], verde: ['#2F7D4F', '#FFFFFF'],
  terracotta: ['#B04F2C', '#FFFFFF'], viola: ['#6B4FD8', '#FFFFFF'], rosso: ['#C8372D', '#FFFFFF'],
};
export const FONTS = { inter: "'Inter'", intertight: "'Inter Tight'", manrope: "'Manrope'", jakarta: "'Plus Jakarta Sans'" };
/** The typeface each theme uses by default (the same as css/themes.css). */
export const THEME_FONT = { svizzero: 'inter', grafite: 'intertight', salvia: 'manrope', sabbia: 'jakarta' };
export const TITLE_W = { light: 400, medium: 500, strong: 650 };
export const NUM_W = { light: 300, medium: 450, strong: 600 };
export const DEFAULT_LOOK = { theme: 'svizzero', accent: '', font: '', title: '', num: '', density: '', workout: 'theme' };

const KEY = 'palestra-theme';
const LOOK = 'palestra-look';
const MQ = typeof matchMedia === 'function' ? matchMedia('(prefers-color-scheme: dark)') : null;
let mode = 'auto';
let look = { ...DEFAULT_LOOK };
try {
  mode = localStorage.getItem(KEY) || localStorage.getItem('palestraTheme') || 'auto'; // v14–v15 used "palestraTheme"
  localStorage.removeItem('palestraTheme');
  look = clean(JSON.parse(localStorage.getItem(LOOK) || '{}'));
} catch { /* no storage */ }
let workout = false;
let iconLook = ''; // the theme and accent last sent to the Android app's launcher icon

function clean(x = {}) {
  const pick = (v, ok) => (ok.includes(v) ? v : '');
  return {
    theme: THEMES.includes(x.theme) ? x.theme : DEFAULT_LOOK.theme,
    accent: pick(x.accent, Object.keys(ACCENTS)), font: pick(x.font, Object.keys(FONTS)),
    title: pick(x.title, Object.keys(TITLE_W)), num: pick(x.num, Object.keys(NUM_W)),
    density: pick(x.density, ['comfy', 'dense']), workout: x.workout === 'dark' ? 'dark' : 'theme',
  };
}

export const themeChoice = () => (MODES.includes(mode) ? mode : 'auto');
export const lookChoice = () => ({ ...look });
export const systemDark = () => Boolean(MQ?.matches);
export const isDark = () => (themeChoice() === 'auto' ? (MQ ? systemDark() : Boolean(NATIVE_DARK[look.theme])) : themeChoice() === 'dark');
/** Is the screen on now dark? (the workout screen can be dark on a light theme) */
const screenDark = () => isDark() || (workout && look.workout === 'dark');
export const isDense = (l = look) => (l.density ? l.density === 'dense' : l.theme === 'sabbia');

/** What <html> gets for a look: classes past light/dark, and the inline custom properties. */
export function lookAttrs(l = look) {
  const cls = [isDense(l) ? 'dense' : '', l.workout === 'dark' ? 'wo-dark' : ''].filter(Boolean);
  const style = [];
  if (l.accent) style.push(`--acc-user:${ACCENTS[l.accent][0]}`, `--on-user:${ACCENTS[l.accent][1]}`);
  if (l.font) style.push(`--font-user:${FONTS[l.font]}`);
  if (l.title) style.push(`--w-title-user:${TITLE_W[l.title]}`);
  if (l.num) style.push(`--w-num-user:${NUM_W[l.num]}`);
  return { theme: l.theme, cls, style: style.join(';') };
}

/** Apply a mode (auto, light, dark) and/or a change to the look; both are saved. */
export function applyTheme(m = themeChoice(), patch = null) {
  mode = MODES.includes(m) ? m : 'auto';
  if (patch) look = clean({ ...look, ...patch });
  const a = lookAttrs();
  try {
    localStorage.setItem(KEY, mode);
    localStorage.setItem(LOOK, JSON.stringify({ ...look, pre: { ...a, nativeDark: Boolean(NATIVE_DARK[look.theme]) } }));
  } catch { /* no storage */ }
  const dark = isDark();
  const root = document.documentElement;
  root.dataset.theme = a.theme;
  root.classList.toggle('dark', dark); root.classList.toggle('light', !dark);
  root.classList.toggle('dense', a.cls.includes('dense'));
  root.classList.toggle('wo-dark', a.cls.includes('wo-dark'));
  root.style.cssText = a.style;
  // the phone's bars take the colour of the screen: the page, or the workout
  const css = getComputedStyle(root);
  const bar = (workout ? css.getPropertyValue('--d-bg') : css.getPropertyValue('--bg')).trim() || (dark ? '#0b0b0b' : '#ffffff');
  document.querySelectorAll('meta[name=theme-color]').forEach((x) => x.setAttribute('content', bar));
  nativeBars(screenDark());
  if (`${look.theme}/${look.accent}` !== iconLook) { iconLook = `${look.theme}/${look.accent}`; nativeIcon(look.theme, look.accent); }
}

/** Change only the look (Impostazioni → Tema). */
export const setLook = (patch) => applyTheme(themeChoice(), patch);
export const resetLook = () => { look = { ...DEFAULT_LOOK }; applyTheme(themeChoice(), {}); };

/** The workout screen follows the theme, or is always dark (Tema → Allenamento). */
export function setWorkoutMode(on) { if (on !== workout) { workout = on; applyTheme(); } }

MQ?.addEventListener?.('change', () => { if (themeChoice() === 'auto') applyTheme('auto'); });
