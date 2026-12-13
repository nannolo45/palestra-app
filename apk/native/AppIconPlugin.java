package io.github.nannolo45.palestra;

import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

// The launcher icon follows the theme and accent chosen in Tema (v49, the accent since v50). Each look has its own
// launcher entry, an <activity-alias> ".Icon<Theme>[<Accent>]" (icons from apk/icons.py, added to the manifest by
// apk/build.sh); exactly one of them is enabled. Keep THEMES and ACCENTS in step with apk/icons.py.
// Switching entries while the app is on screen can close it on some phones, so setIcon() only remembers the
// theme, and MainActivity calls apply() when the app goes to the background.
@CapacitorPlugin(name = "AppIcon")
public class AppIconPlugin extends Plugin {
    static final List<String> THEMES = Arrays.asList("svizzero", "grafite", "salvia", "sabbia");
    static final List<String> ACCENTS = Arrays.asList("giallo", "blu", "verde", "terracotta", "viola", "rosso");
    static final String DEFAULT = "svizzero"; // the entry enabled in the manifest
    /** Every icon: "salvia" (the theme's own colours), "salvia_rosso"… */
    static final List<String> ICONS = new ArrayList<>();
    static {
        for (String t : THEMES) {
            ICONS.add(t);
            for (String a : ACCENTS) ICONS.add(t + "_" + a);
        }
    }
    private static final String PREFS = "palestra-icon";

    @PluginMethod
    public void setIcon(PluginCall call) {
        String theme = call.getString("theme", "");
        String accent = call.getString("accent", "");
        if (!THEMES.contains(theme)) { call.reject("unknown theme " + theme); return; }
        String icon = ACCENTS.contains(accent) ? theme + "_" + accent : theme;
        Context c = getContext();
        prefs(c).edit().putString("want", icon).apply();
        JSObject r = new JSObject();
        r.put("current", current(c));
        r.put("pending", !icon.equals(current(c)));
        call.resolve(r);
    }

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }

    /** "salvia_rosso" → .IconSalviaRosso */
    private static ComponentName alias(Context c, String icon) {
        StringBuilder name = new StringBuilder("Icon");
        for (String w : icon.split("_")) name.append(Character.toUpperCase(w.charAt(0))).append(w.substring(1));
        return new ComponentName(c.getPackageName(), c.getPackageName() + "." + name);
    }

    private static boolean enabled(Context c, String theme) {
        int s = c.getPackageManager().getComponentEnabledSetting(alias(c, theme));
        if (s == PackageManager.COMPONENT_ENABLED_STATE_DEFAULT) return theme.equals(DEFAULT);
        return s == PackageManager.COMPONENT_ENABLED_STATE_ENABLED;
    }

    /** The icon whose launcher entry is on now. */
    static String current(Context c) {
        for (String t : ICONS) if (enabled(c, t)) return t;
        return DEFAULT;
    }

    /** Switch the launcher entry to the remembered icon, if it changed. Never throws. */
    static void apply(Context c) {
        try {
            String want = prefs(c).getString("want", null);
            if (want == null || !ICONS.contains(want)) return;
            PackageManager pm = c.getPackageManager();
            // the new entry first, so the launcher is never left without Palestra; then off only those that are on
            if (!enabled(c, want)) {
                pm.setComponentEnabledSetting(alias(c, want), PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
            }
            for (String t : ICONS) {
                if (t.equals(want) || !enabled(c, t)) continue;
                pm.setComponentEnabledSetting(alias(c, t), PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
            }
        } catch (Exception e) { /* keep the icon there is */ }
    }
}
