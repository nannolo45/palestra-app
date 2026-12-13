// v39: Palestra as an Android app (an APK made with Capacitor, see apk/). The same files run in the browser and
// inside the app, where they come from the APK itself, so the app starts with no signal at all. What differs is here.
const cap = () => globalThis.Capacitor;
/** True inside the Android app. */
export const isNative = () => Boolean(cap()?.isNativePlatform?.());
const plugin = (name) => (isNative() ? cap()?.Plugins?.[name] || null : null);

/** The Android share menu (a WebView has no navigator.share). null when not in the app or it didn't work. */
export async function nativeShare({ title, text }) {
  const share = plugin('Share');
  if (!share) return null;
  try {
    await share.share({ title, text, dialogTitle: title });
    return 'shared';
  } catch (e) {
    return /cancel/i.test(String(e?.message || e)) ? 'cancelled' : null;
  }
}

/** Keep the screen on (true) or let it sleep (false). false back when not in the app. */
export async function nativeKeepAwake(on) {
  const k = plugin('KeepAwake');
  if (!k) return false;
  try { await (on ? k.keepAwake() : k.allowSleep()); return true; } catch { return false; }
}

// A new APK: the app can't update itself as the web version does, so it looks for a newer release on GitHub.
export const APK_REPO = 'nannolo45/palestra-app';
export const APK_URL = `https://github.com/${APK_REPO}/releases/latest/download/palestra.apk`;

/** 'v38' → 38. */
export const versionNumber = (v) => Number(String(v || '').replace(/^\D+/, '').split(/\D/)[0]) || 0;

/** The version on GitHub ('v39') when newer than `current` ('v38'), or null. Only in the app, only with signal; never throws. */
export async function newerApk(current) {
  if (!isNative() || (typeof navigator !== 'undefined' && navigator.onLine === false)) return null;
  try {
    const ctl = new AbortController();
    setTimeout(() => ctl.abort(), 15000);
    const res = await fetch(`https://api.github.com/repos/${APK_REPO}/releases/latest`, { signal: ctl.signal, cache: 'no-store', headers: { Accept: 'application/vnd.github+json' } });
    if (!res.ok) return null;
    const rel = await res.json();
    return versionNumber(rel.tag_name) > versionNumber(current) ? rel.tag_name : null;
  } catch { return null; }
}

/** The status bar's clock and icons: light on a dark page, dark on a light one. */
export function nativeBars(dark) {
  try { Promise.resolve(plugin('SystemBars')?.setStyle?.({ style: dark ? 'DARK' : 'LIGHT' })).catch(() => {}); } catch { /* older app */ }
}

/** The launcher icon follows the theme (v49) and the accent picked in Tema (v50, '' = the theme's own). The app
 * switches it once it's off screen. */
export function nativeIcon(theme, accent = '') {
  try { Promise.resolve(plugin('AppIcon')?.setIcon?.({ theme, accent })).catch(() => {}); } catch { /* older app */ }
}
