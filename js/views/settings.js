// Impostazioni: a status card, then one row per section, each opening its own page (as in Ricette).
import { state, saveSettings, setPref, pref, live, kvGet, COLLECTIONS, resetLocal } from '../store.js';
import { SOUNDS, alarmOf, playSound, unlockAudio } from '../sound.js';
import { gyms, gymName, mainGym, updateGym } from '../gyms.js';
import { t, LANGS, getLang } from '../i18n.js';
import { esc, fmtNum, dateTime } from '../ui/format.js';
import { icon } from '../ui/icons.js';
import { backLink, stepper, bindSteppers, stepVal, toggle, segmented, bold } from '../ui/parts.js';
import { askConfirm, toast } from '../ui/dialogs.js';
import { syncStatus } from '../shell.js';
import { syncNow, isSyncing, isConfigured, testConnection, clearFileCache, CONTRACT } from '../sync.js';
import { training, increaseSettings, refreshEstimates, bodyPrefs, exercises } from '../data.js';
import { INCREASE_STEP, plannedAhead, suggestWeight } from '../model.js';
import { activeInfo } from '../plans.js';

// Shown at the bottom of Settings. Keep in step with VERSION in sw.js: changing sw.js is what makes phones update.
import { themeChoice, applyTheme, lookChoice, setLook, resetLook, THEMES, ACCENTS, FONTS, THEME_FONT, isDark } from '../theme.js';
import { isNative } from '../native.js';

export const APP_VERSION = 'v50';
const VERSION = APP_VERSION;

function statusCard() {
  const st = syncStatus(isSyncing());
  const s = state.settings;
  const where = isConfigured() ? `${s.owner}/${s.repo}` : t('notConnected');
  const when = state.meta.lastSync ? dateTime(state.meta.lastSync) : t('neverSynced');
  const err = state.meta.lastError && state.meta.lastError !== 'network' ? ` · ${t(`err_${state.meta.lastError}`)}` : '';
  return `<section class="card status-card st-${st}" aria-label="${esc(t('syncStatus'))}">
    <span class="dot" aria-hidden="true"></span>
    <div class="row-text"><span class="row-title">${esc(t(`st_${st}`))}</span><span class="row-sub">${esc(`${where} · ${when}${err}`)}</span></div>
    ${isConfigured() ? `<button type="button" class="btn small" data-action="sync">${esc(t('sync'))}</button>` : `<a class="btn small primary" href="#/settings/github">${esc(t('connect'))}</a>`}
  </section>
  ${state.meta.contractNewer ? `<p class="warn">${esc(t('contractNewer'))}</p>` : ''}`;
}

/** The user guide is its own page next to the app (guide-it.html, guide-en.html), opened in the same tab. */
export const guideHref = () => `guide-${getLang() === 'en' ? 'en' : 'it'}.html`;

export function settingsView(sub, sub2) {
  if (sub === 'guide') { location.replace(guideHref()); return { html: '' }; }
  sub = { lang: 'look', backup: 'data' }[sub] || sub; // addresses from before v16
  if (sub && SUB[sub]) return SUB[sub](sub2);
  const inc = increaseSettings();
  const tr = training();
  const planned = plannedAhead(pref('planned', []));
  const lang = LANGS[getLang()];
  const theme = t({ auto: 'themeAuto', light: 'themeLight', dark: 'themeDark' }[themeChoice()]);
  const look = lookChoice();
  // one list, in groups; every row opens a page about one thing and says how it's set now
  const groups = [
    [t('grpConnections'), [
      ['github', 'link', t('set_github'), isConfigured() ? `${state.settings.owner}/${state.settings.repo}` : t('notConnected')],
      ['everyday', 'calcheck', t('set_everyday'), planned.length ? t('everydayPlannedN', planned.length) : t('everydayHow')],
    ]],
    [t('grpTraining'), [
      ['#/plans', 'calendar', t('plansTitle'), activeInfo() ? t('activeIs', activeInfo().plan.name) : t('noActivePlanShort')],
      ['increase', 'trend', t('set_increase'), `${inc.when === 'always' ? t('whenAlways') : t('whenDone')} · ${t('cat_machine').toLowerCase()} +${fmtNum(inc.steps.machine)} kg`],
      ['training', 'timer', t('set_training'), [t('restBetweenSetsShort', tr.rest), tr.vibrate ? t('vibration') : '', tr.wake ? t('screenOn') : ''].filter(Boolean).join(' · ')],
      ['body', 'user', t('set_body'), bodyPrefs() ? t('bodySub', fmtNum(bodyPrefs().kg), bodyPrefs().cm ? fmtNum(bodyPrefs().cm) : '–') : t('bodyNone')],
      ['gym', 'pin', t('set_gym'), [gyms().map(gymName).join(', '), 'kg, km/h'].join(' · ')],
    ]],
    [t('grpApp'), [
      ['theme', 'half', t('set_theme'), t('themeSub', t(`th_${look.theme}`), theme)],
      ['look', 'globe', t('set_langPics'), `${lang}${pref('pictures', true) === false ? ` · ${t('picHidden')}` : ''}`],
      ['#/import', 'arrowDown', t('importShort'), t('importSub')],
      ['data', 'download', t('set_data'), t('dataSub')],
      [guideHref(), 'book', t('set_guide'), t('guideSub')],
    ]],
  ];
  const html = `<header class="bar">${backLink('#/today', t('tab_today'))}</header>
    <h1 class="title">${esc(t('settings'))}</h1>
    <label class="search set-search">${icon('search', 18)}<input type="search" data-set-search placeholder="${esc(t('searchSettings'))}" aria-label="${esc(t('searchSettings'))}" autocomplete="off" enterkeyhint="search"></label>
    <div data-set-results hidden></div>
    <div data-set-groups>${statusCard()}
    ${groups.map(([h, rows]) => `<div class="set-sub-h">${esc(h)}</div>${setList(rows)}`).join('')}</div>
    <p class="version">Palestra ${VERSION}</p>`;
  return { html, bind: (view) => { bindStatus(view); bindSearch(view); } };
}

/** Rows that each open a page: icon, title, the current state, chevron. A key is a page here, or a full address. */
function setList(rows) {
  return `<nav class="set-list">${rows.map(([k, ic, title, sub]) => {
    const href = k.startsWith('#') || k.endsWith('.html') ? k : `#/settings/${k}`;
    return `<a class="set-row" href="${href}"><span class="set-ico" aria-hidden="true">${icon(ic)}</span><span class="set-text"><b>${esc(title)}</b><small>${esc(sub)}</small></span><span class="set-chev" aria-hidden="true">${icon('chevron', 18)}</span></a>`;
  }).join('')}</nav>`;
}

function bindStatus(view) {
  view.querySelector('[data-action=sync]')?.addEventListener('click', () => syncNow());
}

/** A settings page: ← the list it came from, then its title with its icon. */
function page(title, body, bind = () => {}, intro = '', { ic = '', back = ['#/settings', t('settings')] } = {}) {
  ic = ic || { [t('set_github')]: 'link', [t('set_increase')]: 'trend', [t('set_training')]: 'timer', [t('set_gym')]: 'pin', [t('set_everyday')]: 'calcheck' }[title] || '';
  return {
    html: `<a class="set-back" href="${back[0]}">← ${esc(back[1])}</a><h1 class="title set-title">${ic ? `<span class="set-ico" aria-hidden="true">${icon(ic)}</span>` : ''}${esc(title)}</h1>${intro ? `<p class="lead">${esc(intro)}</p>` : ''}${body}`,
    bind,
  };
}

// ---- v45: search in Impostazioni. Every page, and the things inside it, by name and by a few other words ----
const fold = (x) => String(x).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
function searchIndex() {
  // [address, icon, page title, words on that page (i18n keys or text), more words to find it by]
  const pages = [
    ['theme', 'half', t('set_theme'), ['modeTitle', 'accentTitle', 'fontTitle', 'titlesW', 'numsW', 'densityTitle', 'workoutLook', ...THEMES.map((x) => `th_${x}`)], t('kw_theme')],
    ['training', 'timer', t('set_training'), ['restBetweenSets', 'restBetweenExercises', 'beforeStart', 'alarmTitle', 'volume', 'tickLast3', 'alarmAgain', 'vibrateAtEnd', 'keepScreenOn', 'pausesTitle'], t('kw_training')],
    ['increase', 'trend', t('set_increase'), ['when', 'howMuchPerType'], t('kw_increase')],
    ['body', 'user', t('set_body'), ['bodyKg', 'bodyCm', 'bodySex', 'bodyLevel'], t('kw_body')],
    ['gym', 'pin', t('set_gym'), ['gymName', 'units', 'zonesAndMachines'], t('kw_gym')],
    ['github', 'link', t('set_github'), ['ghUser', 'ghRepo', 'ghBranch', 'ghToken', 'testConnection', 'disconnect'], t('kw_github')],
    ['everyday', 'calcheck', t('set_everyday'), ['contract', 'plannedByEveryday'], t('kw_everyday')],
    ['look', 'globe', t('set_langPics'), ['set_lang', 'picSetting', 'picSettingLabel'], t('kw_look')],
    ['data', 'download', t('set_data'), ['set_backup', 'downloadBackup', 'thisDevice', 'wipeDevice'], t('kw_data')],
    ['#/plans', 'calendar', t('plansTitle'), [], ''],
    ['#/import', 'arrowDown', t('importShort'), [], t('importSub')],
    [guideHref(), 'book', t('set_guide'), [], t('guideSub')],
  ];
  const rows = [];
  for (const [k, ic, title, items, more] of pages) {
    const words = items.map((x) => { const v = t(x); return typeof v === 'string' ? v : ''; }).filter(Boolean);
    rows.push({ k, ic, title, sub: words.slice(0, 4).join(' · '), hay: fold([title, ...words, more].join(' ')), page: true });
    for (const w of words) rows.push({ k, ic, title: w, sub: title, hay: fold(`${w} ${title}`) });
  }
  return rows;
}

function bindSearch(view) {
  const input = view.querySelector('[data-set-search]');
  const out = view.querySelector('[data-set-results]');
  const groups = view.querySelector('[data-set-groups]');
  if (!input) return;
  let index = null;
  input.addEventListener('input', () => {
    const q = fold(input.value.trim());
    groups.hidden = Boolean(q); out.hidden = !q;
    if (!q) { out.innerHTML = ''; return; }
    index ||= searchIndex();
    const words = q.split(/\s+/);
    const seen = new Set();
    const hits = index.filter((r) => words.every((w) => r.hay.includes(w)))
      // a page whose own name matches first, then things whose name starts with the query
      .sort((a, b) => (fold(b.title).startsWith(q) - fold(a.title).startsWith(q)) || (b.page - a.page))
      .filter((r) => { const id = `${r.k}|${r.title}`; if (seen.has(id)) return false; seen.add(id); return true; })
      .slice(0, 12);
    out.innerHTML = hits.length ? setList(hits.map((r) => [r.k, r.ic, r.title, r.sub])) : `<p class="muted set-none">${esc(t('noSettingFound', input.value.trim()))}</p>`;
  });
}

// ---- v45: Impostazioni → Tema ----
/** The colours of each theme for its card: [page, card, ink, accent], light and dark (the same as css/themes.css). */
const SWATCH = {
  svizzero: { light: ['#f6f6f4', '#ffffff', '#111111', '#111111'], dark: ['#0b0b0b', '#161616', '#f2f2f2', '#f2f2f2'] },
  grafite: { light: ['#f2f2f0', '#ffffff', '#17191b', '#7d6a3e'], dark: ['#0f1112', '#16181a', '#ececea', '#d9c79a'] },
  salvia: { light: ['#eef1ec', '#ffffff', '#1f2a22', '#3d6a4e'], dark: ['#121814', '#1a221d', '#e6ece7', '#8fc29f'] },
  sabbia: { light: ['#f3efe8', '#ffffff', '#1d1b18', '#d9a514'], dark: ['#181613', '#211e1a', '#f0ebe3', '#d9a514'] },
};

function themePage() {
  const l = lookChoice();
  const mode = isDark() ? 'dark' : 'light';
  const radios = (name, value, opts, cls = '') => `<div class="seg ${cls}" role="radiogroup" aria-label="${esc(name)}">${opts.map(([v, lab, style = '']) => `<label class="seg-opt"><input type="radio" name="${esc(name)}" value="${esc(v)}" ${v === value ? 'checked' : ''}><span${style ? ` style="${style}"` : ''}>${esc(lab)}</span></label>`).join('')}</div>`;
  const cards = THEMES.map((th) => {
    const [bg, card, ink, acc] = SWATCH[th][mode];
    const font = FONTS[THEME_FONT[th]];
    return `<label class="th-card${l.theme === th ? ' on' : ''}"><input type="radio" name="theme" value="${th}" ${l.theme === th ? 'checked' : ''}>
      <span class="th-sw" style="background:${bg};color:${ink};font-family:${font}" aria-hidden="true"><span class="th-sw-card" style="background:${card}"><i style="font-weight:${th === 'grafite' || th === 'svizzero' ? 300 : 500}">8 × 60</i><b style="background:${acc}"></b></span></span>
      <span class="th-name" style="font-family:${font}">${esc(t(`th_${th}`))}</span><small>${esc(t(`thd_${th}`))}</small></label>`;
  }).join('');
  const acc = [['', t('ofTheme')], ...Object.keys(ACCENTS).map((k) => [k, t(`acc_${k}`)])];
  const preview = `<div class="th-preview w-card" aria-hidden="true"><span class="eyebrow">${esc(t('previewTitle'))}</span>
      <b class="w-ex th-pv-ex">${esc(t('previewEx'))}</b><span class="th-pv-set">${esc(t('setNofM', 2, 4))}</span>
      <span class="th-pv-nums"><span class="stepper-value">8</span><small>×</small><span class="stepper-value">60</span><small>kg</small></span>
      <span class="btn yellow th-pv-done">${icon('check', 18)}${esc(t('doneSet'))}</span></div>`;
  const body = `<form class="stack form th-form" data-form="theme">
    <div class="th-cards" role="radiogroup" aria-label="${esc(t('themeWord'))}">${cards}</div>
    ${isNative() ? `<p class="muted small">${esc(t('iconHint'))}</p>` : ''}
    ${preview}
    <div class="field-head">${esc(t('modeTitle'))}</div>
    ${radios('mode', themeChoice(), [['auto', t('themeAuto')], ['light', t('themeLight')], ['dark', t('themeDark')]])}
    <p class="muted small">${esc(t('themeHint'))}</p>
    <div class="field-head">${esc(t('accentTitle'))}</div>
    <div class="acc-row" role="radiogroup" aria-label="${esc(t('accentTitle'))}">${acc.map(([k, lab]) => `<label class="acc-opt" title="${esc(lab)}"><input type="radio" name="accent" value="${k}" ${l.accent === k ? 'checked' : ''}><span class="acc-dot${k ? '' : ' theme'}" style="${k ? `background:${ACCENTS[k][0]}` : ''}"></span><small>${esc(lab)}</small></label>`).join('')}</div>
    <p class="muted small">${esc(t('accentHint'))}</p>
    <div class="field-head">${esc(t('fontTitle'))}</div>
    ${radios('font', l.font, [['', t('ofTheme')], ...Object.entries(FONTS).map(([k, f]) => [k, f.replace(/'/g, ''), `font-family:${f}`])], 'seg-wrap')}
    <div class="field-head">${esc(t('titlesW'))}</div>
    ${radios('title', l.title, [['', t('ofTheme')], ['light', t('w_light')], ['medium', t('w_medium')], ['strong', t('w_strong')]])}
    <div class="field-head">${esc(t('numsW'))}</div>
    ${radios('num', l.num, [['', t('ofTheme')], ['light', t('w_light')], ['medium', t('w_medium')], ['strong', t('w_strong')]])}
    <div class="field-head">${esc(t('densityTitle'))}</div>
    ${radios('density', l.density, [['', t('ofTheme')], ['comfy', t('dens_comfy')], ['dense', t('dens_dense')]])}
    <p class="muted small">${esc(t('densityHint'))}</p>
    <div class="field-head">${esc(t('workoutLook'))}</div>
    ${radios('workout', l.workout, [['theme', t('wl_theme')], ['dark', t('wl_dark')]])}
    <p class="muted small">${esc(t('workoutLookHint'))}</p>
    <button type="button" class="btn wide" data-action="reset-look">${esc(t('resetLook'))}</button>
  </form>`;
  return page(t('set_theme'), body, (view) => {
    const form = view.querySelector('[data-form=theme]');
    const val = (n) => form.querySelector(`[name=${n}]:checked`)?.value ?? '';
    const paintCards = () => {
      const m = isDark() ? 'dark' : 'light';
      form.querySelectorAll('.th-card').forEach((c) => {
        const th = c.querySelector('input').value; const [bg, card, ink, acc] = SWATCH[th][m];
        c.classList.toggle('on', c.querySelector('input').checked);
        const sw = c.querySelector('.th-sw'); sw.style.background = bg; sw.style.color = ink;
        c.querySelector('.th-sw-card').style.background = card; c.querySelector('.th-sw-card b').style.background = acc;
      });
    };
    form.addEventListener('change', (e) => {
      if (e.target.name === 'mode') applyTheme(e.target.value);
      else setLook({ theme: val('theme'), accent: val('accent'), font: val('font'), title: val('title'), num: val('num'), density: val('density'), workout: val('workout') || 'theme' });
      paintCards();
    });
    view.querySelector('[data-action=reset-look]').addEventListener('click', () => {
      resetLook();
      window.dispatchEvent(new CustomEvent('palestra:render'));
      toast(t('lookReset'));
    });
  }, t('themeIntro'), { ic: 'half' });
}

const SUB = {
  theme: themePage,
  github() {
    const s = state.settings;
    const body = `<form class="stack form" data-form="gh" autocomplete="off">
      <label class="field"><span>${esc(t('ghUser'))}</span><input id="gh-owner" name="owner" value="${esc(s.owner)}" autocapitalize="off" spellcheck="false"></label>
      <label class="field"><span>${esc(t('ghRepo'))}</span><input id="gh-repo" name="repo" value="${esc(s.repo || 'palestra-data')}" autocapitalize="off" spellcheck="false"></label>
      <label class="field"><span>${esc(t('ghBranch'))}</span><input id="gh-branch" name="branch" value="${esc(s.branch || 'main')}" autocapitalize="off" spellcheck="false"></label>
      <label class="field"><span>${esc(t('ghToken'))}</span><input id="gh-token" name="token" type="password" value="" placeholder="${esc(s.token ? t('tokenKeep', `…${s.token.slice(-4)}`) : 'github_pat_…')}" autocapitalize="off" spellcheck="false">
        <small class="muted">${esc(t('ghTokenHint'))}</small></label>
      <div class="button-row"><button class="btn primary" type="submit">${esc(t('saveAndSync'))}</button><button type="button" class="btn" data-action="test">${esc(t('testConnection'))}</button></div>
      <p class="muted" data-result role="status"></p>
      ${isConfigured() ? `<button type="button" class="btn danger-text wide" data-action="disconnect">${esc(t('disconnect'))}</button>` : ''}
    </form>`;
    return page(t('set_github'), body, (view) => {
      const form = view.querySelector('[data-form=gh]');
      const out = view.querySelector('[data-result]');
      const save = async () => {
        const patch = { owner: form.owner.value.trim(), repo: form.repo.value.trim() || 'palestra-data', branch: form.branch.value.trim() || 'main' };
        if (form.token.value.trim()) patch.token = form.token.value.trim();
        const changed = patch.owner !== s.owner || patch.repo !== s.repo || patch.branch !== s.branch;
        await saveSettings(patch);
        if (changed) await clearFileCache();
      };
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        await save();
        out.textContent = t('syncing');
        const res = await syncNow();
        out.textContent = res.ok ? t('syncOk') : res.error ? t(`err_${res.error}`) : res.offline ? t('st_offline') : '';
      });
      view.querySelector('[data-action=test]').addEventListener('click', async () => {
        await save();
        out.textContent = t('testing');
        const res = await testConnection();
        out.textContent = res.ok ? (res.private ? t('testOkPrivate') : t('testOkPublic')) : t(`err_${res.error}`);
      });
      view.querySelector('[data-action=disconnect]')?.addEventListener('click', async () => {
        if (!(await askConfirm({ text: t('disconnectQ'), ok: t('disconnect'), danger: true }))) return;
        await saveSettings({ token: '' });
        toast(t('disconnected'));
      });
    });
  },

  increase() {
    const inc = increaseSettings();
    const cats = ['machine', 'barbell', 'dumbbell', 'cable', 'bodyweight', 'cardio'];
    const unit = (c) => (c === 'bodyweight' ? t('repsShort') : c === 'cardio' ? 'min' : 'kg');
    const body = `<form class="stack form" data-form="inc">
      <h2 class="section-title">${esc(t('when'))}</h2>
      <div class="card">${segmented({ name: 'when', value: inc.when, options: [['done', t('whenDone')], ['always', t('whenAlways')]], label: t('when') })}
        <p class="card-foot">${esc(inc.when === 'always' ? t('whenAlwaysText') : t('whenDoneText'))}</p></div>
      <h2 class="section-title">${esc(t('howMuchPerType'))}</h2>
      <div class="card stack-rows">${cats.map((c) => stepper({ name: c, value: inc.steps[c], step: INCREASE_STEP[c], min: 0, unit: unit(c), label: `${t(`cat_${c}`)} · ${t(`catHint_${c}`)}` })).join('')}</div>
      <p class="muted small">${esc(t('stepsHint'))}</p>
    </form>`;
    return page(t('set_increase'), body, (view) => {
      const form = view.querySelector('[data-form=inc]');
      const save = () => {
        const steps = {};
        for (const c of cats) steps[c] = stepVal(form, c) ?? 0;
        setPref('increase', { when: form.querySelector('[name=when]:checked').value, steps });
      };
      bindSteppers(form, save);
      form.querySelectorAll('[name=when]').forEach((x) => x.addEventListener('change', save));
    }, t('increaseIntro'));
  },

  training() {
    const tr = training();
    const body = `<form class="stack form" data-form="tr">
      <div class="card stack-rows">
        ${stepper({ name: 'rest', value: tr.rest, step: 15, min: 0, unit: 's', label: t('restBetweenSets') })}
        ${stepper({ name: 'between', value: tr.between, step: 15, min: 0, unit: 's', label: t('restBetweenExercises') })}
      </div>
      <div class="field-head">${esc(t('beforeStart'))}</div>
      ${segmented({ name: 'start', value: tr.start === 'countdown' ? 'countdown' : 'overview', options: [['overview', t('startOverview')], ['countdown', t('startCountdown')]], label: t('beforeStart') })}
      <div class="card" data-cd ${tr.start === 'countdown' ? '' : 'hidden'}>${stepper({ name: 'countdown', value: tr.countdown ?? 15, step: 5, min: 5, unit: 's', label: t('countdownSecs') })}</div>
      <p class="muted small">${esc(t('beforeStartHint'))}</p>
      <div class="field-head">${esc(t('alarmTitle'))}</div>
      ${segmented({ name: 'alarm', value: alarmOf(tr), options: SOUNDS.map((k) => [k, t(`snd_${k}`)]), label: t('alarmTitle') })}
      <div class="card stack-rows">
        <label class="vol-row"><span>${esc(t('volume'))}</span><input type="range" name="volume" min="10" max="100" step="10" value="${esc(tr.volume ?? 80)}"><button type="button" class="btn small" data-action="test-sound">${icon('play', 14)}${esc(t('tryIt2'))}</button></label>
        ${toggle({ name: 'tick', checked: tr.tick !== false, label: t('tickLast3') })}
        ${toggle({ name: 'alarmAgain', checked: tr.alarmAgain !== false, label: t('alarmAgain') })}
        ${toggle({ name: 'vibrate', checked: tr.vibrate, label: t('vibrateAtEnd') })}
        ${toggle({ name: 'wake', checked: tr.wake, label: t('keepScreenOn'), hint: t('keepScreenOnHint') })}
      </div>
      <p class="muted small">${esc(t('alarmLimit'))}</p>
      <p class="muted small">${esc(t('trainingHint'))}</p>
      <div class="field-head">${esc(t('pausesTitle'))}</div>
      <div class="card">${stepper({ name: 'pauseDays', value: tr.pauseDays ?? 10, step: 1, min: 4, unit: t('daysUnit'), label: t('pauseAfter') })}</div>
      <p class="muted small">${esc(t('pauseAfterHint'))}</p>
    </form>`;
    return page(t('set_training'), body, (view) => {
      const form = view.querySelector('[data-form=tr]');
      const save = () => {
        const start = form.querySelector('[name=start]:checked')?.value || 'overview';
        form.querySelector('[data-cd]').hidden = start !== 'countdown';
        setPref('training', { rest: stepVal(form, 'rest') ?? 90, between: stepVal(form, 'between') ?? 120, vibrate: form.vibrate.checked, alarm: form.querySelector('[name=alarm]:checked')?.value || 'bell', volume: Number(form.volume.value) || 80, tick: form.tick.checked, alarmAgain: form.alarmAgain.checked, wake: form.wake.checked, start, countdown: stepVal(form, 'countdown') ?? 15, pauseDays: stepVal(form, 'pauseDays') ?? 10 });
        refreshEstimates();
      };
      bindSteppers(form, save);
      form.querySelectorAll('[name=start]').forEach((x) => x.addEventListener('change', save));
      form.querySelectorAll('input[type=checkbox]').forEach((x) => x.addEventListener('change', save));
      form.querySelectorAll('[name=alarm]').forEach((x) => x.addEventListener('change', () => { save(); unlockAudio(); playSound(x.value, form.volume.value); }));
      form.volume.addEventListener('change', save);
      form.querySelector('[data-action=test-sound]').addEventListener('click', () => { unlockAudio(); playSound(form.querySelector('[name=alarm]:checked')?.value || 'bell', form.volume.value); });
    });
  },

  /** Il tuo corpo: for a starting weight when an exercise has none yet. */
  body() {
    const b = pref('body', null) || {};
    const ex = exercises().filter((e) => e.type === 'weights');
    const sugs = bodyPrefs() ? ex.map((e) => [e, suggestWeight(e, bodyPrefs())]).filter(([, w]) => w != null) : [];
    const body = `<form class="stack form" data-form="body">
      <div class="two"><label class="field"><span>${esc(t('bodyKg'))}</span><input name="kg" inputmode="decimal" value="${esc(b.kg ?? '')}" placeholder="75" autocomplete="off"></label>
        <label class="field"><span>${esc(t('bodyCm'))}</span><input name="cm" inputmode="numeric" value="${esc(b.cm ?? '')}" placeholder="178" autocomplete="off"></label></div>
      <div class="field-head">${esc(t('bodySex'))}</div>
      ${segmented({ name: 'sex', value: b.sex || 'm', options: [['m', t('sexM')], ['f', t('sexF')]], label: t('bodySex') })}
      <label class="field"><span>${esc(t('bodyLevel'))}</span><select name="level">${['first', 'weeks', 'months', 'years'].map((v) => `<option value="${v}" ${(b.level || 'weeks') === v ? 'selected' : ''}>${esc(t(`level_${v}`))}</option>`).join('')}</select></label>
      <p class="muted small">${esc(t('bodyHint'))}</p>
      ${sugs.length ? `<div class="field-head">${esc(t('bodyYourStarts'))}</div><div class="card kv-list">${sugs.map(([e, w]) => `<div class="kv"><span>${esc(e.name)}</span><b>${esc(fmtNum(w))} kg</b></div>`).join('')}</div>` : ''}
    </form>`;
    return page(t('set_body'), body, (view) => {
      const form = view.querySelector('[data-form=body]');
      const num = (v) => { const n = Number(String(v).replace(',', '.')); return Number.isFinite(n) && n > 0 ? n : null; };
      const save = () => {
        setPref('body', { kg: num(form.kg.value), cm: num(form.cm.value), sex: form.querySelector('[name=sex]:checked')?.value || 'm', level: form.level.value });
      };
      form.querySelectorAll('input, select').forEach((x) => x.addEventListener('change', () => { save(); window.dispatchEvent(new CustomEvent('palestra:render')); }));
    }, t('bodyIntro'), { ic: 'user' });
  },

  gym() {
    const body = `<form class="stack form" data-form="gym">
      <label class="field"><span>${esc(t('gymName'))}</span><input id="gym-name" name="gymName" value="${esc(mainGym().name || pref('gymName', ''))}" placeholder="${esc(t('gymNamePh'))}" autocomplete="off"></label>
      <div class="card kv-list"><div class="kv"><span>${esc(t('units'))}</span><b>kg · km/h</b></div></div>
      <a class="btn wide" href="#/gym">${icon('pin', 18)}${esc(t('zonesAndMachines'))}</a>
    </form>`;
    return page(t('set_gym'), body, (view) => {
      const form = view.querySelector('[data-form=gym]');
      form.gymName.addEventListener('change', () => { const n = form.gymName.value.trim(); setPref('gymName', n); if (pref('gyms', null)) updateGym(mainGym().id, { name: n }); });
    });
  },

  everyday() {
    const planned = plannedAhead(pref('planned', []));
    const body = `<div class="card kv-list">
        <div class="kv"><span>${esc(t('contract'))}</span><b>v${CONTRACT}</b></div>
        <div class="kv"><span>${esc(t('plansTitle'))}</span><b>${esc(activeInfo() ? activeInfo().plan.name : t('noActivePlanShort'))}</b></div>
        <div class="kv"><span>${esc(t('plannedByEveryday'))}</span><b>${planned.length ? esc(t('everydayPlannedN', planned.length)) : esc(t('nothingYet'))}</b></div>
        <div class="kv"><span>${esc(t('routinesShared'))}</span><b>${live('routines').length}</b></div>
      </div>
      <section class="prose">${t('everydayExplain').map((p) => `<p>${bold(p)}</p>`).join('')}</section>`;
    return page(t('set_everyday'), body, () => {}, t('everydayIntro'));
  },

  /** Lingua e immagini: the language and the pictures (light / dark moved to Tema in v45). */
  look() {
    const body = `<form class="stack form" data-form="look">
      ${segmented({ name: 'lang', value: getLang(), options: Object.entries(LANGS), label: t('set_lang') })}
      <div class="field-head">${esc(t('picSetting'))}</div>
      <div class="card">${toggle({ name: 'pictures', checked: pref('pictures', true) !== false, label: t('picSettingLabel'), hint: t('picSettingHint') })}</div>
      <a class="set-row-link" href="#/settings/theme">${icon('half', 18)}${esc(t('set_theme'))}</a>
    </form>`;
    return page(t('set_langPics'), body, (view) => {
      view.querySelectorAll('[name=lang]').forEach((x) => x.addEventListener('change', () => saveSettings({ lang: x.value })));
      view.querySelector('[name=pictures]').addEventListener('change', (e) => setPref('pictures', e.target.checked));
    }, '', { ic: 'globe' });
  },

  /** I tuoi dati: a list, one page each (the backup; this device). */
  data(sub) {
    if (sub === 'backup') return backupPage();
    if (sub === 'device') return devicePage();
    const body = setList([
      ['data/backup', 'download', t('set_backup'), t('backupSub')],
      ['data/device', 'trash', t('thisDevice'), t('thisDeviceSub')],
    ]);
    return page(t('set_data'), body, () => {}, '', { ic: 'download' });
  },
};

const toData = () => ['#/settings/data', t('set_data')];

function backupPage() {
  const body = `<div class="stack"><p>${esc(t('backupText'))}</p>
      <button type="button" class="btn primary wide" data-action="download">${icon('download', 18)}${esc(t('downloadBackup'))}</button>
      <p class="muted small">${esc(t('backupRepoHint'))}</p></div>`;
  return page(t('set_backup'), body, (view) => {
    view.querySelector('[data-action=download]').addEventListener('click', async () => {
      const data = { app: 'palestra', version: VERSION, contract: CONTRACT, exportedAt: new Date().toISOString() };
      for (const c of COLLECTIONS) data[c] = state[c];
      data.active = await kvGet('active');
      const blob = new Blob([JSON.stringify(data, null, 1)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `palestra-backup-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    });
  }, '', { ic: 'download', back: toData() });
}

function devicePage() {
  const body = `<div class="stack"><p>${esc(isConfigured() ? t('wipeQSynced') : t('wipeQLocal'))}</p>
      <button type="button" class="btn danger-text wide" data-action="wipe">${esc(t('wipeDevice'))}</button></div>`;
  return page(t('thisDevice'), body, (view) => {
    view.querySelector('[data-action=wipe]').addEventListener('click', async () => {
      if (!(await askConfirm({ text: isConfigured() ? t('wipeQSynced') : t('wipeQLocal'), ok: t('wipe'), danger: true }))) return;
      await resetLocal();
      toast(t('wiped'));
      if (isConfigured()) syncNow();
    });
  }, '', { ic: 'trash', back: toData() });
}
